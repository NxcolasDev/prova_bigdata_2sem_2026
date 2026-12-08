# Modelo dimensional

O modelo estrela separa as interações das avaliações. A dimensão de produto é compartilhada pelas duas tabelas fato. Uma análise que combine receita e notas deve agregar cada fato no seu grão antes de juntá-los, evitando multiplicar compras pelo número de avaliações.

| Tabela | Grão e chaves | Uso |
|---|---|---|
| `fato_evento` | Um evento aceito na silver, com PK `evento_id` e FKs para data, produto, usuário e tipo. | Contagem aditiva de linhas e soma de `preco_evento` para compras. |
| `fato_avaliacao` | Uma avaliação por `avaliacao_id`, com FK para produto. A fonte não possui data ou usuário da avaliação. | Contagem, nota média calculada com soma e contagem, e distribuição de sentimento. |
| `dim_produto` | Uma versão por produto e início de validade, com chave substituta. | Categorias, marcas e preços de lista válidos na data do evento. |
| `dim_data` | Uma data em UTC, chave `AAAAMMDD`. | Agregações por período. |
| `dim_usuario` | Um pseudônimo por usuário com chave substituta. | Compradores distintos e análise de coortes com acesso restrito. |
| `dim_tipo_evento` | Um registro para cada tipo permitido. | Filtro de compras e contagem por tipo. |

Alterações no catálogo abrem nova versão de produto na dimensão. A carga encerra a versão vigente e resolve a FK do evento no intervalo `[valido_desde, valido_ate)`, com verificação de sobreposição por produto. Com o catálogo instantâneo da prova, há uma versão por produto. Como a avaliação não tem timestamp, seu vínculo usa a versão de produto conhecida na ingestão.

A receita usa o preço do evento, que pode divergir do preço de lista. A quantidade de compradores distintos e a média das notas precisam ser recalculadas no grão da consulta. O [DDL e a consulta analítica](modelo-dimensional.sql) estão em SQL para PostgreSQL. A consulta responde qual categoria liderou a receita de compras por mês, com desempate alfabético.

