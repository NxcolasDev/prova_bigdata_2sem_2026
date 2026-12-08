# Registro de uso de IA — MercadoFacil

**Participante** Nicolas de Jesus Silva

**RA** 6325171

Registro das interações conforme relato do participante, sem conferência independente das falas e horários com o histórico original. O papel da IA descrito neste material é de tutoria.

## Orientações organizadas por sessão

### Sessão 01 — Planejamento e arquitetura

**Data de referência** 05/12/2026, horário de Brasília (UTC−03:00).

**Ferramenta** Codex — ChatGPT 6.2 Medium, como tutora (modelo informado pelo participante).

#### 18:30 — [Turno 1](ia/sessao-01-planejamento-arquitetura.md#turno-1)

- **Pergunta de Nicolas** Como eu apresento a arquitetura em `docs/planejamento.md` sem misturar os estágios locais com o que roda no Learner Lab?
- **Resumo da orientação** Siga um dado da origem até o consumo. No fluxo local, mostre onde `run.sh` entra e quais arquivos você usa para conferir as saídas em `resultados/`.
- **Encaminhamento previsto** Vou separar o fluxo local da execução em escala no desenho.
- **Validação proposta** Apontar cada entrada e saída no diagrama.

#### 18:34 — [Turno 2](ia/sessao-01-planejamento-arquitetura.md#turno-2)


- **Pergunta de Nicolas** Como eu explico o diagrama se o professor apontar para a parte do Glue?
- **Resumo da orientação** Diferencie o Glue Job, que transforma dados, do crawler, que cataloga os arquivos gerados. Depois aponte os dois no diagrama e explique o que acontece se o crawler ainda não rodou.
- **Encaminhamento previsto** Vou distinguir as etapas de transformação e catalogação.
- **Validação proposta** Mostrar o job e o crawler no desenho.

#### 18:43 — [Turno 3](ia/sessao-01-planejamento-arquitetura.md#turno-3)


- **Pergunta de Nicolas** No meu rascunho, o crawler aparece entre raw e silver. Ele transforma dados?
- **Resumo da orientação** Siga o fluxo de arquivos pelo job. Depois identifique o que o crawler entrega ao catálogo.
- **Encaminhamento previsto** Vou mover o crawler para depois da Gold e mostrar o catálogo antes do Athena.
- **Validação proposta** Conferir o diagrama com o destino configurado para o crawler.

#### 19:04 — [Turno 4](ia/sessao-01-planejamento-arquitetura.md#turno-4)


- **Pergunta de Nicolas** Já separei o desenho. Como encaixo a API sem apontar tudo para o Athena?
- **Resumo da orientação** Abra a documentação da API e veja quais arquivos ela lê. Localize as saídas equivalentes no fluxo local e aponte a seta desses arquivos para a API.
- **Encaminhamento previsto** Vou ligar a API às saídas locais. Retirei do rascunho a dependência do Athena para consultas da API.
- **Validação proposta** Rastrear uma rota até um arquivo em resultados/.

#### 19:22 — [Turno 5](ia/sessao-01-planejamento-arquitetura.md#turno-5)


- **Pergunta de Nicolas** Onde registro uma decisão que mudou durante a implementação?
- **Resumo da orientação** Descreva a escolha inicial, a condição que motivou a revisão e a verificação da mudança. Use o planejamento para o fluxo e DECISOES.md para os motivos.
- **Encaminhamento previsto** Vou guardar o motivo da mudança em vez de apagar a decisão inicial.
- **Validação proposta** Conferir se uma decisão real identifica contexto, escolha e verificação.

### Sessão 02 — Ambiente Docker e CLI

**Data de referência** 05/12/2026, horário de Brasília (UTC−03:00).

**Ferramenta** Codex — ChatGPT 6.2 Medium, como tutora (modelo informado pelo participante).

#### 19:10 — [Turno 1](ia/sessao-02-ambiente-docker.md#turno-1)

- **Pergunta de Nicolas** O projeto usa Docker e `run.sh`. Como eu explico a diferença entre preparar a imagem e executar um estágio offline?
- **Resumo da orientação** No build, a imagem recebe o ambiente e as dependências. Na execução, o contêiner usa o ambiente já preparado.
- **Encaminhamento previsto** Vou separar o build da execução sem rede.
- **Validação proposta** Conferir um resultado com a rede do contêiner desabilitada.

