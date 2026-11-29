# Relatório de Prompts e Tarefas Realizadas — Projeto ENE0211

Este documento registra todos os prompts enviados pelo usuário e as respectivas tarefas executadas com auxílio de IA (Antigravity / Gemini 4) durante o desenvolvimento do projeto de compactador por codificação de Huffman.

---

## 1. Prompts do Usuário (Ordem Cronológica)

1. **`Faça o trabalho especificado no arquivo .pdf`**  
   Leitura de `projeto final.pdf`, inventário do ambiente (`python`, `git`, `pdflatex`) e início da entrevista de planejamento.
2. **`Pode ser em python mesmo`**  
   Definição da linguagem de implementação (Python 3.11.3).
3. **`Pode fazer a entrega completa`**  
   Definição do escopo completo: código, pipeline experimental, `README.md`, relatório analítico em PDF e estrutura do anexo de IA.
4. **`Pode gerar a pipeline parametrizada`**  
   Escolha de pipeline parametrizada (com fixtures temporárias inicialmente) e regeneração automática em um comando.
5. **`Siga o recomendado`**  
   Definição do tratamento do caso degenerado de símbolo único repetido ($10^6$ vezes): 0 bits de payload com reconstrução pelo cabeçalho ($L = 0$).
6. **`sim`**  
   Confirmação das premissas técnicas no checkpoint.
7. **`Aprovado`**  
   Aprovação do plano executável.
8. **`Salve o plano`**  
   Salvamento do plano em `PLAN.md`.
9. **`Execute o plano em PLAN.md`**  
   Execução das 4 fases do plano.
10. **`É possível gerar um arquivo .bmp a partir de um jpeg, mesmo perdendo qualidade com interpolação ou algo do tipo?`**  
    Esclarecimento técnico sobre decodificação JPEG → BMP 24 bits sem compressão.
11. **`Adicionei ao corpus real uma foto em jpeg, transforme-a em .bmp`**  
    Conversão da foto adicionada em `corpus/real/` para `corpus/real/foto.bmp`.
12. **`Tem um arquivo .wav na pasta tbm, modifique-o para ficar no padrão que o algoritmo reconhece. Uma pergunta, O trabalho especifica o que deve estar contido no arquivo .zip/;jpg/.mp3?`**  
    Inspeção do cabeçalho de `corpus/real/My recording 1.wav` e resposta sobre a Parte II.2 (item 4) do enunciado.
13. **`Já estão aí todos os arquivos necessários?`**  
    Auditoria de `corpus/real/` identificando o tamanho insuficiente de `memorias-postumas-de-bras-cubas.txt` (< 1 MB) e a presença de dois arquivos comprimidos.
14. **`O valores da matrícula são 211027302 e 211038502`**  
    Cálculo de $m = 4$ ($k = 8$, $r = 0{,}55$) e atualização das matrículas.
15. **`O arquivo .txt agora se adequa?`**  
    Verificação de `corpus/real/biblia-em-txt.txt` (4.055.830 bytes $\ge 1$ MB).
16. **`Faça isto`**  
    Execução da pipeline definitiva com o corpus real (`m = 4`), compilação do PDF e empacotamento.
17. **`O nome dos integrantes é Nathan Kaufmann Fonseca e Taariq De Jesus Padilha`**  
    Atualização dos nomes em `README.md` e `relatorio/relatorio.tex`, recompilação do PDF e reempacotamento.
18. **`Agora, crie um repositório no github para que eu possa compartilhar tudo o que está feito com meu colega.`**  
    Criação do repositório público no GitHub (`https://github.com/Nathankfonseca/ene0211-huffman`) e push do histórico.
19. **`Me faça um relatório com todos os prompts e tarefas que você realizou neste projeto`**  
    Consolidação do histórico completo de prompts e tarefas.
20. **`Transforme o relatório em um arquivo .md`**  
    Geração deste arquivo Markdown (`relatorio_prompts_tarefas.md`).
21. **`Agora, quero que o relatório inclua um resumo de como o prompt padrão que eu utilizo em todas as conversas funciona`** e **`Este novo relatório já está no repositório do git?`** / **`Faça isto`**  
    Inclusão da Seção 3 sobre o prompt padrão (*The Dry-Run Interview*) e envio de `relatorio_prompts_tarefas.md` ao GitHub.
22. **`Ainda sinto que o relatório principal para o trabalho está um pouco mal escrito. Está um tanto na cara que foi escrito por IA, e está faltando a parte solicitada no trabalho sobre quanto do projeto foi realizado por agentes de IA e quanto foi realizado por alunos (pode ser sincero nesta parte).`**  
    Reescrita completa de `relatorio/relatorio.tex` com tom acadêmico natural, dados reais do corpus e adição do Apêndice A e atualização de `anexo_ia.md` com declaração transparente de autoria.
