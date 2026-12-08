# Capturas das evidências no Learner Lab

Os TXT guardam as saídas mascaradas da primeira execução em us-east-1. Os PNGs selecionados são capturas do terminal mostrando esses registros. As imagens da segunda execução foram preservadas em .local. O [índice das evidências](../aws-lab/evidencias/README.md) liga as capturas aos registros e indica o print pendente do Athena.

## Tirar as seis capturas agora

Abra a pasta do projeto no Windows Terminal com PowerShell. Rode cada comando abaixo, amplie a janela se necessário e capture com **Win + Shift + S**. Mostre a data e hora registrada, `us-east-1`, o comando e o trecho do resultado pedido. Os horários da evidência são os da execução registrada. Salve as capturas diretamente em `aws-lab/evidencias/` com os nomes de `01-identidade.png` a `06-destroy.png`. Preserve os TXT originais.

```powershell
$ev = 'aws-lab/evidencias'
```

| Item e nome da captura | Comando no PowerShell | O que mostrar no recorte |
|---|---|---|
| 1. `01-identidade.png` | `Get-Content "$ev/01-identidade.txt" -Encoding UTF8` | `aws sts get-caller-identity`, ARN com `assumed-role/voclabs`, conta e sessão mascaradas. |
| 2. `02-apply.png` | `Get-Content "$ev/02-apply.txt" -Encoding UTF8` | `terraform apply` e `Apply complete! Resources: 5 added, 0 changed, 0 destroyed.` |
| 3. `03-s3.png` | `Get-Content "$ev/03-s3.txt" -Encoding UTF8` | Comando de listagem de `raw/`, os três objetos e `Total Size: 806845253`. |
| 4. `04-glue.png` | `Get-Content "$ev/04-glue.txt" -Encoding UTF8` | Nome ou ID da execução do lote completo, `Glue SUCCEEDED`, 159 s e `Crawler SUCCEEDED`. |
| 5. `05-athena.png` | `Get-Content "$ev/05-athena.txt" -Encoding UTF8` | Consulta `SELECT category, revenue ...`, resultados para as cinco categorias e estatística da consulta. A segunda consulta mostra 500.338 compras. |
| 6. `06-destroy.png` | `Get-Content "$ev/06-destroy.txt" -Encoding UTF8 -Tail 28` | `remove_bucket`, `Destroy complete! Resources: 5 destroyed.` e as verificações posteriores de ausência. |

Se o terminal ficar pequeno no item 2, mostre um recorte do próprio registro contendo o início, as criações concluídas e o resumo. O comando seleciona essas linhas da saída original.

```powershell
Select-String -Path "$ev/02-apply.txt" -Pattern '^Data/hora','^Regiao','^\$ terraform','Creation complete','Apply complete' |
  ForEach-Object { $_.Line }
```

Para registrar a comparação física solicitada em `nuvem.md`, abra também `Get-Content "$ev/athena-comparacao.txt" -Encoding UTF8`. As duas séries identificam a tabela sem partição e a particionada por tipo. As seis consultas retornaram 500.338, com 15.774 bytes lidos por consulta sem partição e 3.414 bytes na particionada. As medianas totais foram 592 ms e 740 ms, respectivamente.

## Onde capturar durante uma nova sessão

Entre no console pelo AWS Academy Learner Lab e confirme **N. Virginia — us-east-1**. Os recursos da sessão anterior foram removidos pelo destroy. A tabela abaixo combina os lugares para abrir no console com as saídas que valem registrar no terminal durante uma nova execução.

