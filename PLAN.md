# Plano Executável — Projeto Final ENE0211 (Compactador de Huffman)

## 1. Classificação e Escopo
- **Track**: From scratch — a pasta `C:\Users\NAT23\OneDrive\Documents\Faculdade\Teoria da Informação` contém apenas a especificação `projeto final.pdf` (verified: `Get-ChildItem -Force`).
- **Objetivo**: Implementar um compactador/descompactador CLI por codificação de Huffman em Python puro (biblioteca padrão), um gerador da fonte sintética geométrica truncada, uma pipeline automatizada de experimentos com verificação SHA-256, o `README.md`, o relatório analítico em LaTeX/PDF (máx. 8 páginas) e a estrutura do anexo obrigatório de documentação de uso de IA, tudo sob histórico Git local e pronto para regeneração em um comando quando a dupla inserir seus arquivos próprios (user; verified: `projeto final.pdf`).
- **Fora de escopo (ação manual da dupla antes da entrega em 29/11/2026 até 23h59)**: fotografar a imagem BMP 24 bits sem compressão, gravar o áudio WAV PCM sem compressão, escolher o arquivo já comprimido (JPEG, MP3 ou ZIP), informar nomes/matrículas e o parâmetro `m`, preencher/revisar os 3 ou mais erros/limitações identificados na saída da IA no anexo (Parte IV.3), publicar o repositório Git em remoto (GitHub/GitLab) e preparar a arguição oral individual (verified: `projeto final.pdf`; user).

## 2. Ambiente e Dependências
- **Runtime**: Python 3.11.3 em `C:\Users\NAT23\anaconda3\python.exe` (verified: `Get-Command`, `python --version`).
- **Compactador (`huffman.py`)**: 100% biblioteca padrão do Python (`argparse`, `collections`, `heapq`, `math`, `os`, `struct`, `sys`, `hashlib`, `json`, `pathlib`), sem bibliotecas que implementem Huffman (user; verified: `projeto final.pdf`).
- **Scripts auxiliares e relatório**: `numpy` (amostragem rápida dos 5x10^6 bytes da fonte sintética), `PIL`/Pillow (conversão BMP→PNG sem perdas para a Parte III.2.6), `matplotlib` (gráficos opcionais) e `pdflatex` (MiKTeX) para compilação do PDF, todos disponíveis no ambiente local (verified: `Get-Command`, `importlib.util.find_spec`).
- **Controle de versão**: `git` disponível em `C:\Program Files\Git\cmd\git.exe` (verified: `Get-Command`).

## 3. Arquitetura e Estrutura de Arquivos
```text
Teoria da Informação/
├── huffman.py                 # CLI principal: -c (compactar) e -d (descompactar)
├── gerador_sintetico.py       # Gera fonte geométrica truncada (5e6 bytes) e calcula H(X) teórico
├── rodar_experimentos.py      # Gera bordas/fixtures, roda corpus, valida SHA-256, compara BMP vs PNG e gera LaTeX/PDF
├── empacotar_entrega.py       # Gera o .zip final para o Aprender (excluindo arquivos grandes do corpus)
├── tests/
│   └── test_huffman.py        # Testes unitários e de integração (4 casos de borda, corrupção, benchmark)
├── corpus/
│   ├── real/                  # Local para os arquivos reais: foto.bmp, audio.wav, comprimido.(jpg|mp3|zip), texto_pt.txt
│   └── gerados/               # Saídas temporárias: fonte sintética, 4 casos de borda e fixtures (no .gitignore)
├── relatorio/
│   ├── relatorio.tex          # Relatório analítico (máx. 8 páginas) com \input{resultados_auto.tex}
│   ├── resultados_auto.tex    # Tabela III.1 e macros numéricas geradas automaticamente por rodar_experimentos.py
│   └── relatorio.pdf          # PDF compilado via pdflatex
├── anexo_ia.md                # Estrutura completa da Parte IV (itens 1–4, com marcadores de revisão da dupla)
├── README.md                  # Configuração, uso, regeneração em um comando e marcadores de identificação da dupla
└── .gitignore                 # Ignora corpus/gerados/, *.huff, auxiliares do LaTeX e .zip de entrega
```
- **Organização modular**: escolha do executor (`executor's choice`), separando compactador, gerador, experimentos e relatório para facilitar a explicação na arguição oral (verified: `projeto final.pdf`).

## 4. Especificação Técnica

