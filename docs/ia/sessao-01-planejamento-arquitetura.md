# Simulação de conversa com IA — Planejamento e arquitetura

- **Participante:** Nicolas de Jesus Silva
- **Ferramenta no exercício:** Codex, no papel de tutor
- **Data:** 05/12/2026 (horário de Brasília)
- **Finalidade:** ensaio fictício de uma nova execução. No cenário, Nicolas implementa e valida. A tutora orienta e esclarece dúvidas.

---

<a id="turno-1"></a>

## Turno 1 — Pergunta de Nicolas (18:30)

Como eu apresento a arquitetura em `docs/planejamento.md` sem misturar os estágios locais com o que roda no Learner Lab?

### Resposta da tutora

Siga um dado da origem até o consumo. No fluxo local, mostre onde `run.sh` entra e quais arquivos você usa para conferir as saídas em `resultados/`. No fluxo AWS, siga um evento do S3 até o Glue e passe pelo catálogo antes de chegar ao Athena.

**Decisão de Nicolas no ensaio.** Vou separar o fluxo local da execução em escala no desenho.

**Validação a cargo de Nicolas.** Apontar cada entrada e saída no diagrama.

---

<a id="turno-2"></a>

## Turno 2 — Pergunta de Nicolas (18:34)

Como eu explico o diagrama se o professor apontar para a parte do Glue?

### Resposta da tutora

Diferencie o Glue Job, que transforma dados, do crawler, que cataloga os arquivos gerados. Depois aponte os dois no diagrama e explique o que acontece se o crawler ainda não rodou.

**Decisão de Nicolas no ensaio.** Vou distinguir as etapas de transformação e catalogação.

**Validação a cargo de Nicolas.** Mostrar o job e o crawler no desenho.

---

<a id="turno-3"></a>

## Turno 3 — Pergunta de Nicolas (18:43)

No meu rascunho, o crawler aparece entre raw e silver. Ele transforma dados?

### Resposta da tutora

Siga o fluxo de arquivos pelo job. Depois identifique o que o crawler entrega ao catálogo. Na arquitetura, diferencie setas de dados e de metadados.

**Decisão de Nicolas no ensaio.** Vou mover o crawler para depois da Gold e mostrar o catálogo antes do Athena.

**Validação a cargo de Nicolas.** Conferir o diagrama com o destino configurado para o crawler.

---

<a id="turno-4"></a>

## Turno 4 — Pergunta de Nicolas (19:04)

Já separei o desenho. Como encaixo a API sem apontar tudo para o Athena?

### Resposta da tutora

Abra a documentação da API e veja quais arquivos ela lê. Localize as saídas equivalentes no fluxo local e aponte a seta desses arquivos para a API.

**Decisão de Nicolas no ensaio.** Vou ligar a API às saídas locais. Retirei do rascunho a dependência do Athena para consultas da API.

**Validação a cargo de Nicolas.** Rastrear uma rota até um arquivo em resultados/.

---

<a id="turno-5"></a>

## Turno 5 — Pergunta de Nicolas (19:22)

Onde registro uma decisão que mudou durante a implementação?

### Resposta da tutora

Descreva a escolha inicial, a condição que motivou a revisão e a verificação da mudança. Use o planejamento para o fluxo e DECISOES.md para os motivos.

**Decisão de Nicolas no ensaio.** Vou guardar o motivo da mudança em vez de apagar a decisão inicial.

**Validação a cargo de Nicolas.** Conferir se uma decisão real identifica contexto, escolha e verificação.

## Verificação prática

Conferir os fluxos em [planejamento](../../planejamento.md) e [arquitetura](../../img/arquitetura.png).