#### 19:15 — [Turno 2](ia/sessao-02-ambiente-docker.md#turno-2)

- **Pergunta de Nicolas** Se eu chamar um estágio pelo terminal, onde eu acompanho os argumentos até o código Python?
- **Resumo da orientação** Comece pelo `run.sh` e siga a chamada até `mercadofacil/cli.py`. Escolha um estágio e mostre onde seus argumentos entram e onde a saída é definida.
- **Encaminhamento previsto** Vou rastrear a chamada da CLI antes de escrever minha explicação.
- **Validação proposta** Seguir um argumento do script até a CLI.

#### 19:35 — [Turno 3](ia/sessao-02-ambiente-docker.md#turno-3)

- **Pergunta de Nicolas** Já defini a CLI. Posso atualizar o requirements para resolver uma dependência?
- **Resumo da orientação** Compare os pins oficiais com o ambiente. Se houver uma dependência extra, identifique o estágio que precisa dela e como ela entra na imagem.
- **Encaminhamento previsto** Vou preservar o manifesto e revisar a dependência extra no Dockerfile.
- **Validação proposta** Comparar Dockerfile e requirements.txt com as versões do guia.

#### 20:08 — [Turno 4](ia/sessao-02-ambiente-docker.md#turno-4)

- **Pergunta de Nicolas** Um comando que copiei pro WSL deu command not found. Como vejo se é problema do projeto?
- **Resumo da orientação** Identifique o terminal pelo prompt. Get-Content pertence ao PowerShell.
- **Encaminhamento previsto** Separei os comandos por terminal. Descartei repetir o mesmo bloco nas duas janelas.
- **Validação proposta** Ler o mesmo arquivo nos dois ambientes usando os comandos correspondentes.

#### 20:32 — [Turno 5](ia/sessao-02-ambiente-docker.md#turno-5)

- **Pergunta de Nicolas** Consegui chamar um estágio. Como exercito os erros antes de ligar o pipeline inteiro?
- **Resumo da orientação** Use casos pequenos para argumentação incompleta, caminho inexistente e tipo de entrada incorreto. Confira a mensagem, o retorno do processo e se apareceu saída indevida.
- **Encaminhamento previsto** Vou verificar a CLI primeiro e deixar a execução integrada para a etapa seguinte.
- **Validação proposta** Rodar um caso válido e um inválido e comparar os retornos.

### Sessão 03 — Parte A — estágios, testes e API

**Data de referência** 06/12/2026, horário de Brasília (UTC−03:00).

**Ferramenta** Codex — ChatGPT 6.2 Medium, como tutora (modelo informado pelo participante).

#### 10:20 — [Turno 1](ia/sessao-03-parte-a-estagios.md#turno-1)

- **Pergunta de Nicolas** Como eu mostro que a etapa NoSQL preserva os dados quando eu escrevo e leio de volta?
- **Resumo da orientação** Compare o conjunto de registros antes e depois. Use identificadores e campos representativos em conjunto com a contagem.
- **Encaminhamento previsto** Vou incluir uma comparação dos identificadores e campos, além da contagem.
- **Validação proposta** Montar dois catálogos de mesmo tamanho com um campo diferente.

#### 10:26 — [Turno 2](ia/sessao-03-parte-a-estagios.md#turno-2)

- **Pergunta de Nicolas** E se me perguntarem como a API suporta várias consultas ao mesmo tempo?
- **Resumo da orientação** Separe as duas propriedades. Explique onde a API lê os dados e como o teste envia requisições concorrentes.
- **Encaminhamento previsto** Vou testar consultas simultâneas e conferir as respostas.
- **Validação proposta** Exercitar chamadas concorrentes e verificar as respostas.

#### 10:48 — [Turno 3](ia/sessao-03-parte-a-estagios.md#turno-3)

- **Pergunta de Nicolas** Já olhei NoSQL e API. Como confiro wordcount e stream antes de puxar a amostra toda?
- **Resumo da orientação** Escolha texto curto com uma palavra repetida e uma sequência curta de eventos. Siga as regras de normalização e ordenação no primeiro, e as emissões da agregação no segundo.
- **Encaminhamento previsto** Vou usar entradas pequenas antes de medir os estágios em volume.
- **Validação proposta** Comparar as saídas com o contrato de cada estágio.