### 4.1 Formato Binário do Arquivo `.huff` (Cabeçalho + Payload)
Formato canônico, determinístico e compacto [assumed: cabeçalho binário próprio `HUF1` com comprimentos canônicos atende à exigência de "uma área de cabeçalho com informações que permitam reconstruir a árvore do código" — if wrong: substituir tabela de comprimentos canônicos por tabela de frequências `uint64` mantendo a mesma interface CLI]:
1. **Magic**: 4 bytes `b"HUF1"`.
2. **Modo (`mode`)**: 1 byte (`uint8`):
   - `0` = arquivo vazio (`orig_size == 0`) → cabeçalho termina após `orig_size` (13 bytes totais, 0 bytes de payload, H_hat = 0, L = 0).
   - `1` = símbolo único distinto (`num_unique == 1`, cobre arquivos de 1 byte e 10^6 repetições) → segue 1 byte `symbol` (14 bytes totais, 0 bytes de payload, H_hat = 0, L = 0; decodificação grava `bytes([symbol]) * orig_size`) (user).
   - `2` = Huffman canônico padrão (`num_unique >= 2`):
     - `padding_bits`: 1 byte (`0..7`, bits de *zero-padding* no último byte do payload).
     - `num_symbols_minus_1`: 1 byte (`0..255`, representando `1..256` símbolos distintos).
     - Tabela de comprimentos canônicos: `num_symbols` pares `(symbol: uint8, bit_length: uint8)` ordenados por `symbol` (máximo 256 * 2 = 512 bytes; cabeçalho total entre 19 e 527 bytes).
     - Payload: sequência de bits das palavras-código canônicas (ordenadas por `(bit_length, symbol)`), seguida de `padding_bits` bits `0`.
3. **Tamanho original (`orig_size`)**: 8 bytes big-endian (`uint64`), imediatamente após `mode`.

### 4.2 Interface CLI (`huffman.py`)
- **Compactação**: `python huffman.py -c <caminho> [-o <saida>] [--json]`
  - Saída padrão quando `-o` omitido: `<caminho>.huff` [assumed: segue o exemplo `meucompactador -c livro.txt` → `livro.txt.huff` de `projeto final.pdf` — if wrong: ajustar convenção de sufixo].
  - Imprime na saída padrão: (i) entropia estimada H_hat (em bits/símbolo), (ii) comprimento médio do código L (em bits/símbolo) e (iii) taxa de compressão (`orig_size / comp_size`; para 0 bytes, reporta `0.0` sem divisão por zero) (verified: `projeto final.pdf`).
  - Com `--json`, emite métricas exatas (`orig_bytes`, `header_bytes`, `padding_bits`, `payload_bytes`, `comp_bytes`, `h_hat`, `L`, `ratio`, `l_over_h`) para consumo por `rodar_experimentos.py`.
- **Descompactação**: `python huffman.py -d <caminho> [-o <saida>]`
  - Saída padrão quando `-o` omitido: remove `.huff` do final do caminho (ou usa `<caminho>.decoded` se não terminar em `.huff`) [assumed: segue o exemplo `meucompactador -d livro.txt.huff` de `projeto final.pdf` — if wrong: usar `.decoded` por padrão].
  - Valida magic, modo, tamanho do cabeçalho e quantidade exata de bytes decodificados; em erro de leitura/corrupção, retorna código de saída não nulo, mensagem clara em `stderr` e remove qualquer arquivo parcial.
- **Alvos de desempenho em Python puro**:
  - Codificação com tabela pré-computada `(code_int, code_len)` por byte e acumulador inteiro esvaziado em blocos para `bytearray` [assumed: compacta 5x10^6 bytes em <= 10 s em Python 3.11 — if wrong: otimizar por chunking de 64 KB ou lookup de pares de bytes na Fase 2].
  - Decodificação canônica com tabela de prefixos (LUT de 8–12 bits para códigos curtos + fallback bit-a-bit) [assumed: descompacta 5x10^6 bytes em <= 15 s — if wrong: ajustar tamanho da LUT na Fase 2].

### 4.3 Fonte Sintética (`gerador_sintetico.py`)
- Aceita `--m <int 0..99>` (ou lê `${DUPLA_M}`, ou calcula via `--mat1 <int> --mat2 <int>` sem gravar matrículas no código) [assumed: valor de teste `--m 42` apenas nas fixtures de validação — if wrong: substituído pelo `m` real da dupla ao regenerar].
- Calcula exatamente conforme Parte II.1 de `projeto final.pdf` (verified: `projeto final.pdf`):
  - `k = 4 + (m mod 5)`
  - `r = 0.55 + 0.02 * (floor(m / 5) mod 10)`
  - `p_i = (r^i * (1 - r)) / (1 - r^k)` para `i = 0, ..., k - 1`
  - Entropia teórica `H(X) = -sum(p_i * log2(p_i))`.
- Gera arquivo binário de 5x10^6 bytes com semente fixa (`--seed 42`) via `numpy.random.default_rng` e executa experimento auxiliar com 10^3 bytes para embasar quantitativamente a Parte III.2.2 (verified: `projeto final.pdf`).

