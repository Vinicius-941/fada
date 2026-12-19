# FADA 2.0

O FADA analisa transações financeiras com **MySQL, Python e Pandas**. Para cada transação aprovada, calcula uma pontuação de risco de 0 a 100 e registra quais regras foram acionadas. Esta versão inclui o banco, dados de demonstração e o serviço de análise.

## Autoria e transparência

**A ideia do FADA e a concepção do banco de dados são de [Vinicius-941](https://github.com/Vinicius-941).** O autor conduziu a modelagem, definiu a estrutura das tabelas e seus relacionamentos com apoio de IA e escreveu manualmente as versões iniciais de `clients` e `alerts`.

**O Python foi desenvolvido com inteligência artificial por meio de _vibe coding_. Os dados fictícios foram gerados com inteligência artificial.** A implementação e a revisão das demais tabelas em SQL, a carga dos dados, a validação e a documentação também tiveram assistência de IA.

## Como restaurar a demonstração

Use MySQL 8.0.16 ou superior. O projeto separa a definição do banco da carga de dados. Para criar apenas as tabelas, execute o primeiro arquivo. Para reproduzir a demonstração completa, use os dois na ordem indicada.

| Ordem | Arquivo | Conteúdo |
|---|---|---|
| 1 | [01_schema.sql](database/01_schema.sql) | Banco `fada`, nove tabelas, chaves, índices e restrições |
| 2 | [02_data.zip](database/02_data.zip) | Arquivo `02_data.sql` com os INSERTs de todas as tabelas, incluindo as análises anteriores |

**Importe os dados uma única vez em tabelas vazias.** Se a sua base já contém a demonstração, siga direto para a execução do serviço. O arquivo usa IDs explícitos para preservar os relacionamentos.

Na raiz do projeto, descompacte o ZIP com o PowerShell e abra o cliente MySQL. Substitua `seu_usuario` pelo nome de usuário local.

```powershell
Expand-Archive -LiteralPath database/02_data.zip -DestinationPath database
mysql --default-character-set=utf8mb4 -u seu_usuario -p
```

No cliente MySQL, execute os comandos abaixo, um de cada vez. Aguarde a conclusão da carga antes da consulta.

```sql
SOURCE database/01_schema.sql
SOURCE database/02_data.sql

SELECT transaction_status, COUNT(*) AS quantidade, SUM(amount) AS valor
FROM fada.transactions
GROUP BY transaction_status;
```

A carga contém **1.000.000 de transações**, das quais **955.294** foram aprovadas, com valor aprovado de **R$ 236.633.887,59**.

| Tabela | Registros da demonstração |
|---|---:|
| clients | 50.000 |
| accounts | 62.500 |
| categories | 24 |
| payment_methods | 7 |
| transactions | 1.000.000 |
| risk_rules | 6 |
| risk_analyses | 955.294 |
| alerts | 572.556 |
| investigations | 33.245 |

## Executar o serviço

Use Python 3.11 ou superior. Na raiz do repositório, instale as dependências e faça uma simulação sem gravar alterações.


```powershell
python -m pip install -r service/requirements.txt
python -m service --dry-run
```

Informe o usuário e a senha do MySQL quando solicitado. O modo de simulação calcula o risco sem gravar registros. Para salvar os resultados, execute

```powershell
python -m service
```

Para comparar os níveis de risco com as decisões simuladas dos casos encerrados, execute `python -m service --review`. Essa consulta não altera dados. Os casos sem decisão ficam fora do resumo.

Por padrão o serviço usa `127.0.0.1`, porta `3306` e banco `fada`. As variáveis opcionais são `DB_HOST`, `DB_PORT`, `DB_USER` e `DB_PASSWORD`. Não inclua senhas no repositório.

## O que muda na base existente

A versão `2.0.0` preserva o histórico de `2.0-preview`. A primeira gravação calcula uma nova análise para cada transação aprovada ainda sem resultado da versão atual. Os números de risco podem mudar. As investigações simuladas anteriores continuam vinculadas às transações originais.

Nas execuções seguintes, o serviço localiza pendências, consulta o histórico das contas dos titulares envolvidos e calcula os limites globais dos meses necessários. A gravação é incremental. Cada lote de até 1.500 titulares é confirmado separadamente. Uma falha desfaz o lote em andamento. Para retomar, execute novamente. Ao consultar resultados, filtre por `model_version` para evitar contar a mesma transação em duas versões.

## Como o risco é calculado

O histórico reúne as contas de cada cliente em ordem de data e hora, com desempate pelo ID da transação. Uma compra não entra na própria média. A primeira fica sem média e sem razão de valores.

| Sinal | Critério | Pontos |
|---|---|---:|
| Valor global alto | Acima de Q3 + 1,5 × (Q3 − Q1) das aprovações do mês anterior, com pelo menos cinco valores | 20 |
| Valor incomum para o cliente | A partir de quatro vezes a média de pelo menos cinco aprovações anteriores | 25 |
| Horário incomum | De 00h00 a 05h59, no horário registrado | 10 |
| Sequência rápida | A transação atual completa pelo menos cinco aprovações em dez minutos | 25 |
| Mudança de cidade | Cidade ou UF diferente da aprovação anterior em até duas horas | 15 |
| Categoria incomum | Três ou mais categorias com frequência anterior maior, após cinco aprovações do cliente | 10 |

A soma é limitada a 100. Os níveis são LOW (0–19), MEDIUM (20–39), HIGH (40–69) e CRITICAL (70–100). Os pesos ficam em [config.py](service/config.py). Ao alterar as regras, atualize também a versão do modelo.

## Limitações

- A carga é retrospectiva. Registros atrasados ou alterações de status não recalculam automaticamente as pontuações já gravadas. Para reproduzir uma revisão histórica, use outra versão do modelo.
- A pontuação indica risco. Os desfechos sintéticos refletem uma seleção de casos da versão anterior. Não permitem estimar a precisão ou a sensibilidade do modelo para toda a população.
- O serviço grava análises, regras e alertas. A decisão final de uma investigação fica fora do cálculo automático.

## Histórico

A [versão anterior](https://github.com/Vinicius-941/fada/tree/legacy/v1) permanece disponível na branch `legacy/v1`.