#### 11:20 — [Turno 4](ia/sessao-03-parte-a-estagios.md#turno-4)

- **Pergunta de Nicolas** No RDD e no Spark SQL, onde mostro que usei paradigmas diferentes?
- **Resumo da orientação** No RDD, aponte a chave que a transformação emite e a operação de redução. Em SQL, siga o filtro, a junção e o agrupamento do DataFrame.
- **Encaminhamento previsto** Vou acompanhar uma chave em cada estágio para explicar os efeitos das operações.
- **Validação proposta** Rastrear uma compra pelo filtro e pela junção com o catálogo.

#### 12:11 — [Turno 5](ia/sessao-03-parte-a-estagios.md#turno-5)

- **Pergunta de Nicolas** No ML minha acurácia parece boa. No NLP algumas notas discordam do sentimento. O que olho agora?
- **Resumo da orientação** Compare a acurácia ao baseline e veja se uma variável entrega o rótulo. Para o NLP, leia uma avaliação em que nota e sentimento discordam e investigue a interpretação do texto.
- **Encaminhamento previsto** Vou comparar com o baseline e discutir um caso de desacordo. Descartei a acurácia como avaliação única.
- **Validação proposta** Explicar um risco de vazamento e uma limitação do método de sentimento.

#### 14:35 — [Turno 6](ia/sessao-03-parte-a-estagios.md#turno-6)

- **Pergunta de Nicolas** Terminei as partes separadas. Como confiro DW, viz e pipeline?
- **Resumo da orientação** No DW, identifique o grão. Em viz, compare um ponto do gráfico com o dado que o produz.
- **Encaminhamento previsto** Mantive verificações por etapa e separei uma execução integrada. Descartei validar tudo pela aparência do gráfico.
- **Validação proposta** Rastrear uma linha de entrada até uma agregação usada no resultado.

### Sessão 04 — Parte B — Terraform e ETL local

**Data de referência** 06/12/2026, horário de Brasília (UTC−03:00).

**Ferramenta** Codex — ChatGPT 6.2 Medium, como tutora (modelo informado pelo participante).

#### 15:40 — [Turno 1](ia/sessao-04-parte-b-base-local.md#turno-1)

- **Pergunta de Nicolas** O que eu consigo conferir no Terraform antes de abrir uma sessão do Learner Lab?
- **Resumo da orientação** Na pasta `aws-lab/infra`, a inicialização prepara o provider fixado no projeto. A validação checa a configuração.
- **Encaminhamento previsto** Vou organizar a validação em um momento local e outro autenticado.
- **Validação proposta** Verificar a configuração local e revisar o plano no Lab.

#### 15:47 — [Turno 2](ia/sessao-04-parte-b-base-local.md#turno-2)

- **Pergunta de Nicolas** Como eu confiro se o mesmo ETL encaminha um registro ruim para a quarentena em modo local?
- **Resumo da orientação** Escolha uma regra documentada para a camada Silver. Siga um registro válido e outro que infringe a regra pelo código em `aws-lab/job/etl.py`.
- **Encaminhamento previsto** Vou isolar um caso inválido e conferir a quarentena.
- **Validação proposta** Seguir um evento válido e outro inválido pelo job.

#### 16:09 — [Turno 3](ia/sessao-04-parte-b-base-local.md#turno-3)

- **Pergunta de Nicolas** A validação do Terraform passou. Isso significa que a LabRole vai funcionar?
- **Resumo da orientação** A validação verifica a consistência da configuração. Para conferir a role e o acesso no Lab, examine o plano autenticado e os recursos que recebem o ARN.
- **Encaminhamento previsto** Vou separar formatação e validação local das permissões usadas na nuvem.
- **Validação proposta** Conferir versions.tf e encontrar a referência à LabRole em main.tf.

#### 16:43 — [Turno 4](ia/sessao-04-parte-b-base-local.md#turno-4)

