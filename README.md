# Projeto ENE0211 — Compactador de Arquivos por Codificação de Huffman

## Integrantes da Dupla
- **Integrante 1**: Nathan Kaufmann Fonseca — Matrícula: `211027302`
- **Integrante 2**: Taariq De Jesus Padilha — Matrícula: `211038502`
- **Repositório Git**: https://github.com/Nathankfonseca/ene0211-huffman

## Requisitos e Configuração
- **Python**: 3.11+ (testado em Python 3.11.3).
- O compactador principal (`huffman.py`) usa **apenas a biblioteca padrão** do Python (sem bibliotecas de Huffman).
- Os scripts auxiliares de experimento (`gerador_sintetico.py`, `rodar_experimentos.py`) utilizam:
  - `numpy`
  - `Pillow` (`PIL`)
- Para compilar o relatório em PDF (`relatorio/relatorio.pdf`), é necessário `pdflatex` (MiKTeX / TeX Live) com pacotes `babel` (português), `amsmath`, `amssymb`, `booktabs`, `graphicx`, `xcolor`, `geometry` e `hyperref`.

## Uso do Compactador (`huffman.py`)
```bash
# Compactar (gera arquivo.ext.huff por padrão)
python huffman.py -c caminho/do/arquivo.txt

# Compactar especificando caminho de saída
python huffman.py -c caminho/do/arquivo.txt -o saida.huff

# Descompactar (remove .huff por padrão; sobrescreve o arquivo destino caso já exista)
python huffman.py -d caminho/do/arquivo.txt.huff

# Descompactar especificando caminho de saída (recomendado para preservar o original no mesmo diretório)
python huffman.py -d caminho/do/arquivo.txt.huff -o restaurado.txt
```

## Gerador da Fonte Sintética (`gerador_sintetico.py`)
```bash
# Usando o parâmetro m = (211027302 + 211038502) mod 100 = 4 da dupla:
python gerador_sintetico.py --m 4 -o corpus/gerados/sintetico.bin

# Ou calculando diretamente a partir das matrículas da dupla:
python gerador_sintetico.py --mat1 211027302 --mat2 211038502 -o corpus/gerados/sintetico.bin
```

## Como Regenerar Todos os Experimentos e o Relatório PDF
1. Coloque os 4 arquivos reais da dupla em `corpus/real/`:
   - `biblia-em-txt.txt`: texto em português ($\ge 1$ MB) de acervo público (Bíblia Sagrada — Tradução João Ferreira de Almeida, Edição Revista e Corrigida, 4.055.830 B);
   - `foto.bmp`: imagem BMP 24 bits sem compressão fotografada pela dupla ($972 \times 1296$, 3.779.190 B);
   - `My recording 1.wav`: áudio WAV PCM sem compressão gravado pela dupla (mono, 44,1 kHz, 16 bits, 846.380 B);
   - `Rationality - From AI to Zombies.zip`: arquivo já comprimido escolhido pela dupla (18.668.276 B).
2. Execute a pipeline completa com o valor `m = 4` da dupla:
```bash
python rodar_experimentos.py --m 4 --corpus-dir corpus/real --build-pdf
```
Para testar o fluxo completo em máquina sem os arquivos reais, utilize `--allow-fixtures`:
```bash
python rodar_experimentos.py --m 4 --allow-fixtures --build-pdf
```

## Testes Automatizados e Empacotamento da Entrega
```bash
# Rodar todos os testes unitários e de integração (inclui os 4 casos de borda, LUT > 10 bits e gerador sintético)
python -m unittest discover -s tests -v

# Gerar o arquivo .zip final para envio no Aprender (exclui arquivos pesados do corpus)
python empacotar_entrega.py
```
