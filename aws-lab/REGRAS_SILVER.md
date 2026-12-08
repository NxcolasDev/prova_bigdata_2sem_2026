# Regras da camada silver

Raw preserva cada arquivo recebido. O ETL consome `events.jsonl` e usa `products.parquet` como dimensão de referência da gold. Avaliações, features, títulos e cópias em outros formatos ficam na raw para seus consumidores. A silver contém um Parquet tipado por evento válido e único.

| Regra | Motivo na quarentena |
|---|---|
| Cada linha contém um objeto JSON parseável. | `json_invalido` |
| `event_id` é texto não vazio depois de remover espaços nas pontas. | `event_id_ausente` |
| `user_id` e `product_id` são inteiros de 64 bits, sem nulos. | `user_id_invalido` ou `product_id_invalido` |
| `ts` é um inteiro de 64 bits e representa epoch em segundos, sem nulo. | `ts_invalido` |
| `event_type` pertence a `view`, `add_to_cart`, `purchase`. | `event_type_invalido` |
| `price` é finito, não nulo, não negativo e representável em `DECIMAL(20,2)`. | `price_invalido` |
| Entre linhas válidas de mesmo ID, vence o menor timestamp. O desempate usa usuário, produto, tipo, preço e texto bruto nessa ordem. | `event_id_duplicado` |

Os testes sintáticos e de campo têm precedência sobre a deduplicação. Cada rejeição guarda o identificador disponível, o motivo principal e o texto de origem. O preço válido é arredondado a centavos pela conversão decimal do Spark. A gold `revenue_by_category` conta compras com correspondência no catálogo, usando o preço do evento. A gold `events_by_day` conta todos os eventos silver por data UTC e tipo.

A escrita usa substituição completa por prefixo e o job limita a uma execução simultânea. Em caso de falha parcial, a recuperação consiste em manter os consumidores fora das saídas em reconstrução e repetir o job com a mesma raw. Em produção, snapshots com publicação atômica e uma política de retenção da quarentena protegeriam consumidores e dados pessoais.

