# Anexo — Documentação do Uso de Ferramentas de IA (Parte IV)

Este documento cumpre a exigência da Parte IV de `projeto final.pdf` e está sincronizado com o Apêndice A de `relatorio/relatorio.pdf`.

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
  - Revisão crítica dos entregáveis (incluindo correções de unidade, estrutura de capa/sumário e solicitação da auditoria adversarial multiagente) e estudo do código/resultados para a arguição oral individual.

---

## 2. Histórico de Prompts Efetivamente Utilizados
O histórico integral de todos os 27 prompts está detalhado em `relatorio_prompts_tarefas.md` (incluído no pacote de entrega). Os grupos principais de comandos foram:
1. *"Faça o trabalho especificado no arquivo .pdf"* — seguido das decisões de planejamento (*"Pode ser em python mesmo"*, *"Pode fazer a entrega completa"*, *"Pode gerar a pipeline parametrizada"*, *"Siga o recomendado"*, *"sim"*, *"Aprovado"*, *"Salve o plano"*, *"Execute o plano em PLAN.md"*).
2. *"É possível gerar um arquivo .bmp a partir de um jpeg..."* e *"Adicionei ao corpus real uma foto em jpeg, transforme-a em .bmp"*.
3. *"Tem um arquivo .wav na pasta tbm, modifique-o para ficar no padrão que o algoritmo reconhece. Uma pergunta, O trabalho especifica o que deve estar contido no arquivo .zip/;jpg/.mp3?"*
4. *"Já estão aí todos os arquivos necessários?"*, *"O valores da matrícula são 211027302 e 211038502"*, *"O arquivo .txt agora se adequa?"* e *"Faça isto"*.
5. *"O nome dos integrantes é Nathan Kaufmann Fonseca e Taariq De Jesus Padilha"* e *"Agora, crie um repositório no github para que eu possa compartilhar tudo o que está feito com meu colega."*
6. *"Me faça um relatório com todos os prompts e tarefas..."*, *"Transforme o relatório em um arquivo .md"*, *"...inclua um resumo de como o prompt padrão que eu utilizo em todas as conversas funciona"* e *"Este novo relatório já está no repositório do git?"* / *"Faça isto"*.
7. *"Ainda sinto que o relatório principal... está um pouco mal escrito... faltando a parte solicitada sobre quanto foi realizado por agentes de IA e quanto por alunos"*.
8. *"Me explique o que cada parte do código faz... O relatório principal deve ser mais organizado, com um sumário..."*, *"Na tabela, b/s pode ser interpretado como bits/segundo..."* e *"Faça com que o relatório possua uma primeira página só de capa..."*.
9. *"Aponte um agente para encontrar falhas no código e relatório... O outro agente deve representar o aluno..."*, *"Enquanto espera pela resposta do subagente, atualize os arquivos que estiverem desatualizados no github"* e *"Aplique todas as correções, inclua todos os novos prompts no relatorio_prompts_tarefas e no apêndice do relatório."*

---

## 3. Prompt Padrão Utilizado nas Conversas no Antigravity
Todas as interações seguiram a regra global do usuário **"The Dry-Run Interview — Ten Tracks, Zero Inventions"**:
- **Restrição do executor estranho**: gerar um plano completo e autossuficiente antes de escrever código.
- **Disciplina Zero Invenções**: classificar toda afirmação factual como `(user)`, `(verified: fonte)` ou `[assumed: padrão — risco]`.
- **Consultar antes de perguntar**: checar arquivos e comandos diretamente em vez de perguntar o que é verificável.
- **Contrato de perguntas**: no máximo uma pergunta por turno (limite de 14) com opção `Recommended:` justificada.
- **Fluxo em 5 etapas**: reconhecimento silencioso, ensaio/mapeamento de riscos (*landmines*), entrevista com *checkpoint*, aprovação com *Assumptions Ledger* e entrega.

---

## 4. Erros, Imprecisões ou Limitações Técnicas Identificados e Corrigidos (Item de Maior Peso)

1. **Estimativa teórica da complexidade descritiva no caso degenerado (Seção 4.5 de `relatorio.tex`)**
   - *O que a IA gerou:* estimou que descrever o par $(\text{símbolo}, N=10^6)$ em $\mathcal{O}(\log N)$ bits corresponderia a $\approx 10\text{--}14$ bytes.
   - *Por que estava errado:* $\log_2(256) + \lceil\log_2(10^6)\rceil = 8 + 20 = 28$ bits ($\approx 3,5\text{--}4$ bytes, taxa teórica $\approx 250.000\times$ e assintoticamente $\to\infty$ pois $H(X)=0$). Os 14 bytes obtidos vêm do cabeçalho fixo `HUF1` (4 B magic + 1 B modo + 8 B `uint64` + 1 B símbolo).
   - *Como foi corrigido:* a Seção 4.5 foi reescrita distinguindo o mínimo teórico de informação (28 bits $\approx 3,5\text{--}4$ B) dos 14 B do contêiner fixo `HUF1`.