23. **`Me explique o que cada parte do código faz, como se organizam as pastas e os arquivos gerados no diretório. O relatório principal deve ser mais organizado, com um sumário, os capítulos e seções bem divididas. Além disso, toda a parte IV deve estar em um apêndice bem dividido, onde devem constar todos os prompts que eu utilizei com o contexto do que foi realizado (como em relatorio_prompts_tarefas.md). Adicione uma seção à este apêndice descrevendo o prompt que utilizo por padrão nas minhas conversas no Antigravity.`**  
    Explicação da arquitetura de código e pastas, adição de sumário automático e divisão do Apêndice A em subseções numeradas.
24. **`Na tabela, b/s pode ser interpretado como bits/segundo ou bits/símbolo, deixe isto mais claro`**  
    Substituição de `b/s` por `bits/símbolo` por extenso na Tabela 1 e no corpo do relatório.
25. **`Faça com que o relatório possua uma primeira página só de capa do trabalho (há uma imagem com a logo da UnB no diretório). A segunda página deve ser dedicada somente ao sumário, depois pode começar o resto do trabalho. Deixe claro no sumário que A se refere à um apêndice e que os campos anteriores são capítulos regulares.`**  
    Adição da capa dedicada com `relatorio/logo_unb.png`, sumário exclusivo na página 2 separando **Seções Regulares (Capítulos)** e **Apêndice**, e recompilação em 7 páginas.
26. **`Aponte um agente para encontrar falhas no código e relatório ou partes fora de escopo (realizando as tarefas diferentes do que foi pedido), ele representará o professor durante a avaliação do projeto. O outro agente deve representar o aluno, podendo esclarecer ou defender a execução atual do trabalho. Depois do número de turnos que achar suficiente para uma conclusão, me escreva um relatório sobre os possíveis erros encontrados. Adicione uma seção ao apêndice do relatório descrevendo como se realizou este pente fino no trabalho por meio de um orquestrador e agentes.`** e **`Enquanto espera pela resposta do subagente, atualize os arquivos que estiverem desatualizados no github`**  
    Revisão multiagente (*Professor Avaliador* vs. *Aluno Defensor*) coordenada pelo orquestrador em 3 turnos, levantamento de 13 apontamentos (`P1`–`P13`), adição da subseção `A.6` e sincronização do GitHub.
27. **`Aplique todas as correções, inclua todos os novos prompts no relatorio_prompts_tarefas e no apêndice do relatório.`**  
    Aplicação integral das correções `P1`–`P13` no código, testes, pipeline, relatório LaTeX/PDF, documentação e pacote `.zip`.
28. **`Gostaria que a teoria por trás do que foi feito em cada etapa da implementação e resultados fosse explicada de forma mais detalhada. Da forma atual está um pouco dificil de entender.`**  
    Expansão didática passo a passo da fundamentação teórica na Seção 1 (modelo de fonte sem memória de 8 bits, autoinformação, construção da árvore, códigos canônicos, igualdade de Kraft e LUT de 10 bits) e na Seção 4 (teorema de Shannon, origem do $+1$, variância amostral $1/\sqrt{N}$, decomposição em dois níveis $8/\hat{H} \to 8/L \to \text{taxa observada}$, máxima entropia em arquivos já comprimidos, memória espacial 2D no PNG vs. ordem 0 no Huffman e análise do ranking).
29. **`Deixe o atual apêndico sobre o uso de IA em um documento separado, a fim de que o relatório analítico possa ser mais detalhista em suas explicações`**  
    Separação da documentação de uso de IA (Parte IV) em um documento PDF próprio (`relatorio/anexo_ia.tex` $\to$ `relatorio/anexo_ia.pdf`, além de `anexo_ia.md`), dedicando 100% do limite de páginas de `relatorio/relatorio.pdf` ao relatório analítico com explicações teóricas detalhadas.
30. **`Pode retirar o sumário tbm, pra ganhar mais uma página de explicação.`**  
    Remoção da página dedicada de sumário em `relatorio/relatorio.tex`, liberando espaço para incluir exemplo numérico passo a passo da geração de códigos de Huffman canônicos e espaçamento tipográfico mais amplo em 8 páginas totais.
29. **`Deixe o atual apêndico sobre o uso de IA em um documento separado, a fim de que o relatório analítico possa ser mais detalhista em suas explicações`**  
    Separação da documentação de uso de IA (Parte IV) em um documento PDF próprio (`relatorio/anexo_ia.tex` $\to$ `relatorio/anexo_ia.pdf`, além de `anexo_ia.md`), dedicando 100% do limite de páginas de `relatorio/relatorio.pdf` ao relatório analítico com explicações teóricas detalhadas.
30. **`Pode retirar o sumário tbm, pra ganhar mais uma página de explicação.`**  
    Remoção da página dedicada de sumário em `relatorio/relatorio.tex`, liberando espaço para incluir exemplo numérico passo a passo da geração de códigos de Huffman canônicos e espaçamento tipográfico mais amplo em 8 páginas totais.

---

## 2. Tarefas Realizadas

