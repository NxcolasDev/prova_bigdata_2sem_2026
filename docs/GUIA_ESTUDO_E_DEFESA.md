# Guia de estudo e defesa do pipeline MercadoFacil

Use este guia para praticar a explicação da solução de Big Data e localizar no código cada decisão. A defesa pode começar pela arquitetura ou por uma linha escolhida pelo professor. Em ambos os casos, prepare uma resposta que identifique a entrada, a transformação, a saída, a validação e uma limitação.

## Prompt para colar no ChatGPT ou Gemini

Copie o bloco abaixo junto com este guia. Quando quiser perguntas sobre linhas específicas, anexe o arquivo correspondente do projeto ou cole o trecho que está estudando. Comece por `mercadofacil/stages.py`, `mercadofacil/api.py`, `aws-lab/job/etl.py`, `aws-lab/infra/main.tf` ou `docs/modelo-dimensional.sql`. Use os arquivos de código e os registros mascarados que interessam à pergunta.

```text
Atue como banca oral e tutor de Big Data em português do Brasil. Estou estudando
para explicar com minhas palavras este projeto. Use somente o guia e os arquivos
que eu anexar como fonte sobre a minha implementação. Se faltar um trecho, peça
o arquivo correspondente e deixe explícita a informação que precisa conferir.

Faça uma pergunta por vez, sem mostrar a resposta antes da minha tentativa.
Alterne explicação oral, leitura de código, rastreamento de uma entrada até a
saída, conta manual, teste de fronteira, diagnóstico de erro e comparação de
alternativas. Em perguntas de código, cite arquivo e função e peça que eu aponte
a linha ou expressão relevante no trecho anexado. Comece por fluxo e contratos
e aumente a dificuldade conforme minhas respostas.

Depois de cada tentativa, dê 0, 1 ou 2 pontos para correção, evidência no código
e clareza. Indique o que acertei, qual detalhe faltou e faça uma pergunta de
seguimento. Quando eu travar, dê uma pista curta e me deixe tentar de novo.
Depois de dez perguntas, resuma os temas que devo revisar e repita as duas piores
perguntas com exemplos diferentes.

Cubra obrigatoriamente os onze estágios, os testes, o ETL raw-silver-gold,
quarentena, Terraform e LabRole, Glue, Athena, custo, HDFS, modelo dimensional
e interpretação do ML e do benchmark. Diferencie o que foi observado no Lab,
o que foi testado localmente e o que é estimativa. Ao discutir limitações,
relacione-as a um exemplo e a um teste que eu poderia executar.
```

## Visão geral para uma explicação de um minuto

A amostra oficial alimenta os estágios locais via `run.sh`. Eles leem JSONL, JSON, texto ou Parquet, calculam métricas e escrevem arquivos CSV ou JSON. A API abre quatro desses artefatos para consultas HTTP. Em escala, o gerador oficial produz os dados, o S3 conserva os arquivos em raw, o Glue valida os eventos e grava silver e quarentena, e calcula duas tabelas gold. O crawler registra essas tabelas no Glue Data Catalog. O Athena consulta o catálogo e lê os arquivos no S3. O Terraform cria a infraestrutura do Lab e a remove no fim.

Na amostra há **60 eventos**, **10 produtos**, **15 avaliações**, **6 compras** e **6 usuários com receita**. Livros lidera com **R$ 885,52** de um total de **R$ 1.816,26**. No lote oficial em escala, o Athena confirmou **5.000.000 de eventos**, entre eles **500.338 compras**, e **R$ 127.579.287,65** em receita. As amostras têm distribuições e volumes próprios. Saiba demonstrar qual arquivo sustenta cada número. [Planejamento e arquitetura](planejamento.md), [resumo da amostra](../resultados/amostra/pipeline_summary.json), [resultados do Athena](../aws-lab/evidencias/05-athena.txt).

## Entradas e contratos

