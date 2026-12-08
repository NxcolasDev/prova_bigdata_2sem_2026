# Execução local por fases

## 1. Planejamento e ambiente

A arquitetura e os critérios estão em [planejamento.md](planejamento.md). O diretório contém a amostra original, o [manifesto de versões](../requirements.txt) e o [gerador oficial](../gerar_dados.py) recuperados da cópia de origem.

```bash
docker build -t mercadofacil-prova:local .
docker run --rm --network none --hostname localhost \
  mercadofacil-prova:local python -m unittest discover -s tests -v
```

Para verificar a amostra original sem escrever em `data/amostra`, gere uma cópia temporária e compare os bytes.

```bash
docker run --rm --network none mercadofacil-prova:local bash -ec '
  python gerar_dados.py --modo amostra --seed 42 --saida /tmp/amostra
  for file in /tmp/amostra/*; do cmp "$file" "data/amostra/${file##*/}"; done
'
```

## 2. Estágios e API

Gere os arquivos em `resultados/amostra` e suba o serviço HTTP. Os exemplos abaixo usam Bash. Em PowerShell, substitua `$(pwd)` por `${PWD}` no parâmetro de montagem.

```bash
mkdir -p resultados
docker run --rm --network none --hostname localhost -v "$(pwd)/resultados:/resultados" \
  mercadofacil-prova:local bash scripts/executar_amostra.sh /resultados/amostra

docker run --rm -p 127.0.0.1:8000:8000 -v "$(pwd)/resultados:/resultados:ro" \
  mercadofacil-prova:local ./run.sh api --input /resultados/amostra

curl -s http://127.0.0.1:8000/health
```

## 3. ETL e infraestrutura

A verificação inclui um teste de quarentena, uma execução com a amostra e um ensaio sintético em escala. Os comandos do ETL e do Terraform estão em [nuvem.md](../aws-lab/nuvem.md).

```bash
docker run --rm --network none --hostname localhost \
  mercadofacil-prova:local python tests/verificar_etl.py
```

## 4. Análise e documentação

Veja [a análise](analise.md), [os gráficos](visualizacao.md), [o modelo dimensional](modelo-dimensional.md) e [o registro de decisões](DECISOES.md). O pacote fica na pasta local. A etapa remota, quando executada no Learner Lab, usa as instruções e o roteiro de evidências em [nuvem.md](../aws-lab/nuvem.md).

## Verificações realizadas

| Item | Resultado |
|---|---|
| Ambiente | Docker com Python 3.10.22 e JDK 17.0.21.1. O teste das dependências passou com o manifesto oficial, incluindo PySpark 3.5.1 e PyArrow 15.0.2. |
| Estágios | Os 11 pontos de entrada foram exercitados no container sem rede. Quatro testes automatizados passaram, incluindo caminhos com espaços e requisições concorrentes à API. |
| Amostra | Os sete arquivos de dados foram reproduzidos byte a byte pelo gerador oficial. A amostra tem 60 eventos, 6 compras e R$ 1.816,26 em receita. Livros lidera com R$ 885,52. |
| ETL | Amostra e conjuntos oficiais de 100.000 e 5.000.000 eventos. O lote maior concluiu o ETL em 142,27 s. O teste específico da quarentena cobriu oito rejeições. |
| Terraform | `fmt -check`, `validate` e `plan` offline concluídos. O plano local previu cinco recursos e usou um override temporário com credenciais fictícias, removido após a verificação. |
| Modelo dimensional | DDL e consulta executados em PostgreSQL 16 com esquema vazio para verificar sintaxe e referências. |

Os [resultados da amostra](../resultados/amostra/pipeline_summary.json), os [Parquets do ensaio oficial de 100.000 eventos](../resultados/oficial/lake-100k/) e as [medições do ensaio oficial de 5 milhões de eventos](../resultados/oficial/medicoes-5m.txt) acompanham o projeto. As medições preliminares do gerador alternativo permanecem em `resultados/escala`. A sessão do Learner Lab concluiu os dois lotes e o destroy. Os registros mascarados e a comparação Athena estão no [índice de evidências](../aws-lab/evidencias/README.md).