### Fase 1 — Planejamento, Setup e Validação de Ambiente
- Leitura e extração de requisitos de `projeto final.pdf`.
- Verificação das ferramentas instaladas (`Python 3.11.3`, `PIL`, `numpy`, `matplotlib`, `git`, `pdflatex`).
- Criação de `PLAN.md`, `.gitignore` e `corpus/real/README_CORPUS.txt`.
- Inicialização do repositório Git local (`ab68180`) e teste de compilação do `pdflatex` (MiKTeX) em português.

### Fase 2 — Implementação do Compactador e Testes
- Implementação de `huffman.py` em Python puro (apenas biblioteca padrão), com cabeçalho binário `HUF1`, modos `0` (vazio), `1` (símbolo único) e `2` (Huffman canônico com LUT de 10 bits).
- Implementação de `tests/test_huffman.py` com testes unitários e de integração (4 casos de borda, corrupção de cabeçalho/payload, códigos $> 10$ bits fora da LUT, CLI e benchmark de 5 MB).

### Fase 3 — Fonte Sintética e Pipeline Experimental
- Implementação de `gerador_sintetico.py` (distribuição geométrica truncada de $5 \times 10^6$ bytes, cálculo fechado de $H(X)$, variância assintótica $\sigma_{\hat{H}} = \sigma_I/\sqrt{N}$, viés de Miller–Madow e experimento auxiliar de $10^3$ bytes).
- Implementação de `rodar_experimentos.py` (geração dos 4 casos de borda, validação estrutural de BMP 24 bits e WAV PCM, verificação SHA-256, checagem $\hat{H} \le L < \hat{H} + 1$, decomposição de perdas em dois níveis $8/\hat{H} \to 8/L \to \text{taxa observada}$, comparação BMP vs. PNG e geração automática de `relatorio/resultados_auto.tex`).

### Fase 4 — Relatório, Capa, Sumário e Empacotamento
- Criação de `relatorio/relatorio.tex` com capa institucional (logo da UnB), sumário dedicado separando seções regulares e apêndice, análises detalhadas e Apêndice A dividido em 6 subseções (`A.1` a `A.6`).
- Criação de `README.md`, `anexo_ia.md` e `empacotar_entrega.py`.

### Fase 5 — Integração do Corpus Real, GitHub e Revisão Multiagente
- Conversão da foto JPEG adicionada em `corpus/real/` para `corpus/real/foto.bmp` (24 bits RGB, 972 × 1296, 3.779.190 bytes) e validação de `My recording 1.wav`, `biblia-em-txt.txt` e `Rationality - From AI to Zombies.zip`.
- Registro das matrículas (`211027302` e `211038502`, $m = 4$) e dos nomes (`Nathan Kaufmann Fonseca` e `Taariq De Jesus Padilha`).
- Criação e sincronização do repositório público `https://github.com/Nathankfonseca/ene0211-huffman`.
- Execução da revisão crítica em 3 turnos com os subagentes `professor_avaliador` e `aluno_defensor` e aplicação de todas as correções `P1`–`P13`.

---

## 3. Funcionamento do Prompt Padrão Utilizado ("The Dry-Run Interview")

Em todas as conversas, o ambiente aplica uma regra global do usuário chamada **"The Dry-Run Interview — Ten Tracks, Zero Inventions"**, que estrutura como o assistente planeja antes de executar:

- **Objetivo central (restrição do executor estranho):** transformar o pedido inicial em um plano completo, autossuficiente e executável por alguém sem memória da conversa, fazendo o menor número possível de perguntas antes de agir.
- **Disciplina de evidências ("Zero Invenções"):** toda afirmação factual deve ser classificada em um de três status — `(user)` (dito pelo usuário), `(verified: <fonte>)` (observado em arquivo, ferramenta ou comando na própria sessão) ou `[assumed: padrão — se errado: impacto]` (suposição explícita e assumida com risco declarado).
- **Consultar antes de perguntar:** fatos verificáveis por leitura de arquivos, busca ou execução de comandos são checados diretamente pelo agente; perguntas são reservadas apenas para decisões de escopo, preferências ou restrições externas que mudam o plano de forma relevante.
- **Formato rígido das perguntas:** no máximo uma pergunta por turno (sempre ao final), com contador de orçamento (`Q<k>/14`), resumo do que já está travado (`Locked`) e uma opção `Recommended:` com justificativa direta para permitir aprovação rápida.
- **Sequência de planejamento em 5 etapas:**
  1. *Inventário e reconhecimento* silencioso das ferramentas e arquivos disponíveis.
  2. *Ensaio de construção e escolha da trilha* (dentre 10 tipos, como *From scratch*, *Feature*, *Bug fix*, *Refactor*, etc.) junto com identificação de riscos (*landmines*).
  3. *Entrevista* focada primeiro nas decisões de maior impacto, incluindo um *checkpoint* intermediário para validar a premissa mais arriscada.
  4. *Varredura de cobertura e aprovação* do plano completo com a lista explícita de suposições padrão (*Assumptions Ledger*).
  5. *Validação de completude e entrega* do plano final antes de iniciar a implementação.