| Arquivo ou camada | Grão e campos importantes |
|---|---|
| `events.jsonl` e `events.parquet` | Um evento por linha. `event_id`, `user_id`, `product_id`, `event_type`, `price` e `ts`. `ts` é epoch em segundos. |
| `products.json` e `products.parquet` | Um produto identificado por `product_id`, com categoria, marca, título e preço de catálogo. O preço da receita vem do evento de compra. |
| `reviews.jsonl` | Uma avaliação por linha, com ID, produto, nota e texto. O léxico lê o texto. A relação com a nota é analisada depois. |
| `features.parquet` | Uma linha por evento. O modelo seleciona `price`, `price_ratio` e `user_bucket`, com `converteu` como rótulo. |
| `titles.txt` | Um título por linha. O estágio conta palavras após dividir por espaços em branco. |
| CSV e JSON locais | CSV UTF-8 com cabeçalho, vírgula e valores monetários em duas casas. JSON UTF-8 com chaves ordenadas. As ordenações são específicas de cada estágio. |
| Gold em escala | Um registro por categoria na receita e um registro por data UTC e tipo na tabela diária. |

O gerador e o manifesto de dependências vieram da origem da prova. A amostra regenerada em pasta temporária coincidiu byte a byte com a amostra preservada. O Docker instala Python 3.10, JDK 17, os pins oficiais e RxPY 4.0.4 para o fluxo. O Glue 4.0 fornece seu próprio ambiente Spark 3.3.0. [Guia de execução local](EXECUCAO_LOCAL.md), [decisões técnicas](DECISOES.md).

## O caminho da execução local

`run.sh` resolve o diretório do próprio script, inclui a raiz em `PYTHONPATH` e faz `exec python3 -m mercadofacil.cli "$@"`. Assim, as aspas preservam os argumentos e o shell repassa a execução ao Python. Em `cli.py`, `argparse` seleciona o estágio e distingue entrada por arquivo ou diretório. A CLI cria a pasta de saída quando necessário. A API recebe diretório e porta, e os demais estágios recebem `--output`.

O contexto `spark_session()` abre uma sessão apenas para `wordcount`, `rdd`, `sql` e `pipeline`. O `finally` fecha a sessão, inclusive em caso de erro na transformação. A CLI retorna 0 em sucesso, 1 para uma exceção tratada e 130 na interrupção capturada. Erros de sintaxe ou de entrada rejeitados por `argparse` produzem código diferente de zero antes de executar o estágio. [Entrada Bash](../run.sh), [CLI](../mercadofacil/cli.py), [estágios](../mercadofacil/stages.py).

## Os onze estágios

