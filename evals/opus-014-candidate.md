# Validação local da candidata 0.14.0

Commit dd8815c, Opus 5.6. Foram 75 casos únicos, 90 turnos, 13 chamadas de Skill carregadas sem erro. Custo registrado US$ 4,9409. As cinco condições têm três repetições de cada caso.

| Grupo | Tokens com cache | US$ | Mediana do fluxo |
|---|---:|---:|---:|
| A · puro | 216683 | 0,7650 | 4,38 s |
| B · pstack | 283381 | 0,9005 | 5,68 s |
| C · automático | 362202 | 1,0826 | 8,33 s |
| D · help | 333365 | 1,0298 | 6,85 s |
| E · impact-mode | 357088 | 1,1629 | 9,09 s |

## Parecer

Manter candidata. D economizou 68,2% e passou de 14 para zero passagens. As três respostas formais do help contêm um modelo e se declaram diretas. C carregou a capacidade formal do pstack nas três tentativas. Testar uma passagem obrigatória com uma tarefa que exija execução antes de aprovar o roteamento. O pedido atual restringia a entrega a análise. Nenhuma afirmação de correção formal foi validada com TLC.

E economizou 1,3% frente à meta de 20%. O cenário de intenção consumiu 131150 tokens. Todas as conversas de intenção em D e E terminaram aguardando informação. Medir resolução separadamente da economia. No cenário de revisão de PRs, C, D e E recomendaram monitorar regressões nas três tentativas por grupo.

Seis turnos de continuação em D e E devolveram exatamente o histórico anterior. Cobertura de novos pares de eventos 39/45 (86,7%). O cliente forneceu consumo independente para cada turno. Os rótulos no texto da resposta não substituem eventos persistidos.

A comparação histórica inclui mudanças no executor, na instrumentação e nas regras de passagem. A avaliação qualitativa foi feita com grupos conhecidos. Ainda faltam notas independentes, revisão de falhas críticas e validação após ajustes.
