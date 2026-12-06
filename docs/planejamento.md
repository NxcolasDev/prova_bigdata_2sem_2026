# Planejamento do projeto — MercadoFacil

## 1. Problema de negócio

A MercadoFacil é um marketplace de comércio eletrônico que possui diferentes fontes de dados relacionadas ao comportamento dos consumidores, catálogo de produtos, transações comerciais e avaliações de clientes.

O projeto busca integrar essas informações em uma plataforma de dados capaz de apoiar decisões comerciais, identificar padrões de consumo, analisar receitas e compreender a satisfação dos consumidores.

A solução deverá permitir o processamento local de uma amostra dos dados e o processamento em escala utilizando serviços de computação em nuvem.

## 2. Objetivos

### Objetivos de negócio

- Identificar as categorias de produtos com maior receita.
- Compreender o comportamento dos consumidores.
- Analisar o sentimento das avaliações.
- Avaliar a capacidade de previsão de conversões.
- Disponibilizar informações para consultas e visualizações.

### Objetivos técnicos

- Implementar os 11 estágios previstos no enunciado.
- Garantir a execução reproduzível utilizando Docker.
- Padronizar as entradas e saídas dos processamentos.
- Implementar validações de qualidade dos dados.
- Construir um pipeline integrado.
- Disponibilizar uma API de consulta.
- Processar o dataset em escala na AWS.
- Provisionar a infraestrutura utilizando Terraform.
- Validar os componentes por meio de testes automatizados.

## 3. Dados e fontes

A amostra disponibilizada contém os seguintes arquivos:

| Arquivo | Formato | Tamanho |
|---|---|---:|
| events.jsonl | JSONL | 7.730 bytes |
| events.parquet | Parquet | 5.798 bytes |
| features.parquet | Parquet | 6.009 bytes |
| products.json | JSON | 1.416 bytes |
| products.parquet | Parquet | 4.068 bytes |
| reviews.jsonl | JSONL | 1.772 bytes |
| titles.txt | TXT | 215 bytes |

Os dados estão organizados em conjuntos de eventos, produtos, avaliações e atributos destinados ao treinamento de modelos de Machine Learning, além dos títulos utilizados no processamento textual.

A amostra será utilizada durante o desenvolvimento e os testes locais. O dataset em escala será utilizado posteriormente para avaliar o processamento na nuvem.

## 4. Ferramentas de Big Data

As seguintes tecnologias estão previstas inicialmente:

| Tecnologia | Finalidade |
|---|---|
| Python 3.10 | Desenvolvimento dos componentes de processamento |
| Docker | Padronização do ambiente de execução |
| JDK 17 | Ambiente Java necessário ao Spark |
| Apache Spark | Processamento distribuído e consultas estruturadas |
| Pandas | Manipulação e análise de dados |
| NumPy | Operações numéricas |
| PyArrow | Manipulação de arquivos colunares |
| Scikit-learn | Treinamento e avaliação de modelos |
| Pytest | Testes automatizados |
| Hypothesis | Testes baseados em propriedades |
| Terraform | Provisionamento de infraestrutura |
| Amazon S3 | Armazenamento dos dados |
| AWS Glue | Processamento ETL |
| Glue Data Catalog | Catalogação dos dados |
| Amazon Athena | Consultas analíticas |
| Git | Controle de versão |

As escolhas específicas de implementação serão registradas em `docs/DECISOES.md`, incluindo alternativas consideradas e limitações identificadas.

## 5. Arquitetura

A arquitetura será dividida em dois ambientes: processamento local e processamento em nuvem.

### Ambiente local

O processamento local será executado em um container Docker, utilizando os arquivos da amostra como entrada.

Os estágios serão desenvolvidos de maneira modular, permitindo execução independente, testes isolados e integração posterior.

O script `run.sh` será responsável por disponibilizar uma interface padronizada de execução.

Os resultados serão utilizados pelo pipeline integrado, pelas visualizações e pela API de consulta.

### Ambiente em nuvem

A infraestrutura será provisionada utilizando Terraform no AWS Academy Learner Lab, na região us-east-1.

O armazenamento será organizado em três camadas:

- Raw: armazenamento dos dados originais.
- Silver: dados tratados, tipados e validados.
- Gold: dados agregados e preparados para consumo analítico.

Os registros rejeitados durante as validações serão direcionados para uma área de quarentena.

O AWS Glue será utilizado para processamento dos dados. O catálogo permitirá a identificação das tabelas, enquanto o Amazon Athena disponibilizará consultas analíticas.

### Diagrama de arquitetura

O desenho inicial será disponibilizado em `docs/img/arquitetura.png`.

O diagrama será revisado durante o desenvolvimento para refletir eventuais alterações nas decisões técnicas.

## 6. Riscos

| Risco | Estratégia de mitigação |
|---|---|
| Incompatibilidade de dependências | Utilizar versões fixadas e Docker |
| Divergência nos formatos de saída | Criar testes para os contratos |
| Problemas de qualidade dos dados | Aplicar validações e quarentena |
| Limitações de memória | Utilizar processamento distribuído e testar volumes progressivamente |
| Restrições do Learner Lab | Validar permissões antes do provisionamento |
| Expiração de credenciais | Utilizar credenciais temporárias e organizar as sessões |
| Exposição de informações sensíveis | Não versionar credenciais ou arquivos de estado |
| Falhas de integração | Validar individualmente os estágios |
| Custos desnecessários | Dimensionar os recursos e destruir a infraestrutura após cada sessão |

## 7. Cronograma

| Etapa | Atividade |
|---|---|
| 1 | Planejamento e arquitetura inicial |
| 2 | Configuração do ambiente Docker |
| 3 | Implementação e validação do WordCount |
| 4 | Implementação dos estágios de processamento |
| 5 | Modelagem dimensional |
| 6 | Machine Learning e NLP |
| 7 | Visualização e pipeline integrado |
| 8 | Desenvolvimento da API |
| 9 | Provisionamento da infraestrutura AWS |
| 10 | Implementação e validação do ETL |
| 11 | Consultas analíticas e estimativa de custos |
| 12 | Revisão das documentações, testes e entrega |

O desenvolvimento será realizado de forma incremental, com commits pequenos, frequentes e realizados manualmente.

## 8. Revisão final

Esta seção será preenchida após a implementação, registrando as diferenças entre a arquitetura planejada e a arquitetura efetivamente construída, bem como as justificativas das alterações realizadas.