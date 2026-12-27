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
