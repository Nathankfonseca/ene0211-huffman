#!/usr/bin/env python3
"""Pipeline experimental completa para o projeto ENE0211 (Huffman).

Gera a fonte sintética e os 4 casos de borda, lê os arquivos reais em corpus/real/
(ou cria fixtures temporárias quando --allow-fixtures é informado), executa
compactação e descompactação, valida integridade SHA-256, verifica as
desigualdades teóricas, compara BMP vs PNG e gera relatorio/resultados_auto.tex.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import wave
import zipfile
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image

from gerador_sintetico import generate_synthetic_file, resolve_m
from huffman import compress_file, decompress_file

ROOT_DIR = Path(__file__).resolve().parent


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def ensure_edge_cases(bordas_dir: Path) -> List[Tuple[str, str, Path, str]]:
    """Gera os 4 casos de borda obrigatórios da Parte I.4."""
    bordas_dir.mkdir(parents=True, exist_ok=True)
    cases: List[Tuple[str, str, Path, str]] = []

    p_empty = bordas_dir / "borda_a_vazio.bin"
    p_empty.write_bytes(b"")
    cases.append(("borda_a", "Borda (a): arquivo vazio (0 B)", p_empty, "Gerado (0 bytes)"))

    p_one = bordas_dir / "borda_b_um_byte.bin"
    p_one.write_bytes(b"A")
    cases.append(("borda_b", "Borda (b): único byte (1 B)", p_one, "Gerado (1 byte 0x41)"))

    p_rep = bordas_dir / "borda_c_repetido_1M.bin"
    p_rep.write_bytes(b"X" * 1_000_000)
    cases.append(("borda_c", "Borda (c): símbolo único $10^6\\times$", p_rep, "Gerado (10^6 x 0x58)"))

    p_uni = bordas_dir / "borda_d_uniforme_256.bin"
    rng = np.random.default_rng(123)
    counts = np.array([4000 + int(x) for x in rng.integers(-2, 3, size=256)])
    buf = np.repeat(np.arange(256, dtype=np.uint8), counts)
    rng.shuffle(buf)
    p_uni.write_bytes(buf.tobytes())
    cases.append(("borda_d", "Borda (d): 256 bytes quase uniformes", p_uni, "Gerado (256 valores ~4000x)"))

    return cases


def create_fixture_bmp(path: Path) -> None:
    """Cria imagem BMP 24 bits sem compressão (640x480) para testes de pipeline."""
    w, h = 640, 480
    y, x = np.mgrid[0:h, 0:w]
    rng = np.random.default_rng(7)
    r = ((x * 255) // w).astype(np.uint8)
    g = ((y * 255) // h).astype(np.uint8)
    b = (((x + y) * 127) // (w + h) + rng.integers(0, 12, size=(h, w))).clip(0, 255).astype(np.uint8)
    arr = np.stack([r, g, b], axis=-1)
    Image.fromarray(arr, mode="RGB").save(path, format="BMP")


def create_fixture_wav(path: Path) -> None:
    """Cria áudio WAV PCM 16-bit mono (44.1 kHz, 6 s) para testes de pipeline."""
    sr = 44100
    dur = 6
    t = np.linspace(0, dur, sr * dur, endpoint=False)
    rng = np.random.default_rng(9)
    sig = 0.4 * np.sin(2 * np.pi * 440.0 * t) + 0.25 * np.sin(2 * np.pi * 660.0 * t)
    sig += 0.02 * rng.standard_normal(len(t))
    pcm = (np.clip(sig, -1.0, 1.0) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def create_fixture_compressed(path: Path) -> None:
    """Cria arquivo ZIP já comprimido com dados pseudoaleatórios/mistos."""
    rng = np.random.default_rng(11)
    raw = rng.integers(0, 256, size=350_000, dtype=np.uint8).tobytes()
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("dados_mistos.bin", raw)


def create_fixture_texto_pt(path: Path) -> None:
    """Cria texto em português >= 1 MB caso não haja texto real em corpus/real/."""
    trecho = (
        "No meio do caminho tinha uma pedra, tinha uma pedra no meio do caminho. "
        "A codificacao de Huffman atribui palavras-codigo menores aos simbolos mais frequentes "
        "de uma fonte sem memoria, aproximando o comprimento medio da entropia de Shannon. "
    )
    bloco = (trecho * 20 + "\n").encode("utf-8")
    repeticoes = (1_100_000 // len(bloco)) + 1
    path.write_bytes((bloco * repeticoes)[:1_100_000])


def _validate_bmp_24bit_uncompressed(path: Path) -> None:
    with Image.open(path) as img:
        if img.format != "BMP" or img.mode != "RGB":
            raise ValueError(f"Arquivo BMP inválido ({path.name}): esperado formato BMP RGB 24 bits.")
        if img.info.get("compression", 0) != 0:
            raise ValueError(f"Arquivo BMP ({path.name}) possui compressão interna; esperado BI_RGB sem compressão.")


def _validate_wav_pcm_uncompressed(path: Path) -> None:
    with wave.open(str(path), "rb") as wf:
        if wf.getcomptype() != "NONE":
            raise ValueError(f"Arquivo WAV ({path.name}) não é PCM linear sem compressão.")


def find_real_or_fixture_files(
    corpus_dir: Path,
    fixtures_dir: Path,
    allow_fixtures: bool,
) -> Tuple[List[Tuple[str, str, Path, str, bool]], bool]:
    """Localiza os 4 arquivos reais em corpus_dir (case-insensitive) ou gera fixtures."""
    corpus_dir.mkdir(parents=True, exist_ok=True)
    fixtures_dir.mkdir(parents=True, exist_ok=True)
    used_fixtures = False
    items: List[Tuple[str, str, Path, str, bool]] = []

    all_files = sorted(p for p in corpus_dir.iterdir() if p.is_file())

    # 1. Texto em português >= 1 MB
    txt_candidates = [
        p for p in all_files
        if p.suffix.lower() == ".txt" and p.name != "README_CORPUS.txt" and p.stat().st_size >= 1_048_576
    ]
    txt_real = txt_candidates[0] if txt_candidates else None
    if txt_real is not None:
        items.append(("texto_pt", "Texto em português", txt_real, f"Real: {txt_real.name}", False))
    elif allow_fixtures:
        p_fix = fixtures_dir / "texto_pt_fixture.txt"
        create_fixture_texto_pt(p_fix)
        items.append(("texto_pt", "Texto em português [FIXTURE]", p_fix, "Fixture temporária (>=1 MB)", True))
        used_fixtures = True
    else:
        raise FileNotFoundError("Falta texto em português (>= 1 MB) em corpus/real/.")

    # 2. Imagem BMP 24 bits sem compressão
    bmp_candidates = [p for p in all_files if p.suffix.lower() == ".bmp"]
    bmp_real = bmp_candidates[0] if bmp_candidates else None
    if bmp_real is not None:
        _validate_bmp_24bit_uncompressed(bmp_real)
        items.append(("imagem_bmp", "Imagem BMP 24 bits", bmp_real, f"Real: {bmp_real.name}", False))
    elif allow_fixtures:
        p_fix = fixtures_dir / "foto_fixture.bmp"
        create_fixture_bmp(p_fix)
        items.append(("imagem_bmp", "Imagem BMP 24 bits [FIXTURE]", p_fix, "Fixture temporária 640x480", True))
        used_fixtures = True
    else:
        raise FileNotFoundError("Falta imagem BMP 24 bits em corpus/real/.")

    # 3. Áudio WAV PCM sem compressão
    wav_candidates = [p for p in all_files if p.suffix.lower() == ".wav"]
    wav_real = wav_candidates[0] if wav_candidates else None
    if wav_real is not None:
        _validate_wav_pcm_uncompressed(wav_real)
        items.append(("audio_wav", "Áudio WAV PCM", wav_real, f"Real: {wav_real.name}", False))
    elif allow_fixtures:
        p_fix = fixtures_dir / "audio_fixture.wav"
        create_fixture_wav(p_fix)
        items.append(("audio_wav", "Áudio WAV PCM [FIXTURE]", p_fix, "Fixture temporária 6s PCM", True))
        used_fixtures = True
    else:
        raise FileNotFoundError("Falta áudio WAV PCM em corpus/real/.")

    # 4. Arquivo já comprimido (JPEG, MP3 ou ZIP)
    comp_candidates = [
        p for p in all_files if p.suffix.lower() in {".jpg", ".jpeg", ".mp3", ".zip"}
    ]
    if len(comp_candidates) > 1:
        names = ", ".join(p.name for p in comp_candidates)
        raise ValueError(
            f"Múltiplos arquivos já comprimidos encontrados em {corpus_dir}: {names}. "
            "Mantenha apenas o arquivo escolhido na pasta."
        )
    comp_real = comp_candidates[0] if comp_candidates else None
    if comp_real is not None:
        ext_lbl = comp_real.suffix.upper().lstrip(".")
        items.append(("comprimido", f"Arquivo já comprimido ({ext_lbl})", comp_real, f"Real: {comp_real.name}", False))
    elif allow_fixtures:
        p_fix = fixtures_dir / "comprimido_fixture.zip"
        create_fixture_compressed(p_fix)
        items.append(("comprimido", "Arquivo já comprimido (ZIP) [FIXTURE]", p_fix, "Fixture temporária ZIP", True))
        used_fixtures = True
    else:
        raise FileNotFoundError("Falta arquivo já comprimido (JPEG/MP3/ZIP) em corpus/real/.")

    return items, used_fixtures


def escape_tex(text: str) -> str:
    return (
        text.replace("_", "\\_")
        .replace("%", "\\%")
        .replace("&", "\\&")
    )


def fmt_int(val: int) -> str:
    return f"{val:,}".replace(",", ".")


def fmt_dec(val: float, digits: int = 4) -> str:
    return f"{val:.{digits}f}".replace(".", ",")


def fmt_ratio(ratio: float, orig_bytes: int, comp_bytes: int) -> str:
    if orig_bytes == 0:
        return "0,0000"
    if comp_bytes != orig_bytes and abs(ratio - 1.0) < 5e-5:
        return fmt_dec(ratio, 6)
    return fmt_dec(ratio, 4)


def generate_latex_results(results: dict, tex_path: Path) -> None:
    """Gera relatorio/resultados_auto.tex com tabela III.1, SHA-256 e macros numéricas."""
    rows = results["corpus"]
    syn = results["synthetic"]
    bmp_cmp = results["bmp_vs_png"]
    decomps = results["loss_decomposition"]
    ordered = sorted(rows, key=lambda r: r["ratio"], reverse=True)

    lines: List[str] = [
        "% Arquivo gerado automaticamente por rodar_experimentos.py — não editar manualmente.",
    ]

    if results["used_fixtures"]:
        lines.append(
            "\\newcommand{\\BannerFixture}{\\begin{center}\\fcolorbox{red}{yellow!20}{\\parbox{0.95\\linewidth}{\\textbf{AVISO [MODO FIXTURE]:} Parte dos arquivos reais (BMP/WAV/comprimido) ainda utiliza \\emph{fixtures} temporárias e/ou $m$ de teste. Substitua-os em \\texttt{corpus/real/} e execute \\texttt{rodar\\_experimentos.py --m <M> --build-pdf} antes da entrega final.}}\\end{center}}"
        )
    else:
        lines.append("\\newcommand{\\BannerFixture}{}")

    syn_row = next(r for r in rows if r["key"] == "sintetico")
    txt_row = next(r for r in rows if r["key"] == "texto_pt")
    comp_row = next(r for r in rows if r["key"] == "comprimido")
    rep_row = next(r for r in rows if r["key"] == "borda_c")
    bmp_row = next(r for r in rows if r["key"] == "imagem_bmp")
    wav_row = next(r for r in rows if r["key"] == "audio_wav")
    uni_row = next(r for r in rows if r["key"] == "borda_d")

    lines.extend([
        f"\\newcommand{{\\SynM}}{{{syn['m']}}}",
        f"\\newcommand{{\\SynK}}{{{syn['k']}}}",
        f"\\newcommand{{\\SynR}}{{{fmt_dec(syn['r'], 2)}}}",
        f"\\newcommand{{\\SynHTheor}}{{{fmt_dec(syn['h_theoretical'], 6)}}}",
        f"\\newcommand{{\\SynHEmp}}{{{fmt_dec(syn['h_empirical_5m'], 6)}}}",
        f"\\newcommand{{\\SynHEmpFour}}{{{fmt_dec(syn['h_empirical_5m'], 4)}}}",
        f"\\newcommand{{\\SynDiffFiveM}}{{{fmt_dec(syn['abs_diff_5m'], 6)}}}",
        f"\\newcommand{{\\SynZFiveM}}{{{fmt_dec(syn['z_score_5m'], 2)}}}",
        f"\\newcommand{{\\SynSigmaI}}{{{fmt_dec(syn['sigma_i'], 6)}}}",
        f"\\newcommand{{\\SynStdFiveM}}{{{fmt_dec(syn['theo_std_5m'], 6)}}}",
        f"\\newcommand{{\\SynStdOneK}}{{{fmt_dec(syn['theo_std_1k'], 6)}}}",
        f"\\newcommand{{\\SynMMBiasOneK}}{{{fmt_dec(abs(syn['miller_madow_bias_1k']), 5)}}}",
        f"\\newcommand{{\\SynHEmpOneK}}{{{fmt_dec(syn['h_empirical_1k_sample'], 6)}}}",
        f"\\newcommand{{\\SynMeanDiffOneK}}{{{fmt_dec(syn['mean_abs_diff_1k'], 6)}}}",
        f"\\newcommand{{\\SynMaxDiffOneK}}{{{fmt_dec(syn['max_abs_diff_1k'], 6)}}}",
        f"\\newcommand{{\\SynL}}{{{fmt_dec(syn_row['L'], 6)}}}",
        f"\\newcommand{{\\SynRatio}}{{{fmt_dec(syn_row['ratio'], 4)}}}",
        f"\\newcommand{{\\TxtOrig}}{{{fmt_int(txt_row['orig_bytes'])}}}",
        f"\\newcommand{{\\TxtH}}{{{fmt_dec(txt_row['h_hat'], 6)}}}",
        f"\\newcommand{{\\TxtHFour}}{{{fmt_dec(txt_row['h_hat'], 4)}}}",
        f"\\newcommand{{\\TxtL}}{{{fmt_dec(txt_row['L'], 6)}}}",
        f"\\newcommand{{\\TxtRatio}}{{{fmt_dec(txt_row['ratio'], 4)}}}",
        f"\\newcommand{{\\TxtShaShort}}{{{txt_row['sha256_orig'][:16]}}}",
        f"\\newcommand{{\\WavOrig}}{{{fmt_int(wav_row['orig_bytes'])}}}",
        f"\\newcommand{{\\WavH}}{{{fmt_dec(wav_row['h_hat'], 4)}}}",
        f"\\newcommand{{\\WavL}}{{{fmt_dec(wav_row['L'], 4)}}}",
        f"\\newcommand{{\\WavRatio}}{{{fmt_dec(wav_row['ratio'], 4)}}}",
        f"\\newcommand{{\\WavShaShort}}{{{wav_row['sha256_orig'][:16]}}}",
        f"\\newcommand{{\\CompOrig}}{{{fmt_int(comp_row['orig_bytes'])}}}",
        f"\\newcommand{{\\CompFinal}}{{{fmt_int(comp_row['comp_bytes'])}}}",
        f"\\newcommand{{\\CompH}}{{{fmt_dec(comp_row['h_hat'], 6)}}}",
        f"\\newcommand{{\\CompHFour}}{{{fmt_dec(comp_row['h_hat'], 4)}}}",
        f"\\newcommand{{\\CompL}}{{{fmt_dec(comp_row['L'], 6)}}}",
        f"\\newcommand{{\\CompRatio}}{{{fmt_ratio(comp_row['ratio'], comp_row['orig_bytes'], comp_row['comp_bytes'])}}}",
        f"\\newcommand{{\\CompOverhead}}{{{fmt_int(comp_row['comp_bytes'] - comp_row['orig_bytes'])}}}",
        f"\\newcommand{{\\CompShaShort}}{{{comp_row['sha256_orig'][:16]}}}",
        f"\\newcommand{{\\RepOrig}}{{{fmt_int(rep_row['orig_bytes'])}}}",
        f"\\newcommand{{\\RepComp}}{{{fmt_int(rep_row['comp_bytes'])}}}",
        f"\\newcommand{{\\RepRatio}}{{{fmt_dec(rep_row['ratio'], 4)}}}",
        f"\\newcommand{{\\BmpOrig}}{{{fmt_int(bmp_cmp['bmp_bytes'])}}}",
        f"\\newcommand{{\\BmpHuffBytes}}{{{fmt_int(bmp_cmp['huff_bytes'])}}}",
        f"\\newcommand{{\\BmpHuffRatio}}{{{fmt_dec(bmp_cmp['huff_ratio'], 4)}}}",
        f"\\newcommand{{\\BmpPngBytes}}{{{fmt_int(bmp_cmp['png_bytes'])}}}",
        f"\\newcommand{{\\BmpPngRatio}}{{{fmt_dec(bmp_cmp['png_ratio'], 4)}}}",
        f"\\newcommand{{\\BmpH}}{{{fmt_dec(bmp_row['h_hat'], 6)}}}",
        f"\\newcommand{{\\BmpHFour}}{{{fmt_dec(bmp_row['h_hat'], 4)}}}",
        f"\\newcommand{{\\BmpL}}{{{fmt_dec(bmp_row['L'], 6)}}}",
        f"\\newcommand{{\\BmpShaShort}}{{{bmp_row['sha256_orig'][:16]}}}",
        f"\\newcommand{{\\UniOrig}}{{{fmt_int(uni_row['orig_bytes'])}}}",
        f"\\newcommand{{\\UniRatio}}{{{fmt_dec(uni_row['ratio'], 6)}}}",
    ])

    for prefix, key in [("DecSyn", "sintetico"), ("DecTxt", "texto_pt")]:
        d = decomps[key]
        lines.extend([
            f"\\newcommand{{\\{prefix}ShannonRatio}}{{{fmt_dec(d['shannon_bound_ratio'], 4)}}}",
            f"\\newcommand{{\\{prefix}MaxRatio}}{{{fmt_dec(d['upper_bound_ratio'], 4)}}}",
            f"\\newcommand{{\\{prefix}ObsRatio}}{{{fmt_dec(d['observed_ratio'], 4)}}}",
            f"\\newcommand{{\\{prefix}HeaderB}}{{{fmt_int(d['header_bytes'])}}}",
            f"\\newcommand{{\\{prefix}PadBits}}{{{d['padding_bits']}}}",
            f"\\newcommand{{\\{prefix}PadB}}{{{fmt_dec(d['padding_bytes'], 3)}}}",
            f"\\newcommand{{\\{prefix}HeaderPadB}}{{{fmt_dec(d['header_plus_padding_bytes'], 2)}}}",
            f"\\newcommand{{\\{prefix}RedundB}}{{{fmt_dec(d['redundancy_bytes'], 1)}}}",
            f"\\newcommand{{\\{prefix}TotalLossB}}{{{fmt_dec(d['total_overhead_vs_entropy_bytes'], 1)}}}",
        ])

    # Tabela III.1
    lines.append("\\newcommand{\\TabelaResultados}{%")
    lines.append("\\begin{table}[!htbp]")
    lines.append("\\centering")
    lines.append("\\caption{Resultados experimentais obtidos sobre o corpus completo.}")
    lines.append("\\label{tab:resultados}")
    lines.append("\\footnotesize")
    lines.append("\\setlength{\\tabcolsep}{4pt}")
    lines.append("\\begin{tabular}{lrrrrrrr}")
    lines.append("\\toprule")
    lines.append("Arquivo & Orig. (B) & \\begin{tabular}{@{}c@{}}$\\hat{H}$\\\\(bits/símbolo)\\end{tabular} & \\begin{tabular}{@{}c@{}}$L$\\\\(bits/símbolo)\\end{tabular} & Cab. (B) & Comp. (B) & Taxa & $L/\\hat{H}$ \\\\")
    lines.append("\\midrule")
    for r in rows:
        ratio_str = fmt_ratio(r["ratio"], r["orig_bytes"], r["comp_bytes"])
        lh_str = fmt_dec(r["l_over_h"], 4) if (r["l_over_h"] is not None and r["h_hat"] > 0) else "--"
        lines.append(
            f"{escape_tex(r['label'])} & {fmt_int(r['orig_bytes'])} & "
            f"{fmt_dec(r['h_hat'], 4)} & {fmt_dec(r['L'], 4)} & {fmt_int(r['header_bytes'])} & "
            f"{fmt_int(r['comp_bytes'])} & {ratio_str} & {lh_str} \\\\"
        )
    lines.append("\\bottomrule")
    lines.append("\\end{tabular}")
    lines.append("\\end{table}%")
    lines.append("}")

    # Lista ordenada por taxa de compressão (III.2.7)
    lines.append("\\newcommand{\\ListaOrdenada}{%")
    lines.append("\\begin{enumerate}")
    for r in ordered:
        r_str = fmt_ratio(r["ratio"], r["orig_bytes"], r["comp_bytes"])
        lines.append(
            f"\\item \\textbf{{{escape_tex(r['label'])}}}: taxa $= {r_str}$ "
            f"($\\hat{{H}} = {fmt_dec(r['h_hat'], 4)}$~bits/símbolo, $L = {fmt_dec(r['L'], 4)}$~bits/símbolo)."
        )
    lines.append("\\end{enumerate}%")
    lines.append("}")

    # Tabela de integridade SHA-256
    lines.append("\\newcommand{\\TabelaSha}{%")
    lines.append("\\begin{table}[!htbp]")
    lines.append("\\centering")
    lines.append("\\caption{Verificação de integridade byte a byte (SHA-256) para todos os arquivos.}")
    lines.append("\\label{tab:sha256}")
    lines.append("\\scriptsize")
    lines.append("\\begin{tabular}{llc}")
    lines.append("\\toprule")
    lines.append("Arquivo & SHA-256 (primeiros 16 hex, orig. $=$ dec.) & Status \\\\")
    lines.append("\\midrule")
    for r in rows:
        lines.append(
            f"{escape_tex(r['label'])} & \\texttt{{{r['sha256_orig'][:16]}}} & \\checkmark\\ Idêntico \\\\"
        )
    lines.append("\\bottomrule")
    lines.append("\\end{tabular}")
    lines.append("\\end{table}%")
    lines.append("}")

    tex_path.parent.mkdir(parents=True, exist_ok=True)
    tex_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_pipeline(
    m_val: int,
    corpus_dir: Path,
    out_dir: Path,
    allow_fixtures: bool,
    build_pdf: bool,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    comp_dir = out_dir / "compactados"
    dec_dir = out_dir / "decodificados"
    comp_dir.mkdir(parents=True, exist_ok=True)
    dec_dir.mkdir(parents=True, exist_ok=True)

    syn_path = out_dir / "sintetico.bin"
    syn_info = generate_synthetic_file(syn_path, m=m_val, num_bytes=5_000_000, seed=42)

    real_items, used_fixtures = find_real_or_fixture_files(
        corpus_dir, out_dir / "fixtures", allow_fixtures=allow_fixtures
    )
    edge_items = ensure_edge_cases(out_dir / "bordas")

    all_entries: List[Tuple[str, str, Path, str, bool]] = [
        ("sintetico", f"Fonte sintética ($m={syn_info['m']}$)", syn_path, "Gerado (geométrica truncada)", False),
        *real_items,
        *[(k, lbl, p, src, False) for (k, lbl, p, src) in edge_items],
    ]

    corpus_results: List[dict] = []
    for key, label, src_path, origin, is_fix in all_entries:
        huff_path = comp_dir / f"{key}.huff"
        dec_path = dec_dir / f"{key}.dec"

        sha_orig = sha256_file(src_path)
        metrics = compress_file(src_path, huff_path)
        decompress_file(huff_path, dec_path)
        sha_dec = sha256_file(dec_path)

        if sha_orig != sha_dec:
            raise AssertionError(f"Falha de integridade SHA-256 em {key}!")

        if metrics["orig_bytes"] > 0:
            if not (metrics["h_hat"] - 1e-12 <= metrics["L"] < metrics["h_hat"] + 1.0):
                raise AssertionError(f"Desigualdade H_hat <= L < H_hat + 1 violada em {key}!")

        corpus_results.append({
            "key": key,
            "label": label,
            "origin": origin,
            "is_fixture": is_fix,
            "sha256_orig": sha_orig,
            "sha256_dec": sha_dec,
            "integrity_ok": True,
            **metrics,
        })

    syn_row = next(r for r in corpus_results if r["key"] == "sintetico")
    if not (syn_info["h_theoretical"] - 1e-6 <= syn_row["L"] < syn_info["h_theoretical"] + 1.0):
        raise AssertionError("L fora do intervalo [H(X), H(X)+1) na fonte sintética!")

    loss_decomposition: Dict[str, dict] = {}
    for key in ("sintetico", "texto_pt"):
        r = next(item for item in corpus_results if item["key"] == key)
        n = r["orig_bytes"]
        ideal_entropy_bytes = n * r["h_hat"] / 8.0
        redundancy_bytes = n * (r["L"] - r["h_hat"]) / 8.0
        padding_bytes = r["padding_bits"] / 8.0
        header_bytes = r["header_bytes"]
        loss_decomposition[key] = {
            "shannon_bound_ratio": (8.0 / r["h_hat"]) if r["h_hat"] > 0 else 0.0,
            "upper_bound_ratio": (8.0 / r["L"]) if r["L"] > 0 else 0.0,
            "observed_ratio": r["ratio"],
            "ideal_entropy_bytes": ideal_entropy_bytes,
            "header_bytes": header_bytes,
            "padding_bits": r["padding_bits"],
            "padding_bytes": padding_bytes,
            "header_plus_padding_bytes": header_bytes + padding_bytes,
            "redundancy_bytes": redundancy_bytes,
            "total_overhead_vs_entropy_bytes": header_bytes + padding_bytes + redundancy_bytes,
        }

    bmp_entry = next(item for item in all_entries if item[0] == "imagem_bmp")
    bmp_path = bmp_entry[2]
    png_path = out_dir / "comparacao_bmp.png"
    with Image.open(bmp_path) as img:
        img.save(png_path, format="PNG", optimize=True)
    bmp_row = next(r for r in corpus_results if r["key"] == "imagem_bmp")
    png_bytes = png_path.stat().st_size
    bmp_vs_png = {
        "bmp_bytes": bmp_row["orig_bytes"],
        "huff_bytes": bmp_row["comp_bytes"],
        "huff_ratio": bmp_row["ratio"],
        "png_bytes": png_bytes,
        "png_ratio": bmp_row["orig_bytes"] / png_bytes,
    }

    results = {
        "used_fixtures": used_fixtures,
        "synthetic": syn_info,
        "corpus": corpus_results,
        "loss_decomposition": loss_decomposition,
        "bmp_vs_png": bmp_vs_png,
    }

    (ROOT_DIR / "resultados.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    generate_latex_results(results, ROOT_DIR / "relatorio" / "resultados_auto.tex")

    if build_pdf:
        rel_dir = ROOT_DIR / "relatorio"
        for tex_name in ("relatorio.tex", "anexo_ia.tex"):
            if not (rel_dir / tex_name).is_file():
                continue
            for _ in range(2):
                proc = subprocess.run(
                    ["pdflatex", "-interaction=nonstopmode", tex_name],
                    cwd=rel_dir,
                    capture_output=True,
                    text=True,
                    encoding="latin-1",
                    errors="replace",
                )
                if proc.returncode != 0:
                    print(proc.stdout[-1500:], file=sys.stderr)
                    raise RuntimeError(f"Falha ao compilar relatorio/{tex_name} com pdflatex.")
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Executa toda a pipeline experimental do projeto.")
    parser.add_argument("--m", type=int, default=None, help="Parâmetro m = (mat1 + mat2) mod 100.")
    parser.add_argument("--mat1", type=int, default=None, help="Matrícula 1.")
    parser.add_argument("--mat2", type=int, default=None, help="Matrícula 2.")
    parser.add_argument(
        "--corpus-dir",
        default=str(ROOT_DIR / "corpus" / "real"),
        help="Pasta com os arquivos reais.",
    )
    parser.add_argument(
        "--out-dir",
        default=str(ROOT_DIR / "corpus" / "gerados"),
        help="Pasta para artefatos gerados.",
    )
    parser.add_argument(
        "--allow-fixtures",
        action="store_true",
        help="Gera fixtures temporárias caso os arquivos reais ainda não estejam em corpus/real/.",
    )
    parser.add_argument("--build-pdf", action="store_true", help="Compila relatorio/relatorio.pdf.")
    args = parser.parse_args()

    m_val = resolve_m(args.m, args.mat1, args.mat2)
    res = run_pipeline(
        m_val=m_val,
        corpus_dir=Path(args.corpus_dir),
        out_dir=Path(args.out_dir),
        allow_fixtures=args.allow_fixtures,
        build_pdf=args.build_pdf,
    )
    print(f"Pipeline concluida! Corpus: {len(res['corpus'])} arquivos verificados (SHA-256 OK).")
    if res["used_fixtures"]:
        print("AVISO: fixtures temporarias foram usadas para arquivos reais ausentes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
