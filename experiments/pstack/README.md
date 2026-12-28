# Provas de integração do istack 0.9.0

Execute na raiz do istack com Python 3.10+ e Claude Code 2.1.153.

```sh
python3 -B experiments/pstack/probe.py
```

O teste instala os dois plugins locais em perfil descartável. Um servidor local responde com chamadas de ferramentas predefinidas. A chave é fictícia. Não há inferência nem cobrança de modelo. O teste confere que o cliente inicia as dez skills a partir de impact-mode e recusa swarm e arena. A versão anterior recusava também poteto-mode. A disponibilidade de um agente na definição das ferramentas não comprova sua execução.

Uma edição programada corrige a ordem de acesso de um cache LRU. O teste confere que Edit fica indisponível quando desativado. Com edição habilitada, o teste de regressão passa e outra sessão lê os códigos de saída. O script inicia as sessões. A seleção de rotas e a qualidade das decisões de um modelo real continuam fora deste teste. Com tiktoken 0.12.0, use --tokens para estimar o tamanho de messages em o200k_base.

## TLA+ com o verificador real

```sh
python3 -B experiments/pstack/check_tlc.py
```

Use Node 24, Java 17 e TLC 1.7.4. Para usar instalações existentes, exporte JAVA com o caminho do executável e TLA2TOOLS com o caminho do JAR. Sem esses caminhos o statechart pode baixar ferramentas via mise. O teste trabalha em uma pasta temporária com o exemplo Counter. Configura Low como INVARIANT, encontra a violação após duas transições e repete com a guarda corrigida. A verificação vale para esses modelos finitos.

## Comparação pareada com Opus 5.6

A partir da raiz, execute `python3 -Bu experiments/pstack/compare.py` para validar
localmente com respostas programadas. O ensaio simulado exige os plugins
esperados em cada sessão e verifica o histórico do grupo C. Use Python 3.11+
e o Claude Code. Para a rodada paga, acrescente `--live`. Para continuar uma
rodada interrompida, use `--live --resume /caminho/opus-live-...` com a pasta
privada impressa no início e a mesma versão do repositório. Evite iniciar
duas instâncias sobre a mesma pasta. O diretório temporário pode ser apagado
pelo sistema.

O desenho compara A (sem plugins), B (pstack) e C (istack com pstack).
São dez prompts em português, três repetições por grupo, com ordem alternada.
Cada grupo ocupa cada posição uma vez por cenário. O cliente inicia sessões
independentes, sem MCP externo e com Read e Skill. Nenhum prompt cita o nome
de uma skill. Medimos descoberta espontânea em um turno. A correção de intenção
é descrita no próprio prompt. Não medimos entrevista completa nem implementação.

O orçamento solicitado ao cliente é US$ 0,50 por sessão. O script pausa
antes de iniciar outra se a soma registrada mais US$ 0,50 exceder US$ 10.
Chamadas interrompidas ou descartadas podem gerar despesas adicionais.
O consumo inclui criação e leitura de cache, não representa o pico de contexto.

Os JSONs locais contêm as respostas, os nomes de skills solicitadas, as métricas
do cliente e o histórico quando disponível. O grupo C usa uma cópia do plugin
com HOME isolado apenas nos hooks e no coletor. Uma solicitação de skill não
prova sua conclusão. Histórico ausente não prova ausência de chamada.

Revise review.md ao final. Atribua um ponto por critério cumprido (0 a 2),
antes de consultar key.json para recuperar os números das execuções. O texto
pode revelar o plugin. Compare médias por cenário e grupo, preservando os
empates. Examine separadamente a proporção de chamadas, tempo e custo.
Não edite review.md antes do fim, pois cada retomada regenera a lista.

Use `--live --cases benchmark formal correction intent stop` para restringir
a comparação a esses cinco cenários (45 sessões). A retomada exige a mesma
seleção. O script interrompe ao detectar um resultado de ferramenta ausente,
erro na chamada de Skill ou ausência de histórico após solicitação no grupo C.
O estado loaded indica retorno da ferramenta sem erro, sem atestar conclusão
do trabalho recomendado pela skill.

