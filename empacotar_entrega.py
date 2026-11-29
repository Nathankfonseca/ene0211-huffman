#!/usr/bin/env python3
"""Gera o arquivo .zip final para entrega no Aprender.

Inclui apenas os entregáveis exigidos na Parte 'Entregáveis' de projeto final.pdf:
  - Código-fonte (huffman.py, gerador_sintetico.py, rodar_experimentos.py, empacotar_entrega.py, tests/)
  - README.md
  - relatorio/relatorio.pdf (e fontes .tex)
  - anexo_ia.md
  - Casos de borda pequenos (se desejado, apenas borda_a e borda_b; exclui arquivos grandes do corpus)
"""

from __future__ import annotations

import argparse
import zipfile
from pathlib import Path

INCLUDE_FILES = [
    "huffman.py",
    "gerador_sintetico.py",
    "rodar_experimentos.py",
    "empacotar_entrega.py",
    "tests/test_huffman.py",
    "README.md",
    "anexo_ia.md",
    "relatorio/relatorio.tex",
    "relatorio/resultados_auto.tex",
    "relatorio/logo_unb.png",
    "relatorio/relatorio.pdf",
]


def build_zip(output_zip: Path) -> Path:
    missing = [p for p in INCLUDE_FILES if not Path(p).is_file()]
    if missing:
        raise FileNotFoundError(
            "Arquivos obrigatórios ausentes para empacotamento: " + ", ".join(missing)
        )

    with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in INCLUDE_FILES:
            zf.write(rel, arcname=rel)
    return output_zip


def main() -> int:
    parser = argparse.ArgumentParser(description="Empacota os entregáveis do projeto em um .zip.")
    parser.add_argument("-o", "--output", default="entrega_ene0211.zip", help="Nome do arquivo .zip.")
    args = parser.parse_args()
    out = build_zip(Path(args.output))
    print(f"Pacote de entrega criado com sucesso: {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

