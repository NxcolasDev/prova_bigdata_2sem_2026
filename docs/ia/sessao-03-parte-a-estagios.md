# Simulação de conversa com IA — Parte A — estágios, testes e API

- **Participante:** Nicolas de Jesus Silva
- **Ferramenta no exercício:** Codex, no papel de tutor
- **Data fictícia:** 06/12/2026 (horário de Brasília)
- **Finalidade:** ensaio fictício de uma nova execução. No cenário, Nicolas implementa e valida. A tutora orienta e esclarece dúvidas.

---

<a id="turno-1"></a>

## Turno 1 — Pergunta de Nicolas (10:20)

Como eu mostro que a etapa NoSQL preserva os dados quando eu escrevo e leio de volta?

### Resposta da tutora

Compare o conjunto de registros antes e depois. Use identificadores e campos representativos em conjunto com a contagem. Se a ordem não fizer parte do contrato, normalize a ordenação para comparar o conteúdo. Procure em `tests/test_local.py` qual propriedade o teste verifica.

**Decisão de Nicolas no ensaio.** Vou incluir uma comparação dos identificadores e campos, além da contagem.

**Validação a cargo de Nicolas.** Montar dois catálogos de mesmo tamanho com um campo diferente.

---

<a id="turno-2"></a>

## Turno 2 — Pergunta de Nicolas (10:26)

E se me perguntarem como a API suporta várias consultas ao mesmo tempo?

### Resposta da tutora

Separe as duas propriedades. Explique onde a API lê os dados e como o teste envia requisições concorrentes. Uma única chamada bem-sucedida demonstra o endpoint. Para demonstrar concorrência, confira as respostas de chamadas simultâneas.

**Decisão de Nicolas no ensaio.** Vou testar consultas simultâneas e conferir as respostas.

**Validação a cargo de Nicolas.** Exercitar chamadas concorrentes e verificar as respostas.

---

<a id="turno-3"></a>

## Turno 3 — Pergunta de Nicolas (10:48)

Já olhei NoSQL e API. Como confiro wordcount e stream antes de puxar a amostra toda?

### Resposta da tutora

Escolha texto curto com uma palavra repetida e uma sequência curta de eventos. Siga as regras de normalização e ordenação no primeiro, e as emissões da agregação no segundo.

**Decisão de Nicolas no ensaio.** Vou usar entradas pequenas antes de medir os estágios em volume.

**Validação a cargo de Nicolas.** Comparar as saídas com o contrato de cada estágio.

---

<a id="turno-4"></a>

## Turno 4 — Pergunta de Nicolas (11:20)

No RDD e no Spark SQL, onde mostro que usei paradigmas diferentes?

### Resposta da tutora

No RDD, aponte a chave que a transformação emite e a operação de redução. Em SQL, siga o filtro, a junção e o agrupamento do DataFrame.

**Decisão de Nicolas no ensaio.** Vou acompanhar uma chave em cada estágio para explicar os efeitos das operações.

**Validação a cargo de Nicolas.** Rastrear uma compra pelo filtro e pela junção com o catálogo.

---

<a id="turno-5"></a>

## Turno 5 — Pergunta de Nicolas (12:11)

No ML minha acurácia parece boa. No NLP algumas notas discordam do sentimento. O que olho agora?

### Resposta da tutora

Compare a acurácia ao baseline e veja se uma variável entrega o rótulo. Para o NLP, leia uma avaliação em que nota e sentimento discordam e investigue a interpretação do texto.

**Decisão de Nicolas no ensaio.** Vou comparar com o baseline e discutir um caso de desacordo. Descartei a acurácia como avaliação única.

**Validação a cargo de Nicolas.** Explicar um risco de vazamento e uma limitação do método de sentimento.

---

<a id="turno-6"></a>

## Turno 6 — Pergunta de Nicolas (14:35)

Terminei as partes separadas. Como confiro DW, viz e pipeline?

### Resposta da tutora

No DW, identifique o grão. Em viz, compare um ponto do gráfico com o dado que o produz. No pipeline, acompanhe uma saída intermediária até o resultado final.

**Decisão de Nicolas no ensaio.** Mantive verificações por etapa e separei uma execução integrada. Descartei validar tudo pela aparência do gráfico.

**Validação a cargo de Nicolas.** Rastrear uma linha de entrada até uma agregação usada no resultado.

## Verificação prática

Relacionar a descrição da [API](../../api.md) aos testes da Parte A.