- **Pergunta de Nicolas** Depois do primeiro erro tratado, escrevi a deduplicação. Como testo qual evento fica?
- **Resumo da orientação** Use duas linhas válidas com o mesmo event_id e instantes diferentes. Observe a ordenação da janela e procure a linha descartada na quarentena com seu motivo.
- **Encaminhamento previsto** Vou testar duplicidade à parte. Um JSON malformado seguiria outra regra e confundiria o diagnóstico.
- **Validação proposta** Comparar as linhas persistidas em Silver e quarentena.

#### 17:12 — [Turno 5](ia/sessao-04-parte-b-base-local.md#turno-5)

- **Pergunta de Nicolas** Minhas duas tabelas Gold saíram. Como explico o grão de cada uma?
- **Resumo da orientação** Veja quais colunas entram em cada agrupamento. A receita começa nas compras e passa pelo catálogo.
- **Encaminhamento previsto** Vou descrever cada grão a partir das colunas do agrupamento.
- **Validação proposta** Conferir os esquemas dos Parquets com os agrupamentos no job.

### Sessão 05 — Parte B — execução no Learner Lab

**Data de referência** 07/12/2026, horário de Brasília (UTC−03:00).

**Ferramenta** Codex — ChatGPT 6.2 Medium, como tutora (modelo informado pelo participante).

#### 03:54 — [Turno 1](ia/sessao-05-parte-b-aws-lab.md#turno-1)

- **Pergunta de Nicolas** Antes do apply, o que confiro no Learner Lab?
- **Resumo da orientação** Verifique a identidade da sessão, a região e a pasta da configuração. Revise o plano antes de aprovar recursos.
- **Encaminhamento previsto** Vou fazer a checagem de identidade antes de criar os recursos.
- **Validação proposta** Conferir a identidade ativa, a região e os recursos enumerados no plano.

#### 04:04 — [Turno 2](ia/sessao-05-parte-b-aws-lab.md#turno-2)

- **Pergunta de Nicolas** No diretório raiz aparece No configuration files. Em infra, aparece Required plugins are not installed. Que erro eu resolvo primeiro?
- **Resumo da orientação** O primeiro erro é de diretório. O segundo significa que a configuração já foi encontrada, mas falta a instalação local do provider.
- **Encaminhamento previsto** Vou inicializar dentro de infra. Descartei atualizar o provider para resolver uma instalação local ausente.
- **Validação proposta** Conferir se o provider selecionado continua em 5.31.0 antes de planejar.

#### 04:18 — [Turno 3](ia/sessao-05-parte-b-aws-lab.md#turno-3)

- **Pergunta de Nicolas** Já tenho um plano. Se a Gold não aparecer no Athena, em que ordem procuro o problema?
- **Resumo da orientação** Confira os objetos de entrada no S3, o estado do job, os arquivos gerados em Gold e o estado do crawler. Depois veja se o catálogo expõe as tabelas esperadas.
- **Encaminhamento previsto** Vou conferir cada passagem e separar uma ausência de dados de uma ausência de metadados.
- **Validação proposta** Associar a evidência de S3, Glue e catálogo a cada etapa.

#### 04:30 — [Turno 4](ia/sessao-05-parte-b-aws-lab.md#turno-4)

- **Pergunta de Nicolas** O Athena mostra a tela Query settings. Qual print prova que a consulta realmente retornou dados?
- **Resumo da orientação** A tela de configurações documenta o destino dos resultados. Para mostrar a execução, use uma captura com a consulta e as linhas retornadas, ou consulte o log salvo em `05-athena.txt` para localizar o resultado.
- **Encaminhamento previsto** Vou conferir o resultado retornado, além das configurações do Athena.
- **Validação proposta** Localizar a consulta e seu resultado no material da execução.

#### 04:36 — [Turno 5](ia/sessao-05-parte-b-aws-lab.md#turno-5)

- **Pergunta de Nicolas** Como eu explico o que o print do destroy mostra?
- **Resumo da orientação** Encontre a mensagem de conclusão e a contagem de recursos removidos. Em seguida, localize no log a remoção dos objetos e do bucket e explique a ordem dessas operações.
- **Encaminhamento previsto** Vou relacionar a conclusão do destroy à remoção dos objetos e do bucket.
- **Validação proposta** Localizar a contagem final e a remoção do bucket no log.

#### 05:05 — [Turno 6](ia/sessao-05-parte-b-aws-lab.md#turno-6)

