#!/usr/bin/env python3
"""Compactador e descompactador de arquivos por codificação de Huffman canônica.

Implementação em Python puro utilizando apenas a biblioteca padrão.
Formato binário (.huff):
  - Magic (4 bytes): b"HUF1"
  - Mode  (1 byte):
      0 = arquivo vazio (0 bytes)
      1 = símbolo único repetido (0 bytes de payload; reconstruído pelo cabeçalho)
      2 = Huffman canônico padrão (>= 2 símbolos distintos)
  - orig_size (8 bytes, uint64 big-endian)
  - Se mode == 1:
      - symbol (1 byte)
  - Se mode == 2:
      - padding_bits (1 byte, 0..7)
      - num_symbols_minus_1 (1 byte, 0..255)
      - num_symbols pares (symbol: uint8, bit_length: uint8) ordenados por symbol
      - payload comprimido + zero-padding no último byte
"""

from __future__ import annotations

import argparse
import heapq
import json
import math
import os
import struct
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

MAGIC = b"HUF1"
MODE_EMPTY = 0
MODE_SINGLE = 1
MODE_HUFFMAN = 2
LUT_BITS = 10
LUT_SIZE = 1 << LUT_BITS
LUT_MASK = LUT_SIZE - 1
MAX_DECOMPRESS_BYTES = 1 << 30  # Limite de segurança em memória (1 GiB)


class HuffmanError(Exception):
    """Erro de formato, integridade ou entrada inválida no codec Huffman."""


def count_byte_frequencies(data: bytes) -> List[int]:
    """Conta ocorrências de cada valor de byte (0..255) usando C-level bytes.count."""
    return [data.count(b) for b in range(256)]


def compute_empirical_entropy(counts: List[int], total: int) -> float:
    """Calcula a entropia empírica H_hat (bits/símbolo) da fonte de 8 bits."""
    if total == 0:
        return 0.0
    h = 0.0
    for c in counts:
        if c > 0:
            p = c / total
            h -= p * math.log2(p)
    return h


def build_huffman_code_lengths(counts: List[int]) -> Dict[int, int]:
    """Constrói a árvore de Huffman e retorna o mapa {simbolo: comprimento_em_bits}."""
    heap: List[Tuple[int, int, object]] = []
    tie = 0
    for sym, freq in enumerate(counts):
        if freq > 0:
            heapq.heappush(heap, (freq, sym, sym))
            tie = max(tie, sym + 1)

    if len(heap) <= 1:  #Caso onde há somente um único símbolo ou quando a entrada é vazia, retornando profundidade nula
        return {heap[0][2]: 0} if heap else {}

    while len(heap) > 1: #Caso contrário (Mais de um único elemento)
        f1, _, n1 = heapq.heappop(heap)
        f2, _, n2 = heapq.heappop(heap)
        heapq.heappush(heap, (f1 + f2, tie, (n1, n2)))
        tie += 1

    root = heap[0][2]
    lengths: Dict[int, int] = {}
    stack: List[Tuple[object, int]] = [(root, 0)]
    while stack:
        node, depth = stack.pop()
        if isinstance(node, int):   
            lengths[node] = depth
        else:
            left, right = node  # type: ignore[misc]
            stack.append((left, depth + 1))
            stack.append((right, depth + 1))

    if max(lengths.values()) > 255:
        raise HuffmanError("Comprimento de palavra-código excedeu 255 bits.")
    return lengths


def build_canonical_codes(lengths: Dict[int, int]) -> Dict[int, Tuple[int, int]]:
    """Gera palavras-código canônicas {simbolo: (codigo_int, bit_length)}."""
    ordered = sorted(lengths.items(), key=lambda kv: (kv[1], kv[0]))
    codes: Dict[int, Tuple[int, int]] = {}
    code = 0
    prev_len = 0
    for sym, length in ordered:
        code <<= (length - prev_len)
        codes[sym] = (code, length)
        code += 1
        prev_len = length
    return codes


