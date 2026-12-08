# Visualização de receita e interações

## Quais categorias concentram a receita da amostra?

![Receita por categoria na amostra](img/receita_categorias.png)

Livros lidera com R$ 885,52, ou 48,76% da receita ranqueada, seguido por eletrônicos com R$ 679,58 e moda com R$ 251,16. Barras horizontais permitem comparar valores a partir de uma origem comum e mantêm os nomes das categorias legíveis. [CSV do ranking](../resultados/amostra/top_categories.csv).

## Quais tipos de interação aparecem com maior frequência?

![Contagem de eventos por tipo na amostra](img/eventos_por_tipo.png)

Há 40 visualizações, 14 eventos de carrinho e 6 compras. Barras representam contagens de eventos independentes. Medir a progressão de um funil exigiria ligar as etapas por usuário ou sessão. [CSV de eventos](../resultados/amostra/event_counts.csv).

O [script de figuras](../scripts/gerar_figuras.py) gera os PNGs a partir das saídas da amostra. Requer Pillow e os caminhos de uma fonte regular e de sua versão em negrito.

```bash
python scripts/gerar_figuras.py --font /caminho/Regular.ttf \
  --font-bold /caminho/Bold.ttf --resultados resultados/amostra
```