2. **Separação conceitual entre os limites de Shannon ($8/\hat{H}$) e de Huffman ($8/L$) (Seção 4.3)**
   - *O que a IA gerou:* somou `(i) cabeçalho + (ii) padding + (iii) redundância inteira N(L - H_hat)/8` ao explicar a queda abaixo de $8/L$.
   - *Por que estava impreciso:* a razão $8/L$ já inclui a redundância inteira; `(iii)` explica a queda de $8/\hat{H}$ ($3,7460$ e $1,7550$) para $8/L$ ($3,7252$ e $1,7390$), enquanto apenas `(i) + (ii)` ($31,25$ B e $221,25$ B) explicam a queda de $8/L$ para a taxa observada ($3,7251$ e $1,7389$).
   - *Como foi corrigido:* `rodar_experimentos.py` e a Seção 4.3 passaram a reportar explicitamente a transição em dois níveis ($8/\hat{H} \to 8/L \to \text{taxa observada}$).

3. **Validação de bits nulos no *zero-padding*, `MODE_HUFFMAN` vazio e razão $0/0$ no JSON (`huffman.py`)**
   - *O que a IA gerou:* `decompress_bytes` verificava apenas a quantidade de bits residuais (`remaining_bits != padding_bits`) sem checar se esses bits eram zero (`bit_buf != 0`), não rejeitava `MODE_HUFFMAN` com `orig_size == 0`, podia falhar se o arquivo se chamasse literalmente `.huff`, e `compress_bytes` retornava `"l_over_h": 1.0` quando $\hat{H}=0$ e $L=0$.
   - *Por que estava errado:* corrupção nos bits de padding passaria despercebida e $0/0$ é indeterminado (`None`/`null`).
   - *Como foi corrigido:* adicionadas validações estritas em `decompress_bytes`, proteção em `default_output_path` usando `input_path.name`, escrita atômica com `tempfile.mkstemp`, retorno `l_over_h = None` para $\hat{H}=0$ e novos testes unitários (incluindo árvores com códigos $> 10$ bits para exercitar o *fallback* fora da LUT).

4. **Análise estatística assintótica de $\hat{H}$ em $N=5\times 10^6$ vs. $N=10^3$ (Seção 4.2)**
   - *O que a IA gerou:* comparou diretamente uma única amostra de $5\times 10^6$ (erro $0,000150$) com a média de 20 amostras de $10^3$ (erro $0,034819$, razão $\approx 232\times$) dizendo confirmar o fator $\sqrt{5000}\approx 70,7\times$, sem calcular a variância teórica nem o viés do estimador.
   - *Por que estava incompleto:* a realização única de $5\times 10^6$ caiu por acaso a $0,26\,\sigma_{\hat{H}}$ da média teórica.
   - *Como foi corrigido:* `gerador_sintetico.py` passou a calcular programaticamente $\sigma_I = \sqrt{\text{Var}(-\log_2 p_X)} = 1,270848$ bits/símbolo, $\sigma_{\hat{H}}(5\times 10^6) = 0,000568$, $\sigma_{\hat{H}}(10^3) = 0,040188$ (razão exata $70,71\times$) e o viés negativo de Miller–Madow $-\frac{k-1}{2N\ln 2} = -0,00505$ bits/símbolo.

5. **Formatação da taxa do arquivo comprimido, unidade `b/s` e ambiguidade de arquivos no pipeline**
   - *O que a IA gerou:* exibia `1.0000` na Tabela 1 para o arquivo ZIP que expandiu (+527 B, taxa real $0,999972 < 1$), abreviava `bits/símbolo` como `b/s` e escolhia silenciosamente `*.jpg` antes de `*.zip` em `corpus/real/`.
   - *Como foi corrigido:* `rodar_experimentos.py` agora formata taxas próximas de 1 com 6 casas decimais (`0,999972`), padroniza vírgula decimal em todas as tabelas/macros, escreve `bits/símbolo` por extenso, valida cabeçalhos BMP 24 bits e WAV PCM e bloqueia múltiplos candidatos a arquivo comprimido.

---

## 5. Trechos do Código e do Relatório Escritos Integralmente pela Dupla
Nenhum módulo de código Python nem seção do arquivo LaTeX foi digitado manualmente linha a linha pelos alunos. A produção integralmente humana da dupla correspondeu às decisões de arquitetura no planejamento, à produção e coleta do corpus real (`foto.bmp`, `My recording 1.wav`, `biblia-em-txt.txt` e `Rationality - From AI to Zombies.zip`), ao fornecimento das matrículas, à revisão crítica dos documentos e ao preparo para a arguição oral individual.

---

## 6. Revisão Crítica por Orquestrador e Subagentes (Pente-Fino)
Por comando da dupla, o agente principal atuou como **orquestrador** de uma simulação de banca em três turnos entre dois subagentes independentes:
1. **`professor_avaliador`**: auditou o projeto contra `projeto final.pdf` e levantou 13 apontamentos (`P1` a `P13`).
2. **`aluno_defensor`**: respondeu ponto a ponto, defendendo a convenção CLI `-d arq.huff -> arq` com base no exemplo do enunciado e detalhando correções para os pontos procedentes.
3. **Veredito e aplicação**: o `professor_avaliador` validou a defesa parcial, refinou o valor exato de $\sigma_I = 1,270848$ bits/símbolo e aprovou o pacote de correções aplicado integralmente nesta versão final.
