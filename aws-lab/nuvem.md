# MercadoFacil no AWS Academy Learner Lab

## Reprodução local

Na raiz, com Docker, execute primeiro a amostra, depois um conjunto sintético menor. Cada execução do ETL lê uma raw e grava silver, quarentena e gold em caminhos separados. A amostra original é somente leitura. Os comandos abaixo usam Bash.

```bash
docker build -t mercadofacil-prova:local .
docker run --rm --network none mercadofacil-prova:local python tests/verificar_etl.py

mkdir -p aws-lab/data
docker run --rm --network none -v "$(pwd)/aws-lab/data:/dados" \
  mercadofacil-prova:local bash -ec '
    python aws-lab/job/etl.py --local --RAW_PATH data/amostra --OUTPUT_PATH /dados/lake-amostra
    python gerar_dados.py --modo escala --volume 100000 --seed 42 --saida /dados/escala-menor
    python aws-lab/job/etl.py --local --RAW_PATH /dados/escala-menor --OUTPUT_PATH /dados/lake-menor
  '
```

Gere o volume completo para subir ao Lab. Reserve espaço para os arquivos em texto e Parquet e os resultados de teste.

```bash
docker run --rm --network none -v "$(pwd)/aws-lab/data:/dados" \
  mercadofacil-prova:local python gerar_dados.py --modo escala \
  --volume 5000000 --seed 42 --saida /dados/escala
```

Para reproduzir o ensaio local do ETL e das avaliações, acrescente `--formatos events.jsonl products.parquet reviews.jsonl` ao comando acima. Essa execução usa os arquivos necessários ao ETL e ao sentimento. O ensaio estatístico de ML usa as features oficiais do lote de 100.000 eventos.

## Reprodução no Learner Lab

1. Inicie o Lab e verifique em AWS Details se S3, Glue e Athena estão disponíveis. Configure as credenciais temporárias da sessão fora do projeto, com a AWS CLI. Use o ARN exato da LabRole existente. A região dos serviços é `us-east-1`. O bucket é exclusivo desta execução e precisa ter nome globalmente único.
2. Na raiz, copie o exemplo de variáveis, preencha o bucket e a LabRole, e valide o plano. O arquivo `terraform.tfvars` e o estado são locais. Use os comandos em uma sessão Bash com AWS CLI v2 e Terraform 1.9 ou compatível.

```bash
export AWS_REGION=us-east-1 AWS_DEFAULT_REGION=us-east-1 AWS_PAGER=""
cp aws-lab/infra/terraform.tfvars.example aws-lab/infra/terraform.tfvars
# Edite aws-lab/infra/terraform.tfvars com o bucket e o ARN da sessão.
set -o pipefail
mask_account() { sed -E 's/[0-9]{12}/XXXXXXXXXXXX/g'; }

date -Iseconds; printf 'Região: %s\n' "$AWS_REGION"
aws sts get-caller-identity | mask_account
terraform -chdir=aws-lab/infra fmt -check
terraform -chdir=aws-lab/infra init
terraform -chdir=aws-lab/infra validate
terraform -chdir=aws-lab/infra plan -out=lab.tfplan
date -Iseconds
terraform -chdir=aws-lab/infra apply -no-color lab.tfplan | mask_account
date -Iseconds
export LAB_BUCKET=$(terraform -chdir=aws-lab/infra output -raw bucket_name)
export LAB_DB=$(terraform -chdir=aws-lab/infra output -raw database_name)
export LAB_JOB=$(terraform -chdir=aws-lab/infra output -raw job_name)
export LAB_CRAWLER=$(terraform -chdir=aws-lab/infra output -raw crawler_name)
```

3. Carregue primeiro o volume menor. Depois de confirmar as duas gold, repita upload, job e crawler com a escala completa. O sync com `--delete` é limitado ao prefixo raw do bucket exclusivo e remove objetos que tenham ficado do ensaio anterior.

```bash
for lote in escala-menor escala; do
  aws s3 sync "aws-lab/data/$lote/" "s3://$LAB_BUCKET/raw/" --delete
  date -Iseconds
  aws s3 ls "s3://$LAB_BUCKET/raw/" --recursive --summarize
  bash aws-lab/scripts/rodar_glue.sh
  bash aws-lab/scripts/athena.sh \
    'SELECT category, revenue FROM revenue_by_category ORDER BY revenue DESC'
  bash aws-lab/scripts/athena.sh \
    'SELECT event_type, SUM(event_count) FROM events_by_day GROUP BY event_type'
done
```

4. Faça a comparação física descrita abaixo e salve as seis capturas no [diretório de evidências](evidencias/README.md). Ao terminar cada sessão, destrua a infraestrutura, mesmo que a simulação em escala tenha falhado. Aguarde job e crawler terminarem antes de destruir.

```bash
date -Iseconds
terraform -chdir=aws-lab/infra destroy -no-color -auto-approve | mask_account
date -Iseconds
```