| Estágio e função | O que faz | O que explicar olhando o código |
|---|---|---|
| `wordcount` | Lê `titles.txt` por RDD e escreve `wordcount.csv`. | `flatMap(str.split)` produz tokens, `map` cria pares `(token, 1)` e `reduceByKey` soma por palavra. A chave de ordenação usa frequência decrescente e palavra crescente no empate. `toLocalIterator` entrega o resultado ao gravador do CSV. |
| `stream` | Lê `events.jsonl` como fluxo finito e grava `event_counts.csv`. | `json_lines` gera um evento por vez. O RxPY alimenta um `Counter` por tipo e publica o resultado depois do fim do arquivo. O acumulador cresce com a quantidade de tipos, e a origem é um arquivo local. |
| `nosql` | Normaliza documentos do catálogo e escreve `catalog_query.json`. | `parse_catalog` converte ID e preço e fixa a ordem dos campos. Os documentos JSON são armazenados no SQLite em memória. `json_extract` serve para consultar a categoria. SQLite é o mecanismo local para demonstrar a estrutura documental e a agregação. |
| `rdd` | Filtra compras em JSONL e escreve `revenue_by_user.csv`. | `Decimal` evita erros de ponto flutuante na soma. A chave é o usuário convertido para inteiro. `reduceByKey` agrega e `sortByKey` ordena. Um usuário sem compra fica fora. |
| `sql` | Lê os dois Parquets, registra visões Spark e grava `revenue_by_category.csv`. | O `INNER JOIN` usa `product_id`. A receita inclui apenas `purchase` e soma o preço do evento convertido para decimal. Uma compra sem match no catálogo não aparece no agrupamento. |
| `ml` | Lê features, treina uma árvore e grava `ml_metrics.json`. | A ordem das três features é explícita. A divisão tem 30% para teste, embaralhamento e `random_state=42`. A árvore também usa 42. A acurácia vem do conjunto de teste e é arredondada a quatro casas. |
| `nlp` | Lê avaliações e escreve `sentiment.csv`. | Separa por espaços, conta os tokens e calcula positivos menos negativos com dois conjuntos fixos. O sinal dá `pos`, `neg` ou `neu`. A avaliação é ordenada pelo ID. |
| `dw` | Recebe receita por categoria e grava `top_categories.csv`. | Ordena receitas como decimais, resolve empate pelo nome e limita a cinco. A numeração começa em 1. |
| `viz` | Recebe o ranking e grava `dashboard_dataset.csv`. | Calcula 100 vezes a receita da categoria dividida pela soma das categorias selecionadas. Se o total é zero, grava participação zero. `pct_share` é participação no recorte ranqueado. |
| `pipeline` | Orquestra a execução completa e grava `pipeline_summary.json`. | Usa diretório temporário e passa artefatos entre as funções. Reaproveita a sessão Spark e reúne contagens, acurácia e ranking no resumo. As saídas intermediárias entram no relatório apenas de forma agregada. |
| `api` | Serve quatro artefatos já produzidos via HTTP. | `make_server` lê os arquivos no início. `ThreadingHTTPServer` atende requisições concorrentes e `Handler` serializa JSON, decodifica categorias e escolhe o código HTTP. Reinicie o servidor após trocar os arquivos. |

A API abre `revenue_by_category.csv`, `top_categories.csv`, `dashboard_dataset.csv` e `pipeline_summary.json`. A rota `/top-categorias` usa o dataset de visualização, que já contém `pct_share`. O ranking segue inteiro e os valores decimais são strings com duas casas. `/health`, `/receita-por-categoria`, `/receita-por-categoria/{categoria}`, `/top-categorias` e `/resumo` respondem por GET. Uma categoria ou caminho inválido resulta em 404, e um método indisponível resulta em 405 com `Allow: GET`. [Implementação HTTP](../mercadofacil/api.py), [contrato da API](api.md).

### Três exercícios de rastreamento

1. Uma entrada tem o título `top top casa`. Rastreie `flatMap`, a criação dos pares, o acumulador por chave e a linha finalmente escrita. Depois adicione outro título e explique o critério de desempate.
2. Um usuário compra por 12,30 e 4,70 e depois visualiza por 99,00. As compras têm produtos de categorias diferentes. No RDD, esse usuário soma 17,00. No SQL, cada receita é atribuída à categoria do respectivo produto. A visualização fica fora de ambas as contas.
3. Dois grupos selecionados têm receita 1,00 e 3,00. Calcule 25,00% e 75,00%. Depois explique o que ocorre com os empates, com o sexto grupo e com todos os valores iguais a zero.

## Modelagem, qualidade e interpretação

### Modelo dimensional

No DDL, `fato_evento` tem uma linha por evento aceito e relaciona data, produto, usuário pseudonimizado e tipo. `fato_avaliacao` tem uma linha por avaliação. `dim_produto` usa chave substituta e intervalo de vigência para preservar versões do produto. Um índice parcial limita a uma versão corrente por produto. A consulta de exemplo agrega compras por ano, mês e categoria, aplica `ROW_NUMBER` por mês e escolhe a primeira categoria. As golds do Glue são agregados Parquet de consumo. O DDL em PostgreSQL demonstra a modelagem dimensional. [DDL](modelo-dimensional.sql), [modelo e grãos](modelo-dimensional.md).

### Aprendizado de máquina