- **Pergunta de Nicolas** Depois da consulta e do destroy, como organizo as evidências para a apresentação?
- **Resumo da orientação** Use o índice para relacionar cada captura a uma etapa. Diferencie a tela de configuração do Athena da consulta com resultado e guarde o log do encerramento.
- **Encaminhamento previsto** Vou apresentar uma evidência principal por etapa e mencionar a fonte quando mostrar um log.
- **Validação proposta** Verificar consulta e resultado na evidência do Athena e conclusão no registro de destroy.

### Sessão 06 — Parte C — análise, modelo dimensional e visualização

**Data de referência** 07/12/2026, horário de Brasília (UTC−03:00).

**Ferramenta** Codex — ChatGPT 6.2 Medium, como tutora (modelo informado pelo participante).

#### 06:20 — [Turno 1](ia/sessao-06-parte-c-documentacao.md#turno-1)

- **Pergunta de Nicolas** O que eu digo se me perguntarem qual é o grão da tabela fato?
- **Resumo da orientação** Encontre no modelo o que cada linha representa e diga isso antes de listar as dimensões. Depois escolha uma consulta de exemplo e explique quais colunas servem para filtrar, agrupar e calcular.
- **Encaminhamento previsto** Vou explicar o grão com base nas chaves e na consulta.
- **Validação proposta** Relacionar o grão ao DDL do modelo.

#### 06:28 — [Turno 2](ia/sessao-06-parte-c-documentacao.md#turno-2)

- **Pergunta de Nicolas** Como evitar que a análise de partições do Athena prometa uma melhora que o teste não demonstrou?
- **Resumo da orientação** Compare separadamente bytes lidos e tempo de execução. Explique o filtro usado e a relação com a partição.
- **Encaminhamento previsto** Vou interpretar bytes lidos e latência como medidas distintas.
- **Validação proposta** Comparar as duas métricas usando o registro das consultas.

#### 06:42 — [Turno 3](ia/sessao-06-parte-c-documentacao.md#turno-3)

- **Pergunta de Nicolas** Já tenho a revisão da análise. Como calculo HDFS sem confundir quantidade de blocos e espaço replicado?
- **Resumo da orientação** Use o tamanho em bytes e arredonde para cima para contar blocos. O último pode ser parcial.
- **Encaminhamento previsto** Separei a contagem de blocos da estimativa de bytes replicados. Descartei assumir que todos os blocos estão cheios.
- **Validação proposta** Recalcular o exemplo com os tamanhos do documento de fundamentos.

#### 07:06 — [Turno 4](ia/sessao-06-parte-c-documentacao.md#turno-4)

- **Pergunta de Nicolas** Revisei o modelo e o gráfico. Como eu mostro que a escolha de grão tem consequência na análise?
- **Resumo da orientação** Pegue uma consulta e rastreie suas dimensões até o fato. Observe se uma junção multiplica linhas e se a medida continua fazendo sentido naquele nível.
- **Encaminhamento previsto** Vou justificar o grão com uma consulta do esquema e conferir os totais.
- **Validação proposta** Comparar o DDL, a explicação do modelo e a consulta ilustrativa.

#### 07:28 — [Turno 5](ia/sessao-06-parte-c-documentacao.md#turno-5)

- **Pergunta de Nicolas** Falta organizar o uso de IA e treinar a fala. O que anoto quando eu pedir uma revisão?
- **Resumo da orientação** Registre data, ferramenta e modelo, etapa, pergunta literal, resposta resumida, o que aproveitou ou descartou com o motivo e como validou. Na fala, mostre o trecho que você revisou e como verificou sua alteração.
- **Encaminhamento previsto** Vou preencher uma entrada por interação e puxar os dados da conversa correspondente.
- **Validação proposta** Conferir a referência da conversa e o registro da validação realizada.

## Reflexão final — exemplo

A tutoria me ajudou a escolher testes pequenos, entender mensagens do Terraform e preparar a explicação do pipeline. No exercício, revisei a ideia de usar uma contagem para validar o catálogo ou uma tela de configurações para comprovar a consulta no Athena. Passei a buscar a saída ligada diretamente a cada requisito. Em uma nova execução, vou registrar quais orientações precisei corrigir depois dos testes e como descobri o erro.
