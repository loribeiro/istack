# Histórico de mudanças

## 0.14.0 · 28 de dezembro de 2026

- O `help` encerra pedidos que consegue resolver e distingue sugestões opcionais de passagens necessárias. A entrevista prioriza perguntas que podem mudar a próxima ação.
- O `impact-mode` separa profundidade, capacidade e ação. A análise completa e os guias especializados são carregados sob demanda.
- A observabilidade local identifica turnos, registra a rota declarada e contabiliza o consumo em retomadas explícitas.
- O benchmark compara cinco grupos em 75 sessões e testa a escolha da rota em mais 20 casos. O pstack permanece na versão 0.15.52-istack.1.

### Validação e limites

O help escolheu a rota esperada nos 20 casos de calibração, com uma execução por caso. A calibração avaliou a escolha da rota sem executar os comandos sugeridos. Frente à amostra da 0.13.0, o consumo agregado caiu 67,3% no help e 4,5% no impact-mode. Os protocolos diferem. A meta de 20% no impact-mode não foi atingida. A avaliação independente de qualidade e a execução com TLC dos modelos gerados continuam pendentes.

Veja o [relatório da rodada](evals/opus-014-rc2.md) e o [guia de execução adaptativa](docs/adaptive-execution.md).
