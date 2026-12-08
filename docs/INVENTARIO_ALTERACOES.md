# Inventário das alterações do projeto

O inventário toma como ponto de partida a pasta de teste recebida no início, com o enunciado, a amostra e os modelos de documentação. Os resultados gerados e o estado local estão discriminados para facilitar a cópia do projeto.

## Arquivos adicionados ou restaurados

| Área | Arquivos | Função |
|---|---|---|
| Execução | `run.sh`, `Dockerfile`, `.dockerignore` | Entrada da prova, ambiente Python e Java e exclusões do contexto de build. |
| Arquivos oficiais recuperados | `requirements.txt`, `gerar_dados.py` | Manifesto de dependências e gerador restaurados byte a byte da cópia de origem. |
| Exclusões locais | `.gitignore` | Arquivo de origem recuperado, com acréscimo de `.local/` para proteger controles e planos temporários. |
| Implementação local | `mercadofacil/__init__.py`, `mercadofacil/cli.py`, `mercadofacil/stages.py`, `mercadofacil/api.py` | Pacote, roteamento da CLI, estágios de dados e API HTTP. |
| Scripts de apoio | `scripts/executar_amostra.sh`, `scripts/gerar_figuras.py`, `scripts/medir_resultados.py` | Geração das saídas da amostra, figuras e medições estatísticas. |
| Job e scripts AWS | `aws-lab/job/etl.py`, `aws-lab/scripts/bucket.sh`, `aws-lab/scripts/rodar_glue.sh`, `aws-lab/scripts/athena.sh`, `aws-lab/scripts/gerar_escala.py` | ETL Spark local e Glue, ciclo de vida do S3, monitoramento de execução, consultas e gerador preliminar. A reprodução oficial usa `gerar_dados.py`. |
| Terraform | `aws-lab/infra/main.tf`, `aws-lab/infra/versions.tf`, `aws-lab/infra/variables.tf`, `aws-lab/infra/outputs.tf`, `aws-lab/infra/terraform.tfvars.example` | Recursos, provider fixado, variáveis, saídas e exemplo sem credenciais. |
| Testes | `tests/test_local.py`, `tests/verificar_etl.py` | Contratos da CLI e API, geração da amostra e teste de quarentena em Spark. |
| Documentação acrescentada | `docs/EXECUCAO_LOCAL.md`, `docs/analise.md`, `docs/modelo-dimensional.sql` | Reproduzir a execução, interpretar as medições e consultar o DDL. |
| Figuras | `docs/img/arquitetura.png`, `docs/img/eventos_por_tipo.png`, `docs/img/receita_categorias.png` | Arquitetura e dois gráficos da amostra. |
| Índice das evidências | `aws-lab/evidencias/README.md` | Índice dos seis itens e dos registros da execução. |
| Material de defesa | `docs/GUIA_EVIDENCIAS.md`, `docs/INVENTARIO_ALTERACOES.md`, `docs/GUIA_ESTUDO_E_DEFESA.md` | Roteiro de capturas, inventário e guia para estudar e simular uma banca. |

## Arquivos existentes preenchidos

| Arquivo | Alteração |
|---|---|
| `docs/DECISOES.md` | Substituição do modelo pelas escolhas de implementação, justificativas e limitações. |
| `docs/api.md` | Rotas, tipo das respostas, erros e forma de subir a API. |
| `docs/fundamentos.md` | Características dos dados, escalabilidade, privacidade e conta de blocos no HDFS. |
| `docs/modelo-dimensional.md` | Grão, dimensões, fatos e fluxo do modelo dimensional. |
| `docs/planejamento.md` | Objetivos, arquitetura, riscos, cronograma e revisão da implementação. |
| `docs/visualizacao.md` | Perguntas de negócio, interpretação e links para os gráficos. |
| `aws-lab/REGRAS_SILVER.md` | Regras de validação, prioridade dos motivos, deduplicação e quarentena. |
| `aws-lab/nuvem.md` | Reprodução local e remota, IAM, estimativa de custo e benchmark medido no Athena. |

O `README.md` do enunciado, os dados em `data/amostra/`, os modelos em `entrega/` e `aws-lab/.gitignore` foram preservados. O material em `AGENTS.md`, `.cursor/`, `.github/` e `.kiro/` pertence ao contexto do repositório e fica fora da lista de arquivos implementados.

## Evidências e resultados adicionados

| Pasta | Arquivos produzidos |
|---|---|
| `aws-lab/evidencias/` | Seis TXT, `athena-comparacao.txt` e cinco capturas originais dos registros da primeira execução. A captura do Athena está pendente. Os originais da segunda execução estão em `.local/evidencias-outra-execucao/` e `.local/evidencias-originais-revisao/`. |
| `resultados/amostra/` | `catalog_query.json`, `dashboard_dataset.csv`, `event_counts.csv`, `medicoes.txt`, `ml_metrics.json`, `pipeline_summary.json`, `revenue_by_category.csv`, `revenue_by_user.csv`, `sentiment.csv`, `top_categories.csv` e `wordcount.csv`. |
| `resultados/oficial/` | `etl-100k.txt`, `etl-5m.txt`, `medicoes-100k.txt`, `medicoes-5m.txt`, `tamanhos-5m.txt` e dados em `lake-100k/` e `gold-5m/`. |
| `resultados/escala/` | `etl-100k.txt`, `etl-5m.txt`, `etl-amostra.txt`, `medicoes.txt`, `medicoes-100k.txt`, `validacao-quarentena.txt` e dados em `lake-100k/`. Registra o ensaio preliminar e a prova de quarentena. |
| `aws-lab/data/escala-menor/` | Os sete arquivos gerados pelo script oficial para 100.000 eventos. |
| `aws-lab/data/escala/` | `events.jsonl`, `products.parquet` e `reviews.jsonl` do lote oficial de 5.000.000 de eventos. |

Dentro de `lake-100k/` e `gold-5m/`, o Spark gerou arquivos `part-*.snappy.parquet`, marcadores `_SUCCESS` e metadados locais de checksum. `lake-100k/` contém quatro tabelas sob `silver/`, `quarentena/` e `gold/`. `gold-5m/` tem as duas tabelas de consumo `events_by_day` e `revenue_by_category`. Os nomes dos arquivos de parte variam entre execuções. Para listar os nomes concretos desta cópia, use PowerShell na raiz.

```powershell
Get-ChildItem resultados, aws-lab/data, aws-lab/evidencias -Recurse -Force -File |
  Resolve-Path -Relative |
  Sort-Object
```

## Arquivos locais fora do pacote de entrega

- `aws-lab/infra/.terraform.lock.hcl`, `terraform.tfstate` e `terraform.tfstate.backup` foram gerados pela ferramenta nesta pasta. O estado atual está vazio após o destroy. O backup e os planos podem conter metadados de conta.
- `.local/terraform-aws/Dockerfile` é a imagem auxiliar usada neste computador. `.local/cloud/run.sh` coordenou a sessão, `.local/cloud/render.py` renderizou os registros e `.local/cloud/` guarda o plano e logs de trabalho. O fluxo portátil está documentado em `aws-lab/nuvem.md`.
- `.gitignore` cobre `.local/`, `aws-lab/data/`, credenciais e estados do Terraform. Ao copiar para outro repositório, confira o conteúdo que será publicado. As capturas e os TXT mascarados de `aws-lab/evidencias/` são os arquivos da comprovação.

