-- DDL para PostgreSQL. A data do evento é apurada em UTC pela carga.
CREATE TABLE dim_data (
    data_id       integer PRIMARY KEY,
    data          date NOT NULL UNIQUE,
    ano           smallint NOT NULL,
    mes           smallint NOT NULL CHECK (mes BETWEEN 1 AND 12)
);

CREATE TABLE dim_produto (
    produto_sk    bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    produto_id    bigint NOT NULL,
    categoria     text NOT NULL,
    marca         text NOT NULL,
    titulo        text NOT NULL,
    preco_lista   numeric(20, 2) NOT NULL CHECK (preco_lista >= 0),
    valido_desde  timestamptz NOT NULL,
    valido_ate    timestamptz,
    UNIQUE (produto_id, valido_desde),
    CHECK (valido_ate IS NULL OR valido_ate > valido_desde)
);

CREATE UNIQUE INDEX dim_produto_uma_versao_corrente
    ON dim_produto (produto_id) WHERE valido_ate IS NULL;

CREATE TABLE dim_usuario (
    usuario_sk    bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    identificador_pseudonimo text UNIQUE NOT NULL
);

CREATE TABLE dim_tipo_evento (
    tipo_id       smallint PRIMARY KEY,
    nome          text UNIQUE NOT NULL CHECK (nome IN ('view', 'add_to_cart', 'purchase'))
);

CREATE TABLE fato_evento (
    evento_id     text PRIMARY KEY,
    data_id       integer NOT NULL REFERENCES dim_data (data_id),
    produto_sk    bigint NOT NULL REFERENCES dim_produto (produto_sk),
    usuario_sk    bigint NOT NULL REFERENCES dim_usuario (usuario_sk),
    tipo_id       smallint NOT NULL REFERENCES dim_tipo_evento (tipo_id),
    instante      timestamptz NOT NULL,
    preco_evento  numeric(20, 2) NOT NULL CHECK (preco_evento >= 0)
);

CREATE TABLE fato_avaliacao (
    avaliacao_id  text PRIMARY KEY,
    produto_sk    bigint NOT NULL REFERENCES dim_produto (produto_sk),
    nota          smallint NOT NULL CHECK (nota BETWEEN 1 AND 5),
    tokens        integer NOT NULL CHECK (tokens >= 0),
    sentimento    text NOT NULL CHECK (sentimento IN ('pos', 'neg', 'neu'))
);

CREATE INDEX fato_evento_data_tipo ON fato_evento (data_id, tipo_id);

-- Qual categoria recebeu mais receita de compras por mês?
WITH receitas AS (
    SELECT d.ano, d.mes, p.categoria, SUM(e.preco_evento) AS receita
    FROM fato_evento e
    JOIN dim_data d ON d.data_id = e.data_id
    JOIN dim_produto p ON p.produto_sk = e.produto_sk
    JOIN dim_tipo_evento t ON t.tipo_id = e.tipo_id
    WHERE t.nome = 'purchase'
    GROUP BY d.ano, d.mes, p.categoria
), ranking AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY ano, mes ORDER BY receita DESC, categoria
    ) AS posicao
    FROM receitas
)
SELECT ano, mes, categoria, receita FROM ranking
WHERE posicao = 1
ORDER BY ano, mes;