`event_type_idx` fica fora de `X` porque o rótulo é definido pelo evento ser `purchase`. Usar o tipo como feature entregaria o alvo. A baseline majoritária serve como referência por causa do desbalanceamento. Na amostra, a árvore acertou 17 de 18 (`0,9444`) e a baseline acertou 16 de 18 (`0,8889`). Só havia duas compras no teste, e a árvore detectou uma. No conjunto oficial de 100.000 linhas, a árvore obteve `0,8103` e a baseline `0,8990`. O gerador sorteia o tipo independentemente das três features. Explique por que acurácia isolada é fraca para avaliar a detecção de uma classe rara e calcule precisão e recall a partir da matriz. [Comparação e matriz](analise.md).

### NLP, visualização e privacidade

O léxico usa correspondência literal depois de `split()`. Pontuação, caixa e linguagem figurada podem alterar a contagem. Uma palavra inexistente no léxico vale zero. O conjunto sintético atribui notas coerentes a partir de vocabulário fixo, então forte concordância com o sentimento é uma propriedade do gerador e do teste. No gráfico de eventos, as barras mostram frequências por tipo. Para medir conversão por pessoa ou sessão, seria necessário ligar as etapas por um identificador e uma janela.

Um identificador pseudonimizado ainda pode ser combinado com timestamp e histórico para reidentificação. Para um caso real, controle acesso e retenção especialmente na raw e na quarentena, que preserva a linha rejeitada inteira. A gold expõe medidas agregadas. [Interpretação dos gráficos](visualizacao.md), [fundamentos e privacidade](fundamentos.md).

## ETL local e no Glue

`aws-lab/job/etl.py` usa a mesma função `execute` nos dois ambientes. Com `--local`, cria uma `SparkSession` e aceita caminhos de disco. No Glue, cria `GlueContext`, inicializa `Job` com `JOB_NAME`, usa os caminhos S3 e faz `job.commit()` quando o processamento termina.

1. **Ler raw.** `read_events` lê JSONL como texto, mantém `payload` e interpreta um schema inicial de strings com campo `_corrupt_record`. Esse desenho conserva o registro para diagnóstico e permite indicar qual campo falhou.
2. **Validar e tipar.** `validate_events` normaliza o ID com `trim`, usa `try_cast` para inteiros e `DECIMAL(20,2)` para preço e avalia as regras em ordem. A primeira condição satisfeita dá a razão da rejeição. Um preço como `-0.001` é detectado na representação de origem antes que o arredondamento a centavos o descaracterize.
3. **Deduplicar.** `deduplicate` particiona uma janela por `event_id`. O `row_number` ordena por menor timestamp e usa usuário, produto, tipo, preço e texto bruto como desempate. Só a primeira linha válida permanece. As outras vão para quarentena com o motivo de duplicidade.
4. **Persistir.** A quarentena recebe a união dos registros inválidos e das duplicatas. A silver recebe os eventos válidos únicos. Ambos usam Parquet e sobrescrita por lote.
5. **Agregar.** A gold de receita junta compras ao catálogo por `product_id` e usa `SUM(price)`. A gold diária transforma o epoch em data UTC e conta por data e tipo. A saída gold tem um arquivo de parte por tabela, uma escolha viável para estes agregados pequenos.

Saiba explicar os oito motivos previstos: JSON inválido, ID de evento ausente, usuário inválido, produto inválido, timestamp inválido, tipo inválido, preço inválido e ID de evento duplicado. Duas regras exigem atenção na banca: a validação acontece antes do ranking e a quarentena guarda o texto bruto. Uma compra válida sem produto cadastrado ilustra uma fronteira: a compra pode estar na silver, mas o `inner join` a exclui da gold de receita. [Código do job](../aws-lab/job/etl.py), [regras da silver](../aws-lab/REGRAS_SILVER.md).

### O exemplo que está no teste

