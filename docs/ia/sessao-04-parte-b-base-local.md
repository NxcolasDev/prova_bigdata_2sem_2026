# Simulação de conversa com IA — Parte B — Terraform e ETL local

- **Participante:** Nicolas de Jesus Silva
- **Ferramenta no exercício:** Codex, no papel de tutor
- **Data:** 06/12/2026 (horário de Brasília)
- **Finalidade:** ensaio fictício de uma nova execução. No cenário, Nicolas implementa e valida. A tutora orienta e esclarece dúvidas.

---

<a id="turno-1"></a>

## Turno 1 — Pergunta de Nicolas (15:40)

O que eu consigo conferir no Terraform antes de abrir uma sessão do Learner Lab?

### Resposta da tutora

Na pasta `aws-lab/infra`, a inicialização prepara o provider fixado no projeto. A validação checa a configuração. Para explicar o que realmente vai mudar na AWS, você precisa de um plano autenticado. Localize `var.lab_role_arn` e veja onde a infraestrutura referencia a LabRole existente.

**Decisão de Nicolas no ensaio.** Vou organizar a validação em um momento local e outro autenticado.

**Validação a cargo de Nicolas.** Verificar a configuração local e revisar o plano no Lab.

---

<a id="turno-2"></a>

## Turno 2 — Pergunta de Nicolas (15:47)

Como eu confiro se o mesmo ETL encaminha um registro ruim para a quarentena em modo local?

### Resposta da tutora

Escolha uma regra documentada para a camada Silver. Siga um registro válido e outro que infringe a regra pelo código em `aws-lab/job/etl.py`. Verifique onde o segundo registro recebe o motivo e onde é gravado.

**Decisão de Nicolas no ensaio.** Vou isolar um caso inválido e conferir a quarentena.

**Validação a cargo de Nicolas.** Seguir um evento válido e outro inválido pelo job.

---

<a id="turno-3"></a>

## Turno 3 — Pergunta de Nicolas (16:09)

A validação do Terraform passou. Isso significa que a LabRole vai funcionar?

### Resposta da tutora

A validação verifica a consistência da configuração. Para conferir a role e o acesso no Lab, examine o plano autenticado e os recursos que recebem o ARN.

**Decisão de Nicolas no ensaio.** Vou separar formatação e validação local das permissões usadas na nuvem.

**Validação a cargo de Nicolas.** Conferir versions.tf e encontrar a referência à LabRole em main.tf.

---

<a id="turno-4"></a>

## Turno 4 — Pergunta de Nicolas (16:43)

Depois do primeiro erro tratado, escrevi a deduplicação. Como testo qual evento fica?

### Resposta da tutora

Use duas linhas válidas com o mesmo event_id e instantes diferentes. Observe a ordenação da janela e procure a linha descartada na quarentena com seu motivo.

**Decisão de Nicolas no ensaio.** Vou testar duplicidade à parte. Um JSON malformado seguiria outra regra e confundiria o diagnóstico.

**Validação a cargo de Nicolas.** Comparar as linhas persistidas em Silver e quarentena.

---

<a id="turno-5"></a>

## Turno 5 — Pergunta de Nicolas (17:12)

Minhas duas tabelas Gold saíram. Como explico o grão de cada uma?

### Resposta da tutora

Veja quais colunas entram em cada agrupamento. A receita começa nas compras e passa pelo catálogo. A contagem diária usa data e tipo de evento.

**Decisão de Nicolas no ensaio.** Vou descrever cada grão a partir das colunas do agrupamento.

**Validação a cargo de Nicolas.** Conferir os esquemas dos Parquets com os agrupamentos no job.

## Verificação prática

Comparar as [regras da camada Silver](../../../aws-lab/REGRAS_SILVER.md) com o código do job.
