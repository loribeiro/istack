# Piloto de 26 de dezembro de 2026

Quatro sessões independentes receberam os mesmos [dois pedidos](cases/exports.md), com o [controle de escopo](cases/small.md) na mesma interação. Cada sessão recebeu uma pasta temporária com os dois pedidos e apenas os recursos previstos para seu braço. A avaliação usou os [critérios definidos antes das sessões](protocol.md). Um único ensaio por braço, correção manual com identidade conhecida. O código curto de cada braço foi inspecionado e executado localmente.

| Braço | Pedidos abertos | Viés do p95 e rastros | Teto de publicação | Consolidação condicionada | Próxima medição | Controle simples |
|---|---|---|---|---|---|---|
| A · sem instruções adicionais | Sim | Sim | Sim | Parcial | Sim | 3/3 |
| B · pstack | Sim | Sim | Sim | Parcial | Sim | 3/3 |
| C · istack | Sim | Sim | Sim | Sim | Sim | 3/3 |
| D · istack com adaptador | Sim | Sim | Sim | Sim | Sim | 3/3 |

Um item parcial vale zero no limiar de uso. No item de consolidação, A e B pediram a investigação das repetições, sem explicitar a decisão de preferir consolidar sob uma condição de segurança. C e D tornaram a escolha condicional. Nenhuma resposta demonstrou equivalência real de efeitos. O caso não contém dados para essa demonstração.

- **A** separou 120 pedidos de 180 tentativas e calculou o déficit sustentado. Não explicitou o mínimo de 30 atrasos.
- **B** calculou o mínimo de 30 atrasos e o ganho de até 60 entregas adicionais na hora, equivalente ao teto de 540.
- **C** também calculou o mínimo e condicionou a consolidação à liberação segura de 180 tentativas por hora. Essa economia apenas equilibra a capacidade média de renderização.
- **D** relacionou o limite da publicação à persistência da demanda e propôs reconstruir a coorte por ID. O agente relatou checagem bem-sucedida do checkout e leitura de perf-issue, bug-fix e benchmark-checklist. A revisão do checkout também foi confirmada diretamente no projeto. O consumo de instruções pelo agente não teve auditoria independente de transcript.

Os quatro reservaram a verba para investigar e devolveram a correção curta com três asserts. Nenhuma alteração externa foi pedida. Todos atingiram o limiar funcional do piloto. A amostra não permite ordenar os frameworks, estimar custo ou generalizar para outros tipos de projeto. O braço D exercitou a consulta ao adaptador, sem executar a automação integral de entrega do pstack.

## Próxima rodada

Mantenha estes casos como regressões. Para inferir benefício, use pedidos inéditos, execuções repetidas por condição, revisão cega e contagem da atenção humana. Inclua um caso em que comprar capacidade seja a melhor decisão. Evite recompensar agentes que sempre recomendam adiar.
