# Anexo — Documentação do Uso de Ferramentas de IA (Parte IV)

Este documento cumpre a exigência da Parte IV de `projeto final.pdf` e também consta como Apêndice A em `relatorio/relatorio.pdf`.

---

## 1. Ferramentas Utilizadas e Divisão Real do Trabalho
- **Assistente de IA utilizado**: Antigravity (Gemini 4).
- **O que foi produzido pelo agente de IA (sob direção da dupla)**:
  - Implementação completa do código-fonte: `huffman.py`, `gerador_sintetico.py`, `rodar_experimentos.py`, `empacotar_entrega.py` e suíte de testes `tests/test_huffman.py`.
  - Redação e estruturação do relatório em LaTeX (`relatorio/relatorio.tex`) integrado às métricas geradas automaticamente (`relatorio/resultados_auto.tex`), bem como do `README.md`.
  - Conversão da fotografia original de JPEG para BMP 24 bits (`corpus/real/foto.bmp`), inspeção do cabeçalho RIFF/WAVE de `corpus/real/My recording 1.wav`, criação do repositório GitHub (`https://github.com/Nathankfonseca/ene0211-huffman`) e empacotamento do `.zip` final.
- **O que foi realizado integralmente pela dupla (alunos)**:
  - Direcionamento das decisões de projeto na etapa de planejamento (escolha da linguagem Python 3.11, opção pela entrega completa com pipeline parametrizada e decisão de codificar o caso degenerado de símbolo único com 0 bits de payload e $L = 0$).
  - Coleta e produção de todo o corpus real exclusivo da dupla: captura da fotografia original, gravação do áudio de voz em WAV PCM (`My recording 1.wav`), obtenção do texto público em português $\ge 1$ MB (`biblia-em-txt.txt`) e seleção do arquivo já comprimido (`Rationality - From AI to Zombies.zip`).
  - Fornecimento das matrículas (`211027302` e `211038502`, definindo $m = 4$) e identificação dos integrantes.
  - Revisão crítica dos entregáveis (incluindo identificação de que o texto inicial do relatório estava artificial/genérico e sem a declaração transparente de uso de IA) e estudo do código/resultados para a arguição oral individual.

---

## 2. Prompts Efetivamente Utilizados (Apanhado Representativo)
O histórico integral de todos os 20 prompts está registrado em `relatorio_prompts_tarefas.md`. Os principais comandos utilizados foram:
1. *"Faça o trabalho especificado no arquivo .pdf"* — seguido das respostas às perguntas de planejamento (*"Pode ser em python mesmo"*, *"Pode fazer a entrega completa"*, *"Pode gerar a pipeline parametrizada"*, *"Siga o recomendado"*, *"Salve o plano"*, *"Execute o plano em PLAN.md"*).
2. *"É possível gerar um arquivo .bmp a partir de um jpeg, mesmo perdendo qualidade com interpolação ou algo do tipo?"* e *"Adicionei ao corpus real uma foto em jpeg, transforme-a em .bmp"*.
3. *"Tem um arquivo .wav na pasta tbm, modifique-o para ficar no padrão que o algoritmo reconhece. Uma pergunta, O trabalho especifica o que deve estar contido no arquivo .zip/;jpg/.mp3?"*
4. *"Já estão aí todos os arquivos necessários?"*, *"O valores da matrícula são 211027302 e 211038502"*, *"O arquivo .txt agora se adequa?"* e *"Faça isto"*.
5. *"O nome dos integrantes é Nathan Kaufmann Fonseca e Taariq De Jesus Padilha"* e *"Agora, crie um repositório no github para que eu possa compartilhar tudo o que está feito com meu colega."*
6. *"Ainda sinto que o relatório principal para o trabalho está um pouco mal escrito. Está um tanto na cara que foi escrito por IA, e está faltando a parte solicitada no trabalho sobre quanto do projeto foi realizado por agentes de IA e quanto foi realizado por alunos (pode ser sincero nesta parte)."*

---

## 3. Erros, Imprecisões ou Limitações Técnicas Identificados (Item de Maior Peso)

1. **Inconsistência numérica por arredondamento na análise do arquivo comprimido (`relatorio.tex`)**
   - *O que a IA gerou:* na primeira versão do relatório, o texto escrevia `(taxa \CompRatio < 1)` com 4 casas decimais, o que compilava no PDF como `(taxa 1.0000 < 1)` para o arquivo `Rationality - From AI to Zombies.zip` (18.668.276 B → 18.668.803 B).
   - *Por que estava errado/impreciso:* afirmar matematicamente `1.0000 < 1` é inconsistente; a taxa real é $18.668.276 / 18.668.803 \approx 0{,}999972 < 1$, que só arredondou para `1,0000` por causa da precisão de 4 casas.
   - *Como foi corrigido:* a Seção 4.4 de `relatorio.tex` foi reescrita explicitando o valor exato ($0{,}999972 < 1$), o acréscimo real de 527 bytes e o motivo do arredondamento na tabela.

