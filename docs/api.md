# API local de consulta

A API lê `revenue_by_category.csv`, `top_categories.csv`, `dashboard_dataset.csv` e `pipeline_summary.json` no diretório indicado. Os dados carregados ficam disponíveis para consultas concorrentes. Reinicie depois de trocar os arquivos.

## Execução

```bash
mkdir -p resultados/amostra
out=resultados/amostra
./run.sh sql --input data/amostra --output "$out/revenue_by_category.csv"
./run.sh dw --input "$out/revenue_by_category.csv" --output "$out/top_categories.csv"
./run.sh viz --input "$out/top_categories.csv" --output "$out/dashboard_dataset.csv"
./run.sh pipeline --input data/amostra --output "$out/pipeline_summary.json"
./run.sh api --input "$out" --port 8000
```

O servidor roda em primeiro plano em `0.0.0.0`, com porta padrão 8000. Para usar a API do container a partir da máquina local, publique a porta com `-p 127.0.0.1:8000:8000`.

| Método e rota | Resposta 200 |
|---|---|
| `GET /health` | Objeto com `status` igual a `ok`. |
| `GET /receita-por-categoria` | Lista de objetos com `category` e `revenue`, ordenada pela categoria. |
| `GET /receita-por-categoria/{categoria}` | Objeto da categoria solicitada, com o segmento codificado na URL. |
| `GET /top-categorias` | Lista com `category`, `rank`, `revenue`, `pct_share`, ordenada pelo rank. |
| `GET /resumo` | Objeto gravado pelo estágio `pipeline`. |

Todo corpo de resposta usa JSON UTF-8 e chaves ordenadas. Receita e participação são strings decimais com duas casas, e rank é inteiro. Caminho ou categoria inexistente retornam 404. Métodos diferentes de GET retornam 405 com `Allow: GET`. A resposta HEAD segue HTTP e tem corpo vazio.

```console
$ curl -s http://127.0.0.1:8000/health
{"status": "ok"}
$ curl -s http://127.0.0.1:8000/receita-por-categoria/inexistente
{"erro": "Categoria inexistente"}
$ curl -s -X POST http://127.0.0.1:8000/health
{"erro": "Método permitido: GET"}
```