O bucket usa um `terraform_data` que chama `aws s3api create-bucket`. O S3 aplica quatro bloqueios de acesso público a buckets novos. O script verifica esses bloqueios quando o Lab permite consultar a configuração. A AWS CLI usa a operação direta de criação, pois o enunciado informa que o recurso `aws_s3_bucket` é bloqueado no Lab. O provisioner de destruição roda por último e executa `aws s3 rb --force`, que esvazia e exclui o bucket sem versionamento. Guarde o estado e mantenha o recurso no código até concluir o destroy. Em caso de interrupção entre a criação e a conclusão do provisioner, confira se o bucket exclusivo foi criado antes de repetir a operação. A LabRole é referenciada por ARN, sem provisionamento de IAM. [Padrões de bloqueio público do S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/configuring-block-public-access-bucket.html), [ciclo de vida de provisioners](https://developer.hashicorp.com/terraform/language/provisioners).

## Execução no Learner Lab

Em 07/12/2026, a sessão `voclabs` executou em `us-east-1` usando a LabRole existente. O plano real previu cinco recursos e o apply criou todos. Os sete arquivos originais do lote de 100.000 eventos somaram 19.967.045 bytes no S3. O lote de 5.000.000 de eventos usou `events.jsonl`, `products.parquet` e `reviews.jsonl` gerados com seed 42, com um total de 806.845.253 bytes. Os arquivos subiram para raw sem modificar seu conteúdo.

| Lote | Status do Glue | Tempo informado pelo Glue | Consumo |
|---|---|---:|---:|
| 100.000 eventos | SUCCEEDED | 72 s | 144 DPU-s |
| 5.000.000 eventos | SUCCEEDED | 159 s | 318 DPU-s |

O crawler concluiu nos dois lotes e publicou `events_by_day` e `revenue_by_category`. No lote completo, o Athena confirmou 3.002.011 visualizações, 1.497.651 adições ao carrinho e 500.338 compras. A receita das cinco categorias somou R$ 127.579.287,65, em concordância com o ETL local. O ambiente de execução usou AWS CLI v2 e Terraform 1.9.8 em Linux, com as credenciais temporárias lidas da configuração local. O bucket privado foi provisionado pela CLI sob controle do Terraform e a LabRole foi consultada por nome. [Resultados Athena](evidencias/05-athena.txt).

Ao fim da sessão, o Terraform destruiu os cinco recursos e esvaziou e removeu o bucket. O estado ficou sem recursos. Consultas posteriores confirmaram a ausência do bucket, do job, do crawler e do banco do catálogo. [Registro do destroy](evidencias/06-destroy.txt).

## Custo e dimensionamento

O Terraform usa dois workers G.1X (2 DPUs alocadas) no Lab. Cada worker dispõe de 4 vCPUs, 16 GB de memória e cerca de 44 GB de disco livre. Para o ensaio de 5 milhões de eventos, essa configuração é um ponto inicial para uma dimensão pequena e operações que repartem o trabalho por ID. A janela de deduplicação exige monitorar shuffle e spill, sobretudo quando há chaves muito frequentes. [Tipos de worker Glue](https://docs.aws.amazon.com/glue/latest/dg/worker-types.html).

O orçamento considera 1 TB por base, 4 TB na raw. O job lê eventos e projeta ID e categoria em produtos. A projeção de leitura de produtos foi estimada em 250 GB, totalizando 1.250 GB de entrada por lote. Avaliações e features ocupam raw, com processamento analítico local fora da conta AWS.

Os dois jobs no Lab consumiram 72 s para 0,01299 GB e 159 s para 0,65641 GB. Os volumes correspondem aos arquivos de eventos e produtos usados pelo ETL. O ajuste linear desses dois pontos resulta em cerca de 70,24 s fixos e 135,22 s/GB com 2 DPUs. Para 32 G.1X, projetei ganho efetivo de 10 vezes no trecho variável devido ao custo de shuffle, I/O e coordenação. A conta `(70,24 + 135,22 × 1.250 ÷ 10) ÷ 3.600` resulta em **4,71 horas por lote**. O catálogo medido tinha 250.000 produtos no lote maior. A junção de um catálogo de 1 TB pode alterar o throughput, e dois pontos são suficientes apenas para uma aproximação. Dimensione o timeout acima da estimativa e valide com um lote representativo. [Execução medida no Glue](evidencias/04-glue.txt).

Premissas mensais em `us-east-1`, com preços consultados em 06/12/2026. São quatro cargas integrais e quatro crawls. A raw e as camadas de consumo mantêm apenas o snapshot vigente em S3 Standard, com retenção máxima modelada de 30 dias. O orçamento aproxima 1 TB como 1.000 GB. Não considera tráfego entre regiões nem downloads externos.

| Componente | Conta mensal em USD | USD |
|---|---|---:|
| S3 Standard | 4.000 GB raw + 250 GB silver + 10 GB para gold, quarentena, temporários e resultados. 4.260 GB × US$ 0,023/GB-mês. | 97,98 |
| Solicitações S3 | 200.000 PUT/LIST × US$ 0,005/1.000 + 1.000.000 GET × US$ 0,0004/1.000. A ingestão multipart usa partes de 128 MB, cerca de 31.250 partes por carga de 4 TB. As operações restantes cobrem ETL e consultas. | 1,40 |
| Glue ETL | 4 × 32 DPU × 4,71453 h × US$ 0,44/DPU-h. | 265,52 |
| Crawler | 4 crawls × 2 DPU × 5 min ÷ 60 × US$ 0,44/DPU-h. | 0,29 |
| Glue Data Catalog | Menos de 1 milhão de objetos de metadados e 1 milhão de acessos no mês, dentro da franquia. | 0,00 |
| Athena | 600 consultas gold faturadas a 10 MB cada e oito diagnósticos de 50 GB cada. 0,406 TB × US$ 5/TB. | 2,03 |
| CloudWatch Logs | 2 GB ingeridos × US$ 0,50/GB + 0,25 GB-mês de armazenamento × US$ 0,03/GB-mês, sem franquia. | 1,01 |
| **Total estimado** | Soma antes de arredondar as linhas. | **368,23** |

O Glue ETL e o armazenamento S3 concentram o custo. Reduza o reprocessamento com cargas incrementais verificadas por ID e mantenha as consultas recorrentes na gold. Para raw pouco acessada, especifique uma política de retenção e compare uma classe mais econômica com os custos de recuperação e permanência mínima. [S3](https://aws.amazon.com/s3/pricing/), [valores unitários do S3 Standard](https://docs.aws.amazon.com/pdfs/whitepapers/latest/live-streaming-on-aws-with-amazon-s3/live-streaming-on-aws-with-amazon-s3.pdf#page=21), [Glue](https://aws.amazon.com/glue/pricing/), [Athena](https://aws.amazon.com/athena/pricing/), [CloudWatch Logs](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/omni-understand-pricing.html).

## Organização física no Athena

Compare a mesma gold `events_by_day` em Parquet sem particionamento e em Parquet particionado por `event_type`, mantendo a mesma consulta e os mesmos dados. Use um prefixo vazio e exclusivo para cada CTAS. O script desabilita reaproveitamento de resultado e exibe bytes lidos, tempo da engine e tempo total.

```bash
benchmark=$(date -u +%Y%m%d%H%M%S)
table="events_by_day_part_$benchmark"
bash aws-lab/scripts/athena.sh "CREATE TABLE $table
WITH (format='PARQUET', write_compression='SNAPPY',
      external_location='s3://$LAB_BUCKET/bench/$benchmark/',
      partitioned_by=ARRAY['event_type']) AS
SELECT event_date, event_count, event_type FROM events_by_day"

for example in events_by_day "$table"; do
  for repeticao in 1 2 3; do
    printf '%s - repetição %s\n' "$example" "$repeticao"
    bash aws-lab/scripts/athena.sh "SELECT SUM(event_count)
        FROM $example WHERE event_type='purchase'" || break 2
  done
done
bash aws-lab/scripts/athena.sh "DROP TABLE IF EXISTS $table"
```

Executei três consultas por organização, todas sem reutilização de resultado. As seis consultas retornaram 500.338 compras.

| Organização | Bytes escaneados por consulta | Mediana da engine | Mediana total |
|---|---:|---:|---:|
| Parquet sem partição | 15.774 | 435 ms | 592 ms |
| Parquet particionado por `event_type` | 3.414 | 538 ms | 740 ms |

A partição permitiu ao Athena abrir somente os dados de `purchase`, reduzindo os bytes escaneados em 78,36% a partir dos valores medidos. Para esse agregado pequeno, o ganho de leitura veio com aumento de 148 ms na mediana total. A amostra de três execuções não separa planejamento, abertura de arquivos e variação do serviço. Ambas as organizações ficaram abaixo do piso faturável de 10 MB por consulta. A tabela de benchmark foi removida após as medições. [Saídas da comparação](evidencias/athena-comparacao.txt), [preços e cobrança mínima do Athena](https://aws.amazon.com/athena/pricing/).

## IAM de menor privilégio

Em produção, separe as identidades de provisionamento, ETL, crawler e consulta. A role do ETL teria confiança em `glue.amazonaws.com`. No bucket do pipeline, limite `s3:ListBucket` por prefixo e permita `s3:GetBucketLocation`. Conceda `s3:GetObject` para `raw/events.jsonl`, `raw/products.parquet` e `scripts/etl.py`. Conceda `s3:GetObject`, `s3:PutObject`, `s3:DeleteObject` e operações multipart necessárias apenas em `silver/`, `gold/`, `quarentena/` e `tmp/`, pois o job sobrescreve os prefixos. Permita `logs:CreateLogGroup`, `logs:CreateLogStream` e `logs:PutLogEvents` nos grupos do Glue dedicados ao job.

O crawler lê e lista apenas `gold/` e pode consultar, criar e atualizar tabelas e partições do banco dedicado do Glue Data Catalog. A role de consulta recebe leitura da gold e das tabelas do catálogo, execução no workgroup Athena e escrita apenas no prefixo de resultados. A identidade de provisionamento gerencia recursos do Lab e tem `iam:PassRole` restrito à LabRole e ao serviço Glue. Se a produção adotar SSE-KMS, limite as ações de chave ao serviço, bucket e função correspondentes. Nenhuma política adicional precisa ser criada no Lab.