### 4.4 Pipeline de Experimentos e Relatório (`rodar_experimentos.py` + `relatorio.tex`)
- **Corpus de 9 arquivos**:
  1. Fonte sintética (5x10^6 bytes)
  2. Texto em português >= 1.048.576 bytes de acervo público (registrando obra e procedência) [assumed: acesso à internet disponível na Fase 3 para baixar texto público — if wrong: a dupla coloca um `.txt` público >= 1 MB em `corpus/real/texto_pt.txt`]
  3. Imagem BMP 24 bits sem compressão (`corpus/real/foto.bmp`; fixture temporária `[FIXTURE]` na validação inicial até a dupla copiar a foto real) (user)
  4. Áudio WAV PCM sem compressão (`corpus/real/audio.wav`; fixture temporária `[FIXTURE]` até a dupla copiar o áudio real) (user)
  5. Arquivo já comprimido (`corpus/real/comprimido.*`, JPEG/MP3/ZIP; fixture temporária `[FIXTURE]` até a dupla copiar o arquivo real) (user)
  6. Borda (a): arquivo vazio (0 bytes)
  7. Borda (b): arquivo de 1 único byte
  8. Borda (c): símbolo único repetido 10^6 vezes
  9. Borda (d): todos os 256 valores de byte com frequências muito próximas (1.024.000 bytes com variação controlada +-2) (verified: `projeto final.pdf`).
- **Verificações automatizadas**:
  - Comparação de hash SHA-256 original vs. descompactado em 100% dos 9 arquivos.
  - Checagem automática de `H_hat <= L < H_hat + 1` em todos os arquivos e `H(X) <= L < H(X) + 1` na fonte sintética.
  - Decomposição exata em bytes das 3 perdas abaixo de `8 / L` para pelo menos dois arquivos (Parte III.2.3): (i) `header_bytes`, (ii) `padding_bits / 8`, (iii) redundância `(L - H_hat) * N / 8`.
  - Conversão BMP → PNG sem perdas via `PIL` e comparação quantitativa das taxas de compressão (Parte III.2.6).
- **Relatório (`relatorio/relatorio.tex` → `relatorio/relatorio.pdf`)**:
  - Máximo de 8 páginas (verified: `projeto final.pdf`), conferido automaticamente após a compilação.
  - Contém Tabela III.1 completa, hashes SHA-256 de verificação, banner explícito caso ainda esteja em modo `[FIXTURE]` e respostas analíticas completas para os 7 itens da Parte III.2 preenchidas pelos valores reais do experimento.
- **Regeneração em um comando**: `python rodar_experimentos.py --m <M> --corpus-dir corpus/real --build-pdf` (user).

## 5. Landmines & Adaptações
- **Arquivos autorais ainda ausentes (foto BMP, áudio WAV, `m`)** → pipeline parametrizada com aviso explícito `[FIXTURE]` no relatório enquanto fixtures temporárias estiverem em uso, evitando envio acidental de resultados provisórios (user; verified: `projeto final.pdf`).
- **Caso degenerado (10^6 símbolos idênticos)** → modo `1` com 0 bits de payload e reconstrução pelo cabeçalho (`L = 0`), evitando código vazio e mantendo `H_hat <= L < H_hat + 1` estrito em todo o corpus (user; verified: `projeto final.pdf`).
- **Desempenho em Python puro para 5–20 MB** → empacotamento inteiro por blocos + LUT de decodificação validados por benchmark explícito na Fase 2.
- **Risco de sobrescrita no modo `-d`** → testes e pipeline sempre passam `-o` para arquivo temporário antes da comparação SHA-256.
- **Integridade acadêmica na Parte IV (Anexo de IA)** → `anexo_ia.md` entrega a estrutura obrigatória completa (itens 1–4) sem fabricar erros fictícios, marcando claramente onde a dupla documenta sua revisão real (verified: `projeto final.pdf`).

## 6. Fases de Execução

### Fase 1 — Verificação de Premissas e Setup do Repositório
1. Inicializar Git local (`git init`), criar `.gitignore` e registrar commit inicial.
2. Validar `pdflatex` (MiKTeX) compilando um `.tex` mínimo em português (`babel`, `amsmath`, `booktabs`, `geometry`) com `-interaction=nonstopmode` (fallback: ajustar preâmbulo mínimo ou usar `xelatex`).
3. Verificar obtenção de texto público em português >= 1.048.576 bytes (fallback: instrução e checagem local em `corpus/real/texto_pt.txt`).