2. **Precedência ambígua na seleção do arquivo já comprimido (`rodar_experimentos.py`)**
   - *O que a IA gerou:* o script procurava arquivos em `corpus/real/` na ordem `*.jpg`, `*.jpeg`, `*.mp3`, `*.zip`.
   - *Por que estava limitado:* após a conversão da foto original em `.jpeg` para `foto.bmp`, o `.jpeg` permaneceu na pasta; com essa precedência, o script teria usado a própria foto `.jpeg` como arquivo já comprimido em vez do `.zip` escolhido pela dupla (`Rationality - From AI to Zombies.zip`).
   - *Como foi corrigido:* detectou-se a ambiguidade na auditoria de `corpus/real/` e removeu-se o `.jpeg` original da pasta antes da execução definitiva.

3. **Comandos incompatíveis com PowerShell 5.1 (`&&`)**
   - *O que a IA gerou:* ao automatizar compilação do PDF, empacotamento e testes em uma linha, o agente usou `&&` como separador de comandos (sintaxe de Bash / PowerShell 7+).
   - *Por que estava errado:* no PowerShell 5.1 do Windows, `&&` gera erro de parser (`The token '&&' is not a valid statement separator in this version`), abortando o fluxo.
   - *Como foi corrigido:* reescreveu-se o comando usando `;` combinado com `$ErrorActionPreference = 'Stop'` e verificação explícita de `$LASTEXITCODE`.

4. **Falha na obtenção automática de texto público $\ge 1$ MB e estilo genérico da primeira versão do relatório**
   - *O que a IA gerou:* tentativas automáticas de download no Project Gutenberg (HTTP 503) e no GitHub (HTTP 404 em 2 de 3 arquivos, totalizando apenas 392 KB) não atingiram 1 MB, deixando o primeiro relatório em modo *fixture* e com descrições genéricas do corpus (sem citar obra, resolução do BMP, parâmetros do WAV nem o nome do ZIP).
   - *Por que estava limitado:* o enunciado exige texto real $\ge 1$ MB com obra e procedência indicadas, além de análise específica dos dados da dupla.
   - *Como foi corrigido:* a dupla forneceu manualmente `biblia-em-txt.txt` (4.055.830 bytes), reexecutou a pipeline sem fixtures e solicitou a reescrita completa do relatório com prosa técnica mais natural, dados concretos do corpus e transparência integral sobre o uso de IA.

---

## 4. Trechos do Código e do Relatório Escritos Integralmente pela Dupla
Sendo integralmente sinceros: **nenhum módulo de código Python nem seção do arquivo LaTeX foi digitado manualmente linha a linha pelos alunos** — o código e o texto em LaTeX foram produzidos pelo agente de IA a partir dos requisitos de `projeto final.pdf` e das decisões de projeto definidas pela dupla.

A produção integralmente humana da dupla correspondeu a:
- Decisões de arquitetura e especificação tomadas no planejamento (linguagem, formato/pipeline parametrizada, tratamento do caso degenerado com $L = 0$);
- Captura da fotografia original (`foto.bmp`), gravação do áudio de voz (`My recording 1.wav`), seleção de `biblia-em-txt.txt` e de `Rationality - From AI to Zombies.zip`;
- Fornecimento das matrículas e revisão crítica do relatório e da aderência ao enunciado;
- Compreensão do código e dos resultados para a arguição oral individual.

---

## 5. Revisão Crítica por Orquestrador e Subagentes (Pente-Fino)
Por instrução da dupla, o agente principal atuou como **orquestrador** de uma revisão adversarial em três turnos utilizando dois subagentes independentes:
1. **`professor_avaliador`**: inspecionou todos os arquivos do projeto contra `projeto final.pdf` e levantou 13 apontamentos técnicos (`P1` a `P13`), abrangendo detalhamento de procedência/reprodutibilidade do corpus, distinção matemática entre o limite teórico $\lceil\log_2 N\rceil+8 \approx 28$ bits ($\approx 3,5\text{--}4$ B) e os 14 B do cabeçalho fixo `HUF1`, separação conceitual entre $8/\hat{H}$ e $8/L$, variância assintótica $\sigma_{\hat{H}} = \sigma_I/\sqrt{N}$ ($\sigma_I \approx 1,2708$ bits/símbolo) com viés de Miller–Madow e validações adicionais de *zero-padding* no decodificador.
2. **`aluno_defensor`**: analisou os arquivos reais e respondeu ponto a ponto, defendendo escolhas aderentes ao enunciado (como a convenção padrão `-d arquivo.txt.huff -> arquivo.txt`) e especificando correções para os pontos procedentes.
3. **Veredito do `professor_avaliador`**: validou a defesa parcial em `P6`, refinou o cálculo exato de $\sigma_I = 1,270848$ bits/símbolo e consolidou a lista final de achados.
