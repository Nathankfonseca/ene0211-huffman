#!/usr/bin/env python3
"""Gera o arquivo .zip final para entrega no Aprender.

Inclui apenas os entregáveis exigidos na Parte 'Entregáveis' de projeto final.pdf:
  - Código-fonte (huffman.py, gerador_sintetico.py, rodar_experimentos.py, empacotar_entrega.py, tests/)
  - README.md
  - relatorio/relatorio.pdf (e fontes .tex + logo_unb.png)
  - anexo_ia.md e relatorio_prompts_tarefas.md
"""

from __future__ import annotations

import argparse
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent

INCLUDE_FILES = [
    "huffman.py",
    "gerador_sintetico.py",
    "rodar_experimentos.py",
    "empacotar_entrega.py",
    "tests/test_huffman.py",
    "README.md",
    "anexo_ia.md",
    "relatorio_prompts_tarefas.md",
    "relatorio/relatorio.tex",
    "relatorio/resultados_auto.tex",
    "relatorio/logo_unb.png",
    "relatorio/relatorio.pdf",
    "relatorio/anexo_ia.tex",
    "relatorio/anexo_ia.pdf",
]


def build_zip(output_zip: Path) -> Path:
    missing = [p for p in INCLUDE_FILES if not (ROOT_DIR / p).is_file()]
    if missing:
        raise FileNotFoundError(
            "Arquivos obrigatórios ausentes para empacotamento: " + ", ".join(missing)
        )

    with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in INCLUDE_FILES:
            zf.write(ROOT_DIR / rel, arcname=rel)
    return output_zip


def main() -> int:
    parser = argparse.ArgumentParser(description="Empacota os entregáveis do projeto em um .zip.")
    parser.add_argument(
        "-o",
        "--output",
        default=str(ROOT_DIR / "entrega_ene0211.zip"),
        help="Nome do arquivo .zip.",
    )
    args = parser.parse_args()
    out = build_zip(Path(args.output))
    print(f"Pacote de entrega criado com sucesso: {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