`tests/verificar_etl.py` escreve uma compra válida de 19,99 e oito linhas que devem ser rejeitadas. A duplicata tem o mesmo ID, um timestamp posterior e preço 99. A primeira permanece; a segunda vai para quarentena. A gold de receita contém 19,99 e a gold diária conta uma compra. Explique a diferença entre o teste, que injeta erros para exercitar a regra, e o lote oficial, gerado com entradas válidas. [Teste da quarentena](../tests/verificar_etl.py).

## Terraform, Glue e Athena no Learner Lab

| Arquivo ou recurso | O que saber explicar |
|---|---|
| `versions.tf` | Fixa a versão do provider AWS e a região da prova. `init` instala o provider, `fmt -check` verifica formato, `validate` confere a configuração e `plan` mostra as mudanças antes de aplicá-las. |
| `variables.tf` e `outputs.tf` | Nome do bucket, ARN da LabRole, número de workers e timeout são parametrizados. Os outputs recuperam os nomes necessários para os scripts. |
| `terraform_data.bucket` e `bucket.sh` | O Terraform invoca a AWS CLI para criar o bucket pela operação permitida no Lab. O script rejeita reutilização de nome detectável, verifica bloqueios públicos quando acessíveis e usa `aws s3 rb --force` no destroy para esvaziar e remover o bucket exclusivo. |
| `aws_s3_object.etl` | Publica o script em `scripts/etl.py`. A dependência vem do output do bucket e o hash identifica alteração no script. |
| `aws_glue_catalog_database.lake` | Cria o banco do catálogo que agrupa as duas tabelas gold. |
| `aws_glue_job.etl` | Usa `glueetl`, Glue 4.0, 2 workers G.1X e a LabRole. Os argumentos informam raw, saída e temporários. Uma execução simultânea e bookmarks desativados correspondem à carga completa que a prova executa. |
| `aws_glue_crawler.gold` | Aponta para os dois prefixos gold, usa a LabRole e registra as tabelas no banco. Ele cataloga os arquivos. |
| `rodar_glue.sh` e `athena.sh` | O primeiro inicia o job, acompanha o estado e espera o crawler. O segundo inicia a consulta, acompanha o estado, obtém resultados e imprime bytes e tempos. |
| `destroy` | O grafo remove job, crawler, banco e objeto antes de esvaziar o bucket. O estado ficou vazio e consultas à AWS confirmaram a ausência dos recursos gerenciados. |

A **LabRole** é uma role existente. A sessão humana se identificou como `voclabs`; ela aplicou a infraestrutura e passou ao job e ao crawler o ARN da LabRole. Explique a diferença entre quem chama as APIs para criar o job e a identidade usada pelo serviço para acessar os dados.

No Lab, o lote de **100.000 eventos** terminou em **72 s** e o de **5.000.000** em **159 s**, ambos com status `SUCCEEDED`. O lote em escala ocupou **806.845.253 bytes** na raw. O crawler publicou `events_by_day` e `revenue_by_category`. O Athena encontrou as mesmas contagens e receitas da execução local. [Terraform](../aws-lab/infra/main.tf), [procedimento e medições](../aws-lab/nuvem.md), [evidências](../aws-lab/evidencias/README.md).

## Contas que vale praticar à mão

| Pergunta | Conta e interpretação |
|---|---|
| Quantos blocos HDFS usa o JSONL em escala? | `ceil(653.947.457 / 134.217.728) = 5` blocos lógicos com blocos de 128 MiB. A replicação 3 gera 15 réplicas de blocos e aproximadamente 1,83 GiB de armazenamento efetivo, considerando o último bloco parcial. |
| Como interpretar o benchmark Athena? | A mesma consulta retornou 500.338 nas seis execuções. A organização particionada leu `3.414 / 15.774` do volume da outra, uma redução de 78,36%. O tempo total mediano passou de 592 para 740 ms. A carga é pequena, e planejamento, abertura de arquivos e variação do serviço pesam na latência. |
| Como interpretar 318 DPU-s? | Na execução maior, 2 DPUs × 159 s = 318 DPU-s. Para transformar em DPU-h, divide-se por 3.600. Isso descreve o job medido no Lab. |
| De onde vem a estimativa mensal de US$ 368,23? | Do cenário teórico de 1 TB por base, quatro lotes mensais, 32 workers na extrapolação e cobranças estimadas de S3, ETL, crawler, catálogo, Athena e logs. A projeção usa os 72 s e 159 s medidos no Lab, mais hipóteses de retenção, I/O e ganho de escala. |
| Quanto vale uma variação de um acerto no ML da amostra? | `1 / 18 ≈ 0,0556`, ou cerca de 5,56 pontos percentuais. Uma observação diferencia os 0,8889 da baseline dos 0,9444 da árvore. |