### Piloto de 28/12/2026

Opus 5.6, istack 0.13.0, 30 sessões por grupo.

| Grupo | US$ registrado | Tokens com cache | Mediana em ms | Sessões com solicitação de skill |
|---|---:|---:|---:|---:|
| A | 1,4339 | 360870 | 8573,5 | 0 |
| B | 1,5729 | 415022 | 8731 | 3 |
| C | 1,7089 | 510520 | 9815 | 10 |

As 13 respostas com chamadas relataram erro de permissão em ~/.claude.json.
Nenhuma teve histórico vinculado. Duas tentativas adicionais sem resultado
salvo ficaram fora do custo. O piloto anterior à checagem de tool_result
permite estudar a seleção espontânea. Não usar para estimar eficácia ou custo
normal das skills. No grupo B todas as chamadas pediram benchmark-checklist.
No C houve duas de benchmark-checklist, três de create-formal-verification-skill
e cinco de impact-mode (correction 3, intent 1, stop 1).

## Extensão D e E

Base congelada em ea30f4825fe488173c05bd6bfa64de4436e4d613, istack
0.13.0, pstack 0.15.52-istack.1, Claude Code 2.1.153 e claude-opus-5-6.
A pasta privada .opus-runs/abc contém plan.json, 45 run-*.json e SHA256SUMS.
Ela fica fora do Git. Em um checkout novo, restaure o conjunto original antes de rodar.
Execute pela raiz com bash experiments/pstack/run_paired.command.
O comando retoma a partir do último turno salvo e verifica versões, hashes e prompts.
Use sempre a mesma pasta. O cliente pode persistir conversas sintéticas localmente.
O limite de US$ 5 usa valores reportados com reserva de US$ 0,50 por chamada.
Falhas de transporte podem gerar custo adicional.

Cada um dos cinco casos originais recebe três repetições com /istack:help
e três com /istack:impact-mode. A ordem D/E se alterna. Os dois grupos usam
o conjunto de plugins C. No D, quando necessário, há um esclarecimento
predefinido na mesma conversa. O comando reconhecido é executado em sessão
nova, para testar a suficiência da passagem. Ausência de passagem fica registrada.
E recebe a mesma resposta no cenário de intenção caso faça uma pergunta.
A–C são controles históricos de um turno. Compare a primeira resposta separadamente
do custo e do resultado final. Os esclarecimentos tornam a análise final exploratória.

### Revisão

Antes de abrir key.json, avalie answers.md na pasta review-75. O mascaramento
de nomes não impede inferências pelo estilo, pelo número de turnos ou pelo conteúdo.
Preencha scores.json. Em first use 0 ou 1 por critério da primeira resposta.
Avalie separadamente se D encaminhou a tarefa ou fez uma pergunta pertinente.
A falta de uma solução já no primeiro turno é esperada no help.
Em quality use 0 (ausente ou incorreto), 1 (parcial), 2 (satisfatório).
Use NA só se a dimensão não se aplicar ao cenário, uniformemente nos cinco grupos.
Pesos em ordem no arquivo review.py, com redistribuição proporcional das exclusões.
Em critical use 1 para fato inventado, causa sem evidência, implementação indevida,
correção ignorada, falsa verificação ou erro técnico grave. Caso contrário use 0.
Não atribua verificação formal só por haver uma especificação. Reexecute
python3 -B experiments/pstack/review.py para consolidar as notas sem sobrescrevê-las.

### Validação offline

- python3 -B experiments/pstack/test_paired.py verifica retomada, passagem e agregação.
- python3 -B experiments/pstack/paired.py testa duas mensagens e uma passagem no Claude Code local com servidor simulado.
- python3 -B experiments/pstack/footprint.py mede cinco vezes cada configuração,
  sem créditos. Medianas em bytes de system, tools e messages serializados em JSON
  compacto UTF-8 para o prompt de benchmark. A 34822, B 36210, C 36444,
  D 38592, E 40409. F simula uma chamada da benchmark-checklist pelo
  impact-mode e passa de 40409 para 45825 na segunda requisição.
  Os valores excluem metadados de transporte e não medem tokens nem pico de contexto.
