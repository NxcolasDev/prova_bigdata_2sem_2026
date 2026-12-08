# Planejamento da plataforma MercadoFacil

## Problema de negócio

O marketplace precisa relacionar interações com produtos a receita e avaliações. Os dados chegam em formatos diferentes e precisam produzir indicadores consistentes para operações, catálogo e atendimento.

## Objetivos

- Executar os 11 estágios da interface em um ambiente isolado e reproduzível, com a API pronta em até 30 segundos.
- Reconciliar a receita por categoria com as compras de produtos presentes no catálogo e publicar as cinco categorias de maior receita.
- Publicar duas tabelas gold e encaminhar todos os eventos inválidos ou duplicados à quarentena com um motivo explícito.
- Medir a acurácia de teste contra um preditor majoritário e comparar sentimento com a nota das avaliações.

## Dados e fontes

A amostra original contém eventos em JSONL e Parquet, catálogo em JSON e Parquet, avaliações em JSONL, títulos em texto e características de ML em Parquet. O gerador oficial produz dados sintéticos determinísticos para reproduzir a amostra e executar os ensaios em escala.

## Ferramentas de Big Data

PySpark executa MapReduce via RDD, agregação via SQL e ETL de modo compatível com Glue. Uma leitura reativa consome JSONL com estado incremental. SQLite JSON modela documentos do catálogo e permite consultar seus atributos. PyArrow lê e grava dados colunares, scikit-learn avalia o classificador e o servidor HTTP da biblioteca padrão publica resultados pré-calculados. Terraform, S3, Glue e Athena compõem a execução no Learner Lab.

## Arquitetura

![Arquitetura da plataforma](img/arquitetura.png)

A origem local alimenta estágios independentes e o pipeline integrado. A API consome arquivos de saída materializados, permitindo consultas sem iniciar Spark. Na nuvem, S3 separa entrada, validação, quarentena e agregados. O crawler registra somente os agregados de consumo. O mesmo script Spark aceita caminhos locais e S3.

## Riscos

| Risco | Mitigação |
|---|---|
| Deriva de schema e duplicatas | Validar na entrada da silver com motivos por registro. |
| Vazamento de alvo e classe desbalanceada | Excluir o tipo do evento, preservar a divisão exigida e usar linha de base majoritária. |
| Restrições do Learner Lab e expiração de credenciais | Usar LabRole existente, validar o ETL em disco e separar medições locais das evidências AWS. |
| Divergência entre Windows e o corretor | Fixar versões e executar em container Linux com rede desativada. |
| Pacote recebido sem gerador e manifesto de versões | Preservar a amostra fornecida, documentar os pins adotados e criar um gerador de escala identificado como substituto. |

## Cronograma

| Fase | Entrega e verificação |
|---|---|
| 1. Planejamento e ambiente | Documento, arquitetura e dependências fixadas. |
| 2. Execução local | Onze estágios, testes e resultados sobre a amostra. |
| 3. ETL e infraestrutura | Silver, quarentena e gold em disco, Terraform validado e procedimentos do Lab. |
| 4. Análise e entrega local | Modelo dimensional, gráficos, análise, decisões, custos e revisão de arquitetura. |

## Revisão após a implementação

O desenho final mostra a quarentena como ramificação do Glue, o catálogo como dependência da consulta Athena e os arquivos CSV/JSON como dependência de inicialização da API. O fluxo local do ETL compartilha o código do job e foi incluído para reproduzir validação e agregações no container. O ensaio preliminar usou um gerador separado. Depois, o gerador e o manifesto oficiais foram recuperados da cópia de origem. O [script de figuras](../scripts/gerar_figuras.py) é a fonte editável do diagrama.