def compress_bytes(data: bytes) -> Tuple[bytes, dict]:
    """Comprime um buffer de bytes em memória e retorna (arquivo_huff, metricas)."""
    orig_size = len(data)
    counts = count_byte_frequencies(data)
    h_hat = compute_empirical_entropy(counts, orig_size)

    if orig_size == 0:
        header = struct.pack(">4sBQ", MAGIC, MODE_EMPTY, 0)
        metrics = {
            "orig_bytes": 0,
            "header_bytes": len(header),
            "padding_bits": 0,
            "payload_bytes": 0,
            "comp_bytes": len(header),
            "h_hat": 0.0,
            "L": 0.0,
            "ratio": 0.0,
            "l_over_h": None,
            "num_unique_symbols": 0,
            "mode": MODE_EMPTY,
        }
        return header, metrics

    non_zero = [(sym, c) for sym, c in enumerate(counts) if c > 0]
    if len(non_zero) == 1:
        sym = non_zero[0][0]
        header = struct.pack(">4sBQB", MAGIC, MODE_SINGLE, orig_size, sym)
        comp_size = len(header)
        metrics = {
            "orig_bytes": orig_size,
            "header_bytes": comp_size,
            "padding_bits": 0,
            "payload_bytes": 0,
            "comp_bytes": comp_size,
            "h_hat": 0.0,
            "L": 0.0,
            "ratio": orig_size / comp_size,
            "l_over_h": None,
            "num_unique_symbols": 1,
            "mode": MODE_SINGLE,
        }
        return header, metrics

    lengths = build_huffman_code_lengths(counts)
    codes = build_canonical_codes(lengths)
    avg_len = sum(counts[sym] * length for sym, length in lengths.items()) / orig_size

    code_table = [0] * 256
    len_table = [0] * 256
    for sym, (c_val, c_len) in codes.items():
        code_table[sym] = c_val
        len_table[sym] = c_len

    payload = bytearray()
    acc = 0
    acc_bits = 0
    for b in data:
        c_len = len_table[b]
        acc = (acc << c_len) | code_table[b]
        acc_bits += c_len
        while acc_bits >= 8:
            acc_bits -= 8
            payload.append((acc >> acc_bits) & 0xFF)
            acc &= (1 << acc_bits) - 1

    padding_bits = (8 - acc_bits) % 8
    if acc_bits > 0:
        payload.append((acc << padding_bits) & 0xFF)

    ordered_syms = sorted(lengths.keys())
    header_prefix = struct.pack(
        ">4sBQBB",
        MAGIC,
        MODE_HUFFMAN,
        orig_size,
        padding_bits,
        len(ordered_syms) - 1,
    )
    table_bytes = bytearray()
    for sym in ordered_syms:
        table_bytes.append(sym)
        table_bytes.append(lengths[sym])

    header = header_prefix + bytes(table_bytes)
    output = header + bytes(payload)
    comp_size = len(output)

    metrics = {
        "orig_bytes": orig_size,
        "header_bytes": len(header),
        "padding_bits": padding_bits,
        "payload_bytes": len(payload),
        "comp_bytes": comp_size,
        "h_hat": h_hat,
        "L": avg_len,
        "ratio": orig_size / comp_size,
        "l_over_h": (avg_len / h_hat) if h_hat > 0 else None, # Evita 0/0
        "num_unique_symbols": len(ordered_syms),
        "mode": MODE_HUFFMAN,
    }
    return output, metrics


def _build_canonical_decoder(
    lengths: Dict[int, int]
) -> Tuple[List[Optional[Tuple[int, int]]], List[int], List[int], List[int], int]:
    """Prepara LUT de prefixos curtos e tabelas canônicas para decodificação rápida."""
    ordered = sorted(lengths.items(), key=lambda kv: (kv[1], kv[0]))
    max_len = ordered[-1][1]

    count_by_len = [0] * (max_len + 1)
    for _, length in ordered:
        count_by_len[length] += 1

    first_code = [0] * (max_len + 1)
    first_sym_idx = [0] * (max_len + 1)
    symbols_ordered = [sym for sym, _ in ordered]

    code = 0
    idx = 0
    for length in range(1, max_len + 1):
        first_code[length] = code
        first_sym_idx[length] = idx
        cnt = count_by_len[length]
        code = (code + cnt) << 1
        idx += cnt

    lut: List[Optional[Tuple[int, int]]] = [None] * LUT_SIZE
    canon_codes = build_canonical_codes(lengths)
    for sym, (c_val, c_len) in canon_codes.items():
        if c_len <= LUT_BITS:
            shift = LUT_BITS - c_len
            base = c_val << shift
            span = 1 << shift
            entry = (sym, c_len)
            for suffix in range(span):
                lut[base | suffix] = entry

    return lut, first_code, first_sym_idx, symbols_ordered, max_len


def decompress_bytes(blob: bytes) -> bytes:
    """Decodifica um buffer no formato HUF1 e valida sua integridade estrutural."""
    if len(blob) < 13:
        raise HuffmanError("Arquivo compactado inválido ou truncado (< 13 bytes).")
                                                                   #Empacotamento Big-endian em sequências de 4 bytes 
    magic, mode, orig_size = struct.unpack_from(">4sBQ", blob, 0)  # + 1 byte usado para codificar modo e 1 inteiro sem sinal de 8 bytes (tamanho original)
    if magic != MAGIC:  # Validação de bit nulos
        raise HuffmanError("Assinatura mágica inválida (esperado HUF1).")

    if orig_size > MAX_DECOMPRESS_BYTES:
        raise HuffmanError(
            f"Tamanho original declarado ({orig_size} bytes) excede o limite de segurança."
        )

    if mode == MODE_EMPTY:
        if orig_size != 0 or len(blob) != 13:
            raise HuffmanError("Cabeçalho inconsistente para arquivo vazio.")
        return b""

    if mode == MODE_SINGLE:
        if len(blob) != 14 or orig_size == 0:    
            raise HuffmanError("Cabeçalho inconsistente para modo de símbolo único.")
        sym = blob[13]
        return bytes([sym]) * orig_size

    if mode != MODE_HUFFMAN:
        raise HuffmanError(f"Modo desconhecido no cabeçalho: {mode}.")

    if orig_size == 0:
        raise HuffmanError("Cabeçalho inconsistente: MODE_HUFFMAN com orig_size == 0.")

    if len(blob) < 15:
        raise HuffmanError("Cabeçalho Huffman truncado.")

    padding_bits = blob[13]
    num_symbols = blob[14] + 1
    if padding_bits > 7:
        raise HuffmanError(f"Valor inválido de padding_bits: {padding_bits}.")

    table_end = 15 + 2 * num_symbols
    if len(blob) < table_end:
        raise HuffmanError("Tabela de comprimentos canônicos truncada.")

    lengths: Dict[int, int] = {}
    for i in range(15, table_end, 2):
        sym = blob[i]
        length = blob[i + 1]
        if length == 0:
            raise HuffmanError(f"Comprimento zero inválido para símbolo {sym}.")
        if sym in lengths:
            raise HuffmanError(f"Símbolo duplicado no cabeçalho: {sym}.")
        lengths[sym] = length

    kraft_sum = sum(1 << (256 - length) for length in lengths.values())
    if kraft_sum != (1 << 256):
        raise HuffmanError("Tabela de comprimentos não forma uma árvore de prefixos válida.")

    payload = blob[table_end:]
    total_bits_available = len(payload) * 8 - padding_bits
    if total_bits_available <= 0:
        raise HuffmanError("Padding excede ou anula o tamanho do payload.")

    lut, first_code, first_sym_idx, symbols_ordered, max_len = _build_canonical_decoder(lengths)

    out = bytearray()
    bit_buf = 0
    bit_count = 0
    pos = 0
    payload_len = len(payload)

    while len(out) < orig_size:
        while bit_count < LUT_BITS and pos < payload_len:
            bit_buf = (bit_buf << 8) | payload[pos]
            bit_count += 8
            pos += 1

        if bit_count >= LUT_BITS:
            top = (bit_buf >> (bit_count - LUT_BITS)) & LUT_MASK
            hit = lut[top]
            if hit is not None:
                sym, c_len = hit
                out.append(sym)
                bit_count -= c_len
                bit_buf &= (1 << bit_count) - 1
                continue

        code = 0
        decoded = False
        for length in range(1, max_len + 1):
            if bit_count == 0:
                if pos >= payload_len:
                    raise HuffmanError("Fim inesperado do fluxo comprimido durante decodificação.")
                bit_buf = payload[pos]
                bit_count = 8
                pos += 1
            bit_count -= 1
            bit = (bit_buf >> bit_count) & 1
            bit_buf &= (1 << bit_count) - 1
            code = (code << 1) | bit

            if length < max_len:
                next_first = first_code[length + 1] >> 1
                if code < next_first:
                    sym_idx = first_sym_idx[length] + (code - first_code[length])
                    out.append(symbols_ordered[sym_idx])
                    decoded = True
                    break
            else:
                sym_idx = first_sym_idx[length] + (code - first_code[length])
                if 0 <= sym_idx < len(symbols_ordered):
                    out.append(symbols_ordered[sym_idx])
                    decoded = True
                    break

        if not decoded:
            raise HuffmanError("Sequência de bits inválida encontrada no payload.")

    remaining_bits = bit_count + (payload_len - pos) * 8
    if remaining_bits != padding_bits:
        raise HuffmanError(
            f"Bits residuais incompatíveis com padding_bits "
            f"(esperado {padding_bits}, encontrado {remaining_bits})."
        )
    if bit_buf != 0: # Validação de bits nulos no zero-padding
        raise HuffmanError("Bits de zero-padding corrompidos (valores não nulos encontrados).")

    return bytes(out)