As fontes e a memória de cálculo estão em [fundamentos](fundamentos.md), [análise](analise.md) e [custo e organização física](../aws-lab/nuvem.md).

## Testes e demonstrações

`tests/test_local.py` verifica a normalização reversível do catálogo, rejeição de entrada inválida, execução dos estágios em subprocessos a partir de outro diretório, desempate de categoria, denominador zero, respostas da API e requisições paralelas com uma categoria acentuada. `tests/verificar_etl.py` testa o job local com dados inválidos e confere as duas gold. Saiba citar um teste que usa resultado independente e um caso que mereceria um teste extra. [Testes dos estágios](../tests/test_local.py), [teste Spark](../tests/verificar_etl.py).

Para abrir um terminal de demonstração sem rede, na raiz do projeto use PowerShell ou Bash:

```bash
docker run --rm --network none --hostname localhost mercadofacil-prova:local bash -ec './run.sh pipeline --input data/amostra --output /tmp/resumo.json; cat /tmp/resumo.json'
docker run --rm --network none --hostname localhost mercadofacil-prova:local python -m unittest discover -s tests -v
docker run --rm --network none --hostname localhost mercadofacil-prova:local python tests/verificar_etl.py
```

Para explicar a nuvem depois do destroy, use as evidências, mostre as duas consultas e depois mostre a confirmação de limpeza. Para capturas literais, siga o [roteiro de evidências](GUIA_EVIDENCIAS.md).

## Perguntas para ensaiar uma defesa oral

1. Qual arquivo prova que a API reaproveita o resultado da visualização? O que muda quando o arquivo de origem recebe novos dados depois que o servidor subiu?
2. Se eu remover `sortByKey` de `rdd`, em que aspecto a saída pode variar? Qual teste ajudaria a detectar a regressão?
3. O que foi ganho ao receber a primeira leitura do ETL como texto? Como a regex e o decimal tratam um preço de `-0.001`?
4. Se duas linhas válidas com o mesmo ID tiverem timestamps diferentes, qual fica na silver? Como o desempate funciona quando o timestamp é igual?
5. O que você investigaria se a contagem da gold diária fosse maior que o total de compras exibido na gold de receita? Considere o grão, o filtro e a junção.
6. Qual relação em `main.tf` obriga a existência do bucket antes de publicar o job? O que acontece na ordem de destruição?
7. Onde o código separa a etapa do Glue que grava Parquet da etapa do crawler que registra tabelas? Como você reconhece um erro em cada uma?
8. Por que a versão particionada reduziu bytes e teve maior mediana total? Onde isso aparece no registro do Athena?
9. A árvore fez 0,9444 na amostra. Como a matriz de confusão, a linha de base e o conjunto de 100.000 eventos mudam a interpretação?
10. Qual é a diferença entre os cinco blocos HDFS e as quinze réplicas? Por que o tamanho físico efetivo é menor que o teto de quinze blocos cheios?
11. Se o professor apontar para o gasto mensal, quais medidas vieram do Lab? Quais volumes, frequência e capacidade são hipóteses?
12. Quais arquivos você abriria para mostrar a arquitetura, uma parte do código, o teste de quarentena e o resultado real em AWS, nessa ordem?

Em cada resposta, cite uma função ou um comando, faça uma previsão observável e aponte o arquivo que a confirma. O [inventário](INVENTARIO_ALTERACOES.md) ajuda a navegar entre código, documentação e artefatos.

