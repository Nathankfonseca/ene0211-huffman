#!/usr/bin/env python3
"""Gerador da fonte sintética sem memória com distribuição geométrica truncada.

Conforme Parte II.1 de projeto final.pdf:
  m = (soma das matrículas dos dois integrantes) mod 100
  k = 4 + (m mod 5)
  r = 0.55 + 0.02 * (floor(m / 5) mod 10)
  p_i = r^i * (1 - r) / (1 - r^k),  i = 0, ..., k - 1
"""

from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np


def resolve_m(m: Optional[int], mat1: Optional[int], mat2: Optional[int]) -> int:
    """Resolve o parâmetro m a partir dos argumentos CLI ou da variável DUPLA_M."""
    if m is not None:
        return m % 100
    if (mat1 is None) != (mat2 is None):
        raise ValueError("Informe ambas as matrículas (--mat1 e --mat2) ou use --m.")
    if mat1 is not None and mat2 is not None:
        return (mat1 + mat2) % 100
    env_m = os.environ.get("DUPLA_M")
    if env_m is not None:
        return int(env_m) % 100
    # Padrão correspondente às matrículas da dupla (211027302 + 211038502) mod 100 = 4
    return 4


def compute_parameters(m: int) -> Tuple[int, float, List[float], float]:
    """Calcula k, r, vetor de probabilidades p_i e entropia teórica H(X)."""
    m_mod = m % 100
    k = 4 + (m_mod % 5)
    r = 0.55 + 0.02 * ((m_mod // 5) % 10)
    denom = 1.0 - (r ** k)
    probs = [(r ** i) * (1.0 - r) / denom for i in range(k)]
    s = sum(probs)
    probs = [p / s for p in probs]
    h_theor = -sum(p * math.log2(p) for p in probs if p > 0.0)
    return k, r, probs, h_theor


def compute_asymptotic_stats(
    probs: List[float],
    h_theor: float,
    n_large: int = 5_000_000,
    n_small: int = 1000,
) -> Dict[str, float]:
    """Calcula desvio-padrão assintótico sigma_I/sqrt(N) e viés de Miller-Madow."""
    k = len(probs)
    var_info = sum(p * ((-math.log2(p) - h_theor) ** 2) for p in probs if p > 0.0)
    sigma_i = math.sqrt(var_info)
    std_large = sigma_i / math.sqrt(n_large)
    std_small = sigma_i / math.sqrt(n_small)
    bias_large = -(k - 1) / (2.0 * n_large * math.log(2.0))
    bias_small = -(k - 1) / (2.0 * n_small * math.log(2.0))
    return {
        "sigma_i": sigma_i,
        "theo_std_5m": std_large,
        "theo_std_1k": std_small,
        "miller_madow_bias_5m": bias_large,
        "miller_madow_bias_1k": bias_small,
    }


def empirical_entropy_from_bytes(data: bytes) -> float:
    """Calcula entropia empírica H_hat em bits/símbolo."""
    n = len(data)
    if n == 0:
        return 0.0
    h = 0.0
    for b in range(256):
        c = data.count(b)
        if c > 0:
            p = c / n
            h -= p * math.log2(p)
    return h


def generate_synthetic_file(
    output_path: Path,
    m: int,
    num_bytes: int = 5_000_000,
    seed: int = 42,
) -> Dict[str, object]:
    """Gera o arquivo binário da fonte sintética e retorna suas estatísticas teóricas/empíricas."""
    k, r, probs, h_theor = compute_parameters(m)
    asym = compute_asymptotic_stats(probs, h_theor, n_large=num_bytes, n_small=1000)

    rng = np.random.default_rng(seed)
    samples = rng.choice(k, size=num_bytes, p=probs).astype(np.uint8)
    raw = samples.tobytes()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(raw)

    h_emp = empirical_entropy_from_bytes(raw)
    abs_diff_5m = abs(h_emp - h_theor)
    z_score_5m = (
        abs_diff_5m / asym["theo_std_5m"] if asym["theo_std_5m"] > 0 else 0.0
    )

    diffs_1k = []
    h_emp_1k_sample = 0.0
    for s_idx in range(20):
        rng_small = np.random.default_rng(seed + 100 + s_idx)
        small = rng_small.choice(k, size=1000, p=probs).astype(np.uint8).tobytes()
        h_s = empirical_entropy_from_bytes(small)
        if s_idx == 0:
            h_emp_1k_sample = h_s
        diffs_1k.append(abs(h_s - h_theor))

    return {
        "m": m % 100,
        "k": k,
        "r": r,
        "probs": probs,
        "h_theoretical": h_theor,
        "h_empirical_5m": h_emp,
        "abs_diff_5m": abs_diff_5m,
        "z_score_5m": z_score_5m,
        "h_empirical_1k_sample": h_emp_1k_sample,
        "mean_abs_diff_1k": sum(diffs_1k) / len(diffs_1k),
        "max_abs_diff_1k": max(diffs_1k),
        **asym,
        "num_bytes": num_bytes,
        "seed": seed,
        "output_path": str(output_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Gera arquivo de 5x10^6 bytes com distribuição geométrica truncada."
    )
    parser.add_argument("--m", type=int, default=None, help="Parâmetro m = (mat1 + mat2) mod 100.")
    parser.add_argument("--mat1", type=int, default=None, help="Matrícula do integrante 1.")
    parser.add_argument("--mat2", type=int, default=None, help="Matrícula do integrante 2.")
    parser.add_argument("--size", type=int, default=5_000_000, help="Tamanho em bytes (padrão: 5000000).")
    parser.add_argument("--seed", type=int, default=42, help="Semente do gerador pseudoaleatório.")
    parser.add_argument(
        "-o",
        "--output",
        default="corpus/gerados/sintetico.bin",
        help="Caminho do arquivo de saída.",
    )
    parser.add_argument("--json", action="store_true", help="Imprime saída em JSON.")
    args = parser.parse_args()

    m_val = resolve_m(args.m, args.mat1, args.mat2)
    info = generate_synthetic_file(Path(args.output), m=m_val, num_bytes=args.size, seed=args.seed)
    if args.json:
        print(json.dumps(info, indent=2, ensure_ascii=False))
    else:
        print(f"m = {info['m']}, k = {info['k']}, r = {info['r']:.2f}")
        print(f"Entropia teorica H(X):    {info['h_theoretical']:.6f} bits/simbolo")
        print(f"Entropia empirica H_hat:  {info['h_empirical_5m']:.6f} bits/simbolo")
        print(f"Arquivo gerado ({info['num_bytes']} bytes): {info['output_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
