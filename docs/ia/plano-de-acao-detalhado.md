# Plano de ação do projeto MercadoFacil

## Diagnóstico e objetivo

A prova pede 11 estágios locais executáveis via `run.sh`, um ETL reproduzível localmente e no Learner Lab, evidências da nuvem e documentação de engenharia e análise. A amostra e as versões oficiais foram recuperadas da cópia de origem para manter os contratos de correção.

## Sequência de trabalho

| Fase | Atividade | Forma de verificação |
|---|---|---|
| 1. Planejamento | Separar entradas, processamento local, dados na AWS e consumo. | Planejamento, diagrama e revisão após a implementação. |
| 2. Ambiente | Docker com Python 3.10, JDK 17, manifesto oficial e `run.sh`. | Imagem construída, execução sem rede e amostra comparada byte a byte. |
| 3. Parte A | Estágios, ordenação e formatos, API de leitura e testes. | Os 11 pontos de entrada exercitados, saídas da amostra guardadas e erros da API testados. |
| 4. Parte B local | Terraform fixado, ETL, silver, quarentena e gold. | Formatação e validação do Terraform, teste de rejeição e lotes oficiais em disco. |
| 5. Parte B na AWS | Apply, lote menor, lote em escala, Glue, crawler, Athena e destroy. | Registros mascarados, resultados, medição física e verificação da remoção. |
| 6. Parte C e defesa | Fundamentos, modelo dimensional, gráficos, análise, custos e inventário. | Conferência dos arquivos, links, resultados e premissas. |

## Dependências e riscos

- A verificação local precede a janela do Lab. Os lotes de 100 mil e 5 milhões têm funções distintas na validação.
- O job lê eventos e catálogo. O crawler depende das golds gravadas e o Athena depende do catálogo.
- O estado local, os planos, as credenciais temporárias e os dados em escala ficam fora do conjunto a versionar.
- As capturas devem corresponder à sessão que está sendo comprovada. A consulta do Athena precisa ser fotografada com o resultado antes da remoção do bucket ou a partir do registro salvo, se aceito na correção.

## Verificação e entrega

A auditoria documental conferiu os arquivos obrigatórios, a presença dos 11 estágios, as saídas existentes da amostra, a sintaxe dos scripts e a validação local do Terraform. A suíte completa já foi exercitada durante o desenvolvimento local. Os passos formais de histórico e PR seguem as instruções do enunciado.

[Enunciado](../../README.md), [registro de uso](../USO_DE_IA.md), [execução local](../EXECUCAO_LOCAL.md), [entrega](../../entrega/README.md).