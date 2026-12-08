# Simulação de conversa com IA — Parte B — execução no Learner Lab

- **Participante:** Nicolas de Jesus Silva
- **Ferramenta no exercício:** Codex, no papel de tutor
- **Data:** 07/12/2026 (horário de Brasília)
- **Finalidade:** ensaio fictício de uma nova execução. No cenário, Nicolas implementa e valida. A tutora orienta e esclarece dúvidas.

---

<a id="turno-1"></a>

## Turno 1 — Pergunta de Nicolas (03:54)

Antes do apply, o que confiro no Learner Lab?

### Resposta da tutora

Verifique a identidade da sessão, a região e a pasta da configuração. Revise o plano antes de aprovar recursos. Ao tirar a captura, mantenha as credenciais fora da imagem.

**Decisão de Nicolas no ensaio.** Vou fazer a checagem de identidade antes de criar os recursos.

**Validação a cargo de Nicolas.** Conferir a identidade ativa, a região e os recursos enumerados no plano.

---

<a id="turno-2"></a>

## Turno 2 — Pergunta de Nicolas (04:04)

No diretório raiz aparece No configuration files. Em infra, aparece Required plugins are not installed. Que erro eu resolvo primeiro?

### Resposta da tutora

O primeiro erro é de diretório. O segundo significa que a configuração já foi encontrada, mas falta a instalação local do provider. Em aws-lab/infra, inicialize e confira a seleção que o lock registra.

**Decisão de Nicolas no ensaio.** Vou inicializar dentro de infra. Descartei atualizar o provider para resolver uma instalação local ausente.

**Validação a cargo de Nicolas.** Conferir se o provider selecionado continua em 5.31.0 antes de planejar.

---

<a id="turno-3"></a>

## Turno 3 — Pergunta de Nicolas (04:18)

Já tenho um plano. Se a Gold não aparecer no Athena, em que ordem procuro o problema?

### Resposta da tutora

Confira os objetos de entrada no S3, o estado do job, os arquivos gerados em Gold e o estado do crawler. Depois veja se o catálogo expõe as tabelas esperadas.

**Decisão de Nicolas no ensaio.** Vou conferir cada passagem e separar uma ausência de dados de uma ausência de metadados.

**Validação a cargo de Nicolas.** Associar a evidência de S3, Glue e catálogo a cada etapa.

---

<a id="turno-4"></a>

## Turno 4 — Pergunta de Nicolas (04:30)

O Athena mostra a tela Query settings. Qual print prova que a consulta realmente retornou dados?

### Resposta da tutora

A tela de configurações documenta o destino dos resultados. Para mostrar a execução, use uma captura com a consulta e as linhas retornadas, ou consulte o log salvo em `05-athena.txt` para localizar o resultado. Confira também o workgroup e o caminho S3 usados naquela execução.

**Decisão de Nicolas no ensaio.** Vou conferir o resultado retornado, além das configurações do Athena.

**Validação a cargo de Nicolas.** Localizar a consulta e seu resultado no material da execução.

---

<a id="turno-5"></a>

## Turno 5 — Pergunta de Nicolas (04:36)

Como eu explico o que o print do destroy mostra?

### Resposta da tutora

Encontre a mensagem de conclusão e a contagem de recursos removidos. Em seguida, localize no log a remoção dos objetos e do bucket e explique a ordem dessas operações.

**Decisão de Nicolas no ensaio.** Vou relacionar a conclusão do destroy à remoção dos objetos e do bucket.

**Validação a cargo de Nicolas.** Localizar a contagem final e a remoção do bucket no log.

---

<a id="turno-6"></a>

## Turno 6 — Pergunta de Nicolas (05:05)

Depois da consulta e do destroy, como organizo as evidências para a apresentação?

### Resposta da tutora

Use o índice para relacionar cada captura a uma etapa. Diferencie a tela de configuração do Athena da consulta com resultado e guarde o log do encerramento.

**Decisão de Nicolas no ensaio.** Vou apresentar uma evidência principal por etapa e mencionar a fonte quando mostrar um log.

**Validação a cargo de Nicolas.** Verificar consulta e resultado na evidência do Athena e conclusão no registro de destroy.

## Verificação prática

Consultar o [índice de evidências](../../../aws-lab/evidencias/README.md) e o [relato da execução na nuvem](../../../aws-lab/nuvem.md).
