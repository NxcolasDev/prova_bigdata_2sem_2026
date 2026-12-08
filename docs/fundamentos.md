# Fundamentos de Big Data na MercadoFacil

| Característica | Medição | Implicação |
|---|---|---|
| Volume | A amostra tem 60 eventos, 10 produtos e 15 avaliações. A escala oficial tem 5.000.000 eventos, 250.000 produtos e 1.250.000 avaliações. Os três arquivos produzidos para o ensaio local somam 806.845.253 bytes. | A amostra permite validar a regra de negócio. O volume sintético exercita parsing e shuffle sem depender do Learner Lab. |
| Variedade | A amostra contém quatro formatos para sete arquivos de dados. Seus eventos ocupam 7.730 bytes em JSONL e 5.798 bytes em Parquet. No lote oficial de 100.000 eventos, os mesmos registros ocupam 12.919.815 bytes em JSONL e 1.940.117 em Parquet, uma redução de 84,98%. | JSONL facilita ingestão orientada a registros, Parquet permite projetar colunas, JSON representa o catálogo e TXT mantém os títulos como texto livre. No arquivo pequeno, cabeçalhos e metadados influenciam a comparação de tamanhos. |
| Velocidade | Os timestamps dos 60 eventos cobrem 3.540 segundos. O gerador oficial mantém a cadência sintética de um evento por minuto em todos os volumes. | Em produção, a taxa de ingestão, as rajadas e o atraso de processamento seriam medidos separadamente. |
| Veracidade | A amostra tem 39 usuários e só 6 compras. A verificação da silver injeta oito ocorrências rejeitadas e confirma um evento válido. | A baixa frequência de compras motiva uma linha de base de ML. Na ingestão, motivos de rejeição permitem acompanhar deriva de schema e duplicação. |

## Escalabilidade

Mantenha os dados brutos em S3 e use Spark para distribuir leitura, deduplicação e agregações. Armazene os dados tipados em Parquet e entregue tabelas gold pequenas para consultas repetidas. O custo adicional está no armazenamento de camadas, na ordenação da janela por ID e em arquivos pequenos criados por excesso de partições. Evite compactar o JSONL bruto com um codec que impeça leitura divisível. Em cargas maiores, monitore bytes de shuffle, spill em disco, distribuição por partição e latência antes de escolher a quantidade de workers.

## Privacidade e ética

`user_id`, timestamps e históricos de navegação ou compra podem permitir reidentificação de clientes mesmo sem nomes. O campo `text` das avaliações pode carregar dados pessoais ou sensíveis inseridos espontaneamente. A LGPD exige finalidade, adequação e necessidade no tratamento (art. 6º), hipótese legal adequada ao caso (arts. 7º e 11, se aplicável), efetivação de direitos (art. 18) e medidas de segurança (art. 46). Separe pseudônimos das chaves de identidade, aplique políticas de retenção, filtre dados pessoais em textos, proteja raw e quarentena por permissões específicas e disponibilize métricas agregadas para consumo. Revise potenciais vieses nas previsões de compra e evite usar a análise para inferir atributos sensíveis. [Lei nº 13.709/2018, texto oficial](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm).

## HDFS

O `events.jsonl` gerado com o script oficial, 5 milhões de linhas e seed 42 mede **653.947.457 bytes**. Usando 128 MiB por bloco, ou 134.217.728 bytes, são `ceil(653.947.457 / 134.217.728) = 5` blocos lógicos. Quatro ficam completos e o último tem 117.076.545 bytes. Com fator de replicação 3, são 15 réplicas de blocos e `653.947.457 × 3 = 1.961.842.371` bytes brutos de dados, cerca de 1,83 GiB, excluindo metadados e checksums. O teto se todos os blocos fossem cheios seria `15 × 128 MiB = 1,875 GiB`. [Tamanhos medidos](../resultados/oficial/tamanhos-5m.txt).

O tamanho do bloco controla a granularidade de armazenamento e processamento, reduzindo o número de blocos gerenciados para arquivos grandes. O fator 3 mantém três cópias de cada bloco em DataNodes e permite recuperar a leitura enquanto pelo menos uma cópia saudável estiver disponível. A distribuição entre racks depende da topologia e da política de posicionamento.

