# Formulação e verificação

## Escolha a menor ferramenta suficiente

| Estrutura | Primeira conta | Limite que precisa ser declarado |
|---|---|---|
| Fluxo contínuo | Compare demanda sustentada com serviço efetivo e examine o pico | Um saldo médio não demonstra um prazo individual |
| Itens indivisíveis | Decisões binárias, precedências e capacidade por período | Arredondar uma solução fracionária pode invalidar o plano |
| Taxa ou frequência positiva | Derive pontos estacionários e examine fronteiras | Só conclua mínimo global com evidência de convexidade ou comparação completa |
| Decisão sequencial | Estado, ações, custo por estágio, transições e horizonte | A ação no instante t usa somente as observações disponíveis até t |
| Incerteza | Compare cenário nominal, casos extremos plausíveis e valor da informação | Quantis individuais não são limites simultâneos |

## Laboratório de encaixe antes de uma reserva

Um executor está livre por H minutos inteiros. Todos os itens estão prontos. Cada um usa a máquina inteira, uma vez, sem preempção ou dependências. Há custo de tempo fixo L para devolver o recurso se o conjunto escolhido não for vazio. A duração máxima de cada item é dᵢ e o valor inteiro vᵢ é aditivo. Os máximos podem ocorrer juntos. A devolução exatamente no limite é permitida.

Escolha xᵢ ∈ {0,1} e y = max xᵢ, com y = 0 para o conjunto vazio. Maximize Σ vᵢxᵢ sujeito a Σ dᵢxᵢ + Ly ≤ H. A restrição é necessária no cenário extremo admitido. É suficiente porque executar os itens em série e limpar termina dentro da janela. Se houver prazos internos, o argumento de suficiência deixa de valer.

```sh
python3 scripts/window.py 9 1 build=5,9 lint=4,7 docs=4,7
python3 scripts/window.py 9 2 build=5,9 lint=4,7 docs=4,7
```

Execute na pasta da skill. Cada item usa a forma nome=duração,valor. A primeira janela comporta oito minutos de trabalho. Escolher build pelo maior valor por minuto rende nove e deixa três minutos que ninguém aproveita. O par lint e docs rende 14 e atinge a fronteira. A limpeza pode durar no máximo um minuto para esse par. Com dois minutos, cabem no máximo sete de trabalho e build vence. A fila estrita que preserva toda a janela tem ganho antecipado zero.

O script retorna apenas os primeiros cinco ótimos, a contagem completa e a folga de cada exemplo. Limite de 18 itens por custo exponencial. Ele aceita valores negativos para permitir recusas. O plano vazio não exige limpeza. Se a limpeza incidir por tarefa, some-a à duração de cada item antes de comparar.

## Quando a incerteza muda a solução

Se a execução de build levar tipicamente três minutos, mas puder levar cinco, a soma dos tempos típicos pode liberar um par proibido. Para uma garantia rígida, use limites simultaneamente válidos ou um mecanismo comprovado de desocupação. Para objetivos probabilísticos, defina o evento de violação, o orçamento aceitável e a dependência entre tarefas. Se as caudas desconhecidas puderem inverter o veredito, relate o que se pode garantir sem elas e proponha medição.

Ao comparar com produção, diferencie créditos no modelo de economia real e confirme que executar trabalho adiantado não aumenta retrabalho ou atrasa uma prioridade posterior.
