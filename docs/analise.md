# Análise dos resultados

## Amostra original

Dos 60 eventos, 40 são visualizações, 14 são adições ao carrinho e 6 são compras de 6 usuários distintos. O catálogo tem 10 produtos, distribuídos em eletrônicos (4), livros (3) e moda (3). As compras somam R$ 1.816,26.

| Posição | Categoria | Receita | Participação entre as ranqueadas |
|---:|---|---:|---:|
| 1 | livros | R$ 885,52 | 48,76% |
| 2 | eletronicos | R$ 679,58 | 37,42% |
| 3 | moda | R$ 251,16 | 13,83% |

A [saída do pipeline](../resultados/amostra/pipeline_summary.json) tem 10 avaliações negativas, 3 neutras e 2 positivas. As métricas complementares estão no [registro da amostra](../resultados/amostra/medicoes.txt).

## Classificação de compra

A linha de base prevê a classe majoritária observada apenas no treino. Com 38 exemplos negativos e 4 positivos no treino, ela prevê sempre `0`. Obteve 16 acertos em 18 no teste, acurácia de 0,8889 e nenhuma das duas compras detectada. A árvore obteve 17 em 18, acurácia de 0,9444, 16 verdadeiros negativos, um falso negativo e um verdadeiro positivo. A diferença equivale a uma observação. O recall de 50% da classe positiva decorre de somente duas compras em teste.

`event_type_idx` deve ficar fora porque codifica o mesmo tipo que define `converteu`. Seu valor entrega se a compra já aconteceu, produzindo vazamento do alvo. Para uso operacional, as features precisam ser conhecidas no momento da previsão. A divisão solicitada é aleatória por evento, de modo que o mesmo usuário pode aparecer em treino e teste. Uma avaliação temporal, com janela anterior ao evento e validação por grupo de usuários quando aplicável, ajudaria a medir generalização. Compare também precisão, recall e área sob a curva de precisão-recall.

## Sentimento e rating

| Rating | Negativo | Neutro | Positivo |
|---:|---:|---:|---:|
| 1 | 5 | 0 | 0 |
| 2 | 5 | 0 | 0 |
| 3 | 0 | 3 | 0 |
| 4 | 0 | 0 | 2 |
| 5 | 0 | 0 | 0 |

Na amostra, notas baixas coincidem com os negativos e a nota 3 com os neutros. Não há nota 5. Os textos curtos com vocabulário recorrente favorecem o léxico. O método perde flexões, sinais de pontuação, acentos e contexto. Em “não recomendo”, por exemplo, a regra pode contar só `recomendo` se o termo anterior vier acentuado. Melhorias testáveis incluem normalizar texto, modelar o escopo da negação, revisar avaliações com divergência entre texto e nota e medir macro-F1 em amostra rotulada por pessoas.

## Ensaio oficial de 100 mil eventos

O ETL local aceitou os 100.000 eventos e gerou as duas gold em 25,12 s. A receita foi de R$ 2.486.583,81, com 9.829 compras registradas. A quarentena ficou vazia neste lote válido. Um teste com dados inválidos verificou as oito causas de rejeição e a manutenção do registro válido nas duas golds. [Medições do lote oficial](../resultados/oficial/medicoes-100k.txt), [teste de quarentena](../resultados/escala/validacao-quarentena.txt).

Sobre as 100.000 linhas de features oficiais, a linha de base obteve 0,8990 de acurácia e a árvore 0,8103. A árvore detectou 337 das 3.029 compras no teste (11,13% de recall) e produziu 3.000 falsos positivos (10,10% de precisão). O gerador sorteia o tipo de evento independentemente das três features. O contraste com a amostra ilustra a incerteza de uma avaliação com somente 18 registros no teste.

As 25.000 avaliações oficiais tiveram 8.353 resultados negativos, 8.311 neutros e 8.336 positivos. As notas 1 e 2 coincidiram com o sentimento negativo, 3 com o neutro e 4 e 5 com o positivo. O gerador escolhe a nota a partir do rótulo de um vocabulário fixo de textos. Essa relação mede consistência no conjunto sintético, com validade limitada para opiniões espontâneas.

## Ensaio oficial de 5 milhões de eventos

O ETL local aceitou os 5.000.000 eventos e gerou as duas gold em 142,27 s, dos quais 137,53 s foram consumidos antes da conclusão de silver e quarentena. A medição começa depois da geração dos arquivos. O lote válido produziu 3.002.011 visualizações, 1.497.651 adições ao carrinho e 500.338 compras entre 1º de janeiro de 2024 e 4 de julho de 2033, em UTC.

As cinco categorias somaram R$ 127.579.287,65. Casa liderou com R$ 25.766.547,13, seguida por eletrônicos com R$ 25.745.953,17. As 1.250.000 avaliações em escala tiveram 416.584 resultados negativos, 416.760 neutros e 416.656 positivos. A relação das notas com o sentimento manteve o padrão observado no lote menor. A comparação de ML usa o lote oficial de 100.000 eventos, que inclui o arquivo de features. [Medições oficiais de 5 milhões de eventos](../resultados/oficial/medicoes-5m.txt).

No Learner Lab, o Glue concluiu o lote de 5 milhões em 159 s e o crawler registrou as duas tabelas gold. O Athena devolveu as mesmas contagens por tipo e receitas por categoria verificadas localmente. [Resultados no Athena](../aws-lab/evidencias/05-athena.txt).

