# Simulação de conversa com IA — Ambiente Docker e CLI

- **Participante:** Nicolas de Jesus Silva
- **Ferramenta no exercício:** Codex, no papel de tutor
- **Data:** 05/12/2026 (horário de Brasília)
- **Finalidade:** ensaio fictício de uma nova execução. No cenário, Nicolas implementa e valida. A tutora orienta e esclarece dúvidas.

---

<a id="turno-1"></a>

## Turno 1 — Pergunta de Nicolas (19:10)

O projeto usa Docker e `run.sh`. Como eu explico a diferença entre preparar a imagem e executar um estágio offline?

### Resposta da tutora

No build, a imagem recebe o ambiente e as dependências. Na execução, o contêiner usa o ambiente já preparado. Abra o `Dockerfile`, identifique onde o `requirements.txt` é usado e confira no guia como o contêiner roda com a rede desabilitada.

**Decisão de Nicolas no ensaio.** Vou separar o build da execução sem rede.

**Validação a cargo de Nicolas.** Conferir um resultado com a rede do contêiner desabilitada.

---

<a id="turno-2"></a>

## Turno 2 — Pergunta de Nicolas (19:15)

Se eu chamar um estágio pelo terminal, onde eu acompanho os argumentos até o código Python?

### Resposta da tutora

Comece pelo `run.sh` e siga a chamada até `mercadofacil/cli.py`. Escolha um estágio e mostre onde seus argumentos entram e onde a saída é definida.

**Decisão de Nicolas no ensaio.** Vou rastrear a chamada da CLI antes de escrever minha explicação.

**Validação a cargo de Nicolas.** Seguir um argumento do script até a CLI.

---

<a id="turno-3"></a>

## Turno 3 — Pergunta de Nicolas (19:35)

Já defini a CLI. Posso atualizar o requirements para resolver uma dependência?

### Resposta da tutora

Compare os pins oficiais com o ambiente. Se houver uma dependência extra, identifique o estágio que precisa dela e como ela entra na imagem.

**Decisão de Nicolas no ensaio.** Vou preservar o manifesto e revisar a dependência extra no Dockerfile.

**Validação a cargo de Nicolas.** Comparar Dockerfile e requirements.txt com as versões do guia.

---

<a id="turno-4"></a>

## Turno 4 — Pergunta de Nicolas (20:08)

Um comando que copiei pro WSL deu command not found. Como vejo se é problema do projeto?

### Resposta da tutora

Identifique o terminal pelo prompt. Get-Content pertence ao PowerShell. No Bash, veja o equivalente em cat. Confira também a sintaxe da atribuição de variáveis.

**Decisão de Nicolas no ensaio.** Separei os comandos por terminal. Descartei repetir o mesmo bloco nas duas janelas.

**Validação a cargo de Nicolas.** Ler o mesmo arquivo nos dois ambientes usando os comandos correspondentes.

---

<a id="turno-5"></a>

## Turno 5 — Pergunta de Nicolas (20:32)

Consegui chamar um estágio. Como exercito os erros antes de ligar o pipeline inteiro?

### Resposta da tutora

Use casos pequenos para argumentação incompleta, caminho inexistente e tipo de entrada incorreto. Confira a mensagem, o retorno do processo e se apareceu saída indevida.

**Decisão de Nicolas no ensaio.** Vou verificar a CLI primeiro e deixar a execução integrada para a etapa seguinte.

**Validação a cargo de Nicolas.** Rodar um caso válido e um inválido e comparar os retornos.

## Verificação prática

Seguir o passo a passo de [execução local](../../EXECUCAO_LOCAL.md).