### Fase 2 — Compactador/Descompactador (`huffman.py`) e Testes
1. Implementar árvore de Huffman (`heapq` com desempate determinístico), cálculo de comprimentos e atribuição de códigos canônicos.
2. Implementar cabeçalho `HUF1` (modos `0`, `1`, `2`), escrita bit-a-bit com *zero-padding* e decodificação rápida com validação de corrupção.
3. Implementar CLI (`-c`, `-d`, `-o`, `--json`) imprimindo `H_hat`, `L` e taxa de compressão.
4. Criar `tests/test_huffman.py` (4 casos de borda, arquivos variados, corrupção de cabeçalho/payload e benchmark de 5 MB: <= 10 s compressão, <= 15 s descompactação).
5. Executar `python -m unittest discover -s tests` e registrar commit Git.

### Fase 3 — Gerador Sintético (`gerador_sintetico.py`) e Pipeline (`rodar_experimentos.py`)
1. Implementar `gerador_sintetico.py` com cálculo fechado de `m, k, r, H(X)`, geração de 5x10^6 bytes e experimento auxiliar de 10^3 bytes.
2. Implementar `rodar_experimentos.py` para gerar os 4 casos de borda, ler `corpus/real/` (ou criar fixtures temporárias com `--allow-fixtures`), executar compactação/descompactação, conferir SHA-256 em 100% dos arquivos, validar `H_hat <= L < H_hat + 1`, decompor as 3 causas de perda em bytes (Parte III.2.3), comparar BMP vs PNG via `PIL` (Parte III.2.6) e exportar `resultados.json` + `relatorio/resultados_auto.tex`.
3. Rodar a pipeline completa em modo fixture (`--m 42 --allow-fixtures`), validar todas as invariantes e registrar commit Git.

### Fase 4 — Relatório LaTeX/PDF, `README.md`, Anexo de IA e Empacotamento
1. Escrever `relatorio/relatorio.tex` importando `resultados_auto.tex`, contendo Tabela III.1, hashes SHA-256 e as 7 análises da Parte III.2, respeitando o limite de 8 páginas.
2. Compilar `relatorio/relatorio.pdf` via `pdflatex` (2 passagens) e verificar programaticamente páginas <= 8 e zero erros/referências indefinidas.
3. Escrever `README.md` (dependências, uso CLI, comando único de regeneração e marcadores para nomes/matrículas e URL do repositório) e `anexo_ia.md` (estrutura completa dos 4 itens da Parte IV).
4. Implementar `empacotar_entrega.py` para gerar o `.zip` de entrega (excluindo arquivos grandes do corpus), validar ponta a ponta e registrar commit final.

## 7. Critérios de Conclusão
- `python -m unittest discover -s tests` passa 100% (incluindo os 4 casos de borda obrigatórios).
- SHA-256 do arquivo original == SHA-256 do arquivo descompactado em 100% dos 9 arquivos do corpus.
- `H_hat <= L < H_hat + 1` verificado em todos os arquivos e `H(X) <= L < H(X) + 1` verificado na fonte sintética.
- `relatorio/relatorio.pdf` compila sem erros e possui <= 8 páginas.
- Comando único `python rodar_experimentos.py --m <M> --corpus-dir corpus/real --build-pdf` regenera métricas, tabela e PDF de ponta a ponta.
- Repositório Git local contém histórico incremental de commits cobrindo todas as fases.

## 8. Assumptions Ledger (Decisões Padrão Tomadas em Seu Nome)
- **Formato do cabeçalho**: binário `HUF1` com Huffman canônico `(symbol, bit_length)` [assumed: aceito pela especificação — if wrong: trocar por tabela de frequências `uint64`].
- **Convenção de saída do CLI**: `-c <arq>` gera `<arq>.huff` e `-d <arq>.huff` gera `<arq>` (com `-o` opcional) [assumed: alinhado ao exemplo de `projeto final.pdf` — if wrong: usar sufixo `.decoded` por padrão].
- **Compilação LaTeX**: `pdflatex` (MiKTeX) compila pacotes básicos em português sem prompt interativo [assumed: verificado na Fase 1 — if wrong: usar preâmbulo mínimo ou `xelatex`].
- **Desempenho Python puro**: 5 MB em <= 10 s (compressão) e <= 15 s (descompactação) [assumed: validado por benchmark na Fase 2 — if wrong: otimizar com LUT de 8–12 bits].
- **Texto público >= 1 MB**: baixado de acervo público na Fase 3 [assumed: acesso à internet disponível — if wrong: a dupla coloca um `.txt` público >= 1 MB em `corpus/real/texto_pt.txt`].
- **Valor de teste `m`**: `--m 42` usado apenas nas fixtures iniciais de validação [assumed: substituído pelo `m` real da dupla via `--m` ou `${DUPLA_M}` na regeneração final].