| Item | Onde ir durante a execução | Trecho ou tela que deve aparecer |
|---|---|---|
| 1. STS | Terminal com as credenciais temporárias da sessão. | Saída mascarada de `aws sts get-caller-identity` antes do apply. |
| 2. Apply | Terminal em que o Terraform executou. | Comando, horário, região e mensagem `Apply complete!`. O console permite corroborar a existência do bucket, job e crawler. |
| 3. S3 | **S3 → General purpose buckets → bucket da sessão → Objects → raw/**. | Use a tela para identificar o prefixo. Inclua no terminal `Total Objects` e `Total Size` obtidos com `aws s3 ls --recursive --summarize`. |
| 4. Glue | **AWS Glue → ETL jobs → Job run monitoring → Job runs**. Filtre pelo nome do job e selecione a execução maior. Para o crawler, use **Crawlers → nome do crawler → Crawler runs**. | Captura do job com status **Succeeded**, hora e nome ou ID. A tela do crawler complementa a prova de publicação no catálogo. |
| 5. Athena | **Athena → Query editor**. Selecione o banco no catálogo `AwsDataCatalog` e abra **Results** depois da consulta. Use **Query stats** para o benchmark e **Recent queries** para localizar as execuções, enquanto disponíveis. | Para a prova principal, mantenha SQL e linhas do resultado visíveis. Para o benchmark, mostre os bytes e o tempo de cada organização. |
| 6. Destroy | Terminal onde o Terraform executou a limpeza. | Capture a confirmação `Destroy complete!` e a linha de remoção do bucket. Fotografe os itens 1 a 5 antes deste passo. |

O histórico do Athena pode guardar o estado e as estatísticas da execução. Os CSVs gerados pela sessão anterior ficavam no bucket do projeto e foram removidos com ele. Para mostrar as linhas retornadas naquela sessão, use o TXT preservado. [Monitoramento de jobs do Glue](https://docs.aws.amazon.com/glue/latest/dg/view-job-runs.html), [histórico dos crawlers](https://docs.aws.amazon.com/glue/latest/dg/console-crawlers-details.html), [histórico de consultas do Athena](https://docs.aws.amazon.com/athena/latest/ug/queries-viewing-history.html), [estatísticas do Athena](https://docs.aws.amazon.com/athena/latest/ug/query-stats.html), [local dos resultados no S3](https://docs.aws.amazon.com/athena/latest/ug/querying-finding-output-files.html).

## Comandos para uma execução ao vivo

Use Bash na raiz do projeto com AWS CLI v2 e Terraform 1.9 ou compatível. O [procedimento completo do Lab](../aws-lab/nuvem.md) inclui geração da escala, variáveis e comparação. Os blocos a seguir permitem pausar depois de cada evidência e tirar a captura antes de seguir. Se preferir usar o container auxiliar que já foi instalado neste computador, abra um Bash nele pelo PowerShell. A pasta de credenciais entra como somente leitura.

```powershell
$root = (Get-Location).Path
$awsDir = Join-Path $root '.aws'
if (!(Test-Path (Join-Path $awsDir 'credentials'))) {
    $awsDir = Join-Path $env:USERPROFILE '.aws'
}
docker run --rm -it -v "${root}:/work" -v "${awsDir}:/aws-session:ro" -v mercadofacil-lab-tf:/tf-data -e "TF_DATA_DIR=/tf-data" -e "AWS_SHARED_CREDENTIALS_FILE=/aws-session/credentials" -e "AWS_CONFIG_FILE=/aws-session/config" mercadofacil-lab-tools:local
```

### Sessão e infraestrutura

O bucket deve ser novo, exclusivo e globalmente único. Defina um nome válido no lugar do valor de exemplo. Guarde as duas variáveis `TF_VAR_*` na mesma sessão até o destroy. Antes do apply, confirme que o plano aponta para os recursos desta nova execução.

```bash
set -o pipefail
export AWS_REGION=us-east-1 AWS_DEFAULT_REGION=us-east-1 AWS_PAGER=""
export TZ=America/Sao_Paulo
stamp() { date -Iseconds; printf 'Regiao %s\n' "$AWS_REGION"; }
mask() {
  sed -E 's/[0-9]{12}/XXXXXXXXXXXX/g; s/(ASIA|AKIA)[0-9A-Z]{16}/[mascarado]/g; s#(assumed-role/[^/]+/)[^"]+#\1[mascarado]#g'
}

stamp
aws sts get-caller-identity --query '{Account:Account,Arn:Arn}' --output json | mask

export TF_VAR_bucket_name="mercadofacil-seu-ra-sufixo"
export TF_VAR_lab_role_arn="$(aws iam get-role --role-name LabRole --query Role.Arn --output text)"
terraform -chdir=aws-lab/infra init -input=false
terraform -chdir=aws-lab/infra fmt -check
terraform -chdir=aws-lab/infra validate
terraform -chdir=aws-lab/infra plan -input=false -no-color -out=captura.tfplan 2>&1 | mask
stamp
terraform -chdir=aws-lab/infra apply -input=false -no-color captura.tfplan 2>&1 | mask
stamp

export LAB_BUCKET="$(terraform -chdir=aws-lab/infra output -raw bucket_name)"
export LAB_DB="$(terraform -chdir=aws-lab/infra output -raw database_name)"
export LAB_JOB="$(terraform -chdir=aws-lab/infra output -raw job_name)"
export LAB_CRAWLER="$(terraform -chdir=aws-lab/infra output -raw crawler_name)"
```

### Lote menor antes do lote em escala

Se os diretórios `aws-lab/data/escala-menor` e `aws-lab/data/escala` já contiverem os arquivos oficiais desta pasta, use-os. Em uma cópia sem os dados gerados, use o gerador oficial conforme o [procedimento de reprodução](../aws-lab/nuvem.md#reprodução-local). A execução registrada em escala usou `events.jsonl`, `products.parquet` e `reviews.jsonl`.

```bash
aws s3 sync aws-lab/data/escala-menor/ "s3://$LAB_BUCKET/raw/" --delete
bash aws-lab/scripts/rodar_glue.sh
bash aws-lab/scripts/athena.sh 'SELECT event_type, SUM(event_count) FROM events_by_day GROUP BY event_type'
```

Depois que o lote menor passar, execute o lote completo. O `--delete` é aplicado ao prefixo raw do bucket exclusivo desta sessão para retirar arquivos do lote anterior.

```bash
aws s3 sync aws-lab/data/escala/ "s3://$LAB_BUCKET/raw/" --delete
stamp
aws s3 ls "s3://$LAB_BUCKET/raw/" --recursive --summarize
bash aws-lab/scripts/rodar_glue.sh
stamp
bash aws-lab/scripts/athena.sh 'SELECT category, revenue FROM revenue_by_category ORDER BY revenue DESC'
bash aws-lab/scripts/athena.sh 'SELECT event_type, SUM(event_count) AS total FROM events_by_day GROUP BY event_type ORDER BY event_type'
```

No editor SQL do Athena, use o banco indicado por `LAB_DB`. Se o workgroup exigir um local de resultados, use `s3://<bucket da sessão>/athena/`. Capture os resultados e execute a [comparação física](../aws-lab/nuvem.md#organização-física-no-athena) antes da limpeza.

### Limpeza e última captura

Confira que o plano de remoção contém apenas os recursos da sessão em que você está trabalhando.

```bash
terraform -chdir=aws-lab/infra plan -destroy -no-color 2>&1 | mask
```

Depois de conferir o plano, execute o destroy e tire a captura.

```bash
stamp
terraform -chdir=aws-lab/infra destroy -no-color -auto-approve 2>&1 | mask
stamp
terraform -chdir=aws-lab/infra state list
```

Guarde a captura final com o resumo da remoção. Se estiver mostrando o console ou o terminal, mantenha a tela de credenciais fechada e cubra os números de conta que apareçam na barra do console antes de salvar o recorte.

