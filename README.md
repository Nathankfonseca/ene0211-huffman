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
- Para compilar o relatório em PDF (`relatorio/relatorio.pdf`), é necessário `pdflatex` (MiKTeX / TeX Live) com pacotes `babel` (português), `amsmath`, `booktabs`, `xcolor`, `geometry` e `hyperref`.

## Uso do Compactador (`huffman.py`)
```bash
# Compactar (gera arquivo.ext.huff por padrão)
python huffman.py -c caminho/do/arquivo.txt

# Compactar especificando caminho de saída
python huffman.py -c caminho/do/arquivo.txt -o saida.huff

# Descompactar (remove .huff por padrão)
python huffman.py -d caminho/do/arquivo.txt.huff

# Descompactar especificando caminho de saída
python huffman.py -d caminho/do/arquivo.txt.huff -o restaurado.txt
```

## Gerador da Fonte Sintética (`gerador_sintetico.py`)
```bash
# Usando o parâmetro m = (mat1 + mat2) mod 100 diretamente:
python gerador_sintetico.py --m 42 -o corpus/gerados/sintetico.bin

# Ou calculando a partir das matrículas (sem armazená-las no código):
python gerador_sintetico.py --mat1 123456 --mat2 654321 -o corpus/gerados/sintetico.bin
```

## Como Regenerar Todos os Experimentos e o Relatório PDF
1. Coloque os arquivos reais da dupla em `corpus/real/`:
   - `texto_pt.txt`: texto em português ($\ge 1$ MB) de acervo público;
   - `foto.bmp`: imagem BMP 24 bits sem compressão fotografada pela dupla;
   - `audio.wav`: áudio WAV PCM sem compressão gravado pela dupla;
   - `comprimido.jpg` (ou `.mp3` / `.zip`): arquivo já comprimido à escolha da dupla.
2. Execute a pipeline completa com o valor `m` da dupla:
```bash
python rodar_experimentos.py --m <M_DA_DUPLA> --corpus-dir corpus/real --build-pdf
```
Para testar o fluxo completo antes de adicionar os arquivos reais, utilize `--allow-fixtures`:
```bash
python rodar_experimentos.py --m 42 --allow-fixtures --build-pdf
```

## Testes Automatizados e Empacotamento da Entrega
```bash
# Rodar todos os testes unitários e de integração (inclui os 4 casos de borda)
python -m unittest discover -s tests -v

# Gerar o arquivo .zip final para envio no Aprender (exclui arquivos pesados do corpus)
python empacotar_entrega.py
```