def default_output_path(input_path: Path, decompress: bool) -> Path:
    """Calcula caminho padrão de saída para os modos -c e -d."""
    if not decompress: #Caso o nome do arquivo seja somente ".huff"
        return input_path.with_name(input_path.name + ".huff")
    if input_path.name.endswith(".huff") and len(input_path.name) > 5:
        return input_path.with_name(input_path.name[:-5])
    return input_path.with_name(input_path.name + ".decoded")


def _atomic_write_bytes(output_path: Path, data: bytes) -> None:
    """Grava bytes em output_path de forma atômica via arquivo temporário seguro."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(output_path.parent),
        prefix=f".{output_path.name}.",
        suffix=".tmp",
    )
    tmp_path = Path(tmp_name) #Evita arquivos corrompidos em falha de escrita do arquivo temporário
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.replace(tmp_path, output_path)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def compress_file(input_path: Path, output_path: Path) -> dict:
    """Lê input_path, comprime e grava em output_path de forma atômica."""
    if input_path.resolve() == output_path.resolve():
        raise HuffmanError("O caminho de saída não pode ser igual ao arquivo de entrada.")
    data = input_path.read_bytes()
    compressed, metrics = compress_bytes(data)
    _atomic_write_bytes(output_path, compressed)
    return metrics


def decompress_file(input_path: Path, output_path: Path) -> int:
    """Lê input_path, descompacta e grava em output_path de forma atômica."""
    if input_path.resolve() == output_path.resolve():
        raise HuffmanError("O caminho de saída não pode ser igual ao arquivo de entrada.")
    blob = input_path.read_bytes()
    decoded = decompress_bytes(blob)
    _atomic_write_bytes(output_path, decoded)
    return len(decoded)


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compactador/descompactador de arquivos por codificação de Huffman."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-c", "--compress", metavar="ARQUIVO", help="Compacta o arquivo informado.")
    group.add_argument("-d", "--decompress", metavar="ARQUIVO", help="Descompacta o arquivo .huff.")
    parser.add_argument("-o", "--output", metavar="SAIDA", help="Caminho do arquivo de saída.")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emite as métricas de compactação em JSON na saída padrão.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    try:
        if args.compress:
            in_path = Path(args.compress)
            if not in_path.is_file():
                raise HuffmanError(f"Arquivo de entrada não encontrado: {in_path}")
            out_path = Path(args.output) if args.output else default_output_path(in_path, False)
            metrics = compress_file(in_path, out_path)
            if args.json:
                print(json.dumps(metrics, ensure_ascii=False))
            else:
                print(f"Entropia estimada (H_hat): {metrics['h_hat']:.6f} bits/simbolo")
                print(f"Comprimento medio (L):     {metrics['L']:.6f} bits/simbolo")
                print(f"Taxa de compressao:        {metrics['ratio']:.6f}")
        else:
            in_path = Path(args.decompress)
            if not in_path.is_file():
                raise HuffmanError(f"Arquivo compactado não encontrado: {in_path}")
            out_path = Path(args.output) if args.output else default_output_path(in_path, True)
            n_bytes = decompress_file(in_path, out_path)
            if args.json:
                print(json.dumps({"decoded_bytes": n_bytes, "output": str(out_path)}))
            else:
                print(f"Arquivo descompactado com sucesso ({n_bytes} bytes): {out_path}")
        return 0
    except (HuffmanError, OSError, MemoryError, OverflowError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
