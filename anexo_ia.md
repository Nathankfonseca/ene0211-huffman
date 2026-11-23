# Anexo — Documentação do Uso de Ferramentas de IA (Parte IV)

> **Nota de preenchimento obrigatório pela dupla:** este arquivo traz a estrutura exigida pela Parte IV de `projeto final.pdf`. Antes da entrega final, a dupla deve revisar os itens abaixo e preencher especialmente o **Item 3** (erros, imprecisões ou limitações técnicas reais observadas durante a revisão) e o **Item 4** (trechos escritos integralmente pela dupla).

## 1. Ferramentas Utilizadas e Onde Foram Empregadas
- **Assistente de IA utilizado**: Antigravity (Gemini 4).
- **Partes do projeto em que foi utilizado**:
  - Estruturação inicial do código Python (`huffman.py`, `gerador_sintetico.py`, `rodar_experimentos.py`, `empacotar_entrega.py`) e suíte de testes (`tests/test_huffman.py`).
  - Montagem do esqueleto em LaTeX (`relatorio/relatorio.tex`) integrado às métricas geradas automaticamente (`relatorio/resultados_auto.tex`).
  - Redação inicial do `README.md`.

## 2. Prompts Efetivamente Utilizados (Apanhado Representativo)
1. *"Faça o trabalho especificado no arquivo .pdf"* (após leitura de `projeto final.pdf`).
2. Definições de projeto em resposta às perguntas de planejamento:
   - Linguagem escolhida: Python 3.11.
   - Escopo: entrega completa com pipeline parametrizada para regeneração em um comando.
   - Tratamento do caso degenerado de símbolo único repetido $10^6$ vezes: 0 bits de payload com reconstrução pelo cabeçalho ($L = 0$).
3. *"Salve o plano"* e *"Execute o plano em PLAN.md"*.

## 3. Erros, Imprecisões ou Limitações Técnicas Identificados (ITEM DE MAIOR PESO)
> **Preencher pela dupla após revisar o código, os experimentos e o relatório:** documente **pelo menos três** erros, imprecisões ou limitações técnicas encontrados nas saídas da ferramenta, explicando por que estavam errados/limitados e como foram corrigidos.

1. **[Erro / Limitação 1 — A preencher pela dupla]**
   - *O que a IA gerou:* (descrever o trecho ou comportamento)
   - *Por que estava errado/limitado:* (explicar o problema técnico)
   - *Como foi corrigido:* (descrever a correção aplicada)

2. **[Erro / Limitação 2 — A preencher pela dupla]**
   - *O que a IA gerou:*
   - *Por que estava errado/limitado:*
   - *Como foi corrigido:*

3. **[Erro / Limitação 3 — A preencher pela dupla]**
   - *O que a IA gerou:*
   - *Por que estava errado/limitado:*
   - *Como foi corrigido:*

## 4. Trechos Escritos Integralmente pela Dupla
> **Preencher pela dupla:** listar explicitamente as partes do código, da coleta de dados (gravação/fotografia do corpus real) e das análises do relatório que foram produzidas ou reescritas integralmente pelos integrantes.

- Coleta e produção do corpus real exclusivo da dupla (`foto.bmp`, `audio.wav`, seleção de `texto_pt.txt` e do arquivo já comprimido).
- *(Listar funções, seções do relatório ou ajustes manuais feitos pela dupla.)*

