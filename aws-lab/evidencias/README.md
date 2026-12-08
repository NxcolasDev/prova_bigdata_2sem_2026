# Evidências do Learner Lab

Os cinco PNGs selecionados são capturas de tela do terminal exibindo os registros mascarados da primeira execução, em 07/12/2026 no Learner Lab, região `us-east-1`. Os TXT preservam os registros dessa mesma execução. [Procedimento e resultados](../nuvem.md).

| Item | Captura | Registro |
|---|---|---|
| 1. Identidade STS da sessão `voclabs` | [01-identidade.png](01-identidade.png) | [TXT](01-identidade.txt) |
| 2. Terraform apply com cinco recursos | [02-apply.png](02-apply.png) | [TXT](02-apply.txt) |
| 3. Arquivos do lote em escala no S3, com 806.845.253 bytes | [03-s3.png](03-s3.png) | [TXT](03-s3.txt) |
| 4. Job Glue e crawler em `SUCCEEDED` | [04-glue.png](04-glue.png) | [TXT](04-glue.txt) |
| 5. Athena sobre a gold | [Captura do registro salvo da execução](05-athena.png) | [Consulta e resultados no TXT](05-athena.txt) |
| 6. Terraform destroy com cinco recursos removidos | [06-destroy.png](06-destroy.png) | [TXT](06-destroy.txt) |

As medições por organização física estão em [athena-comparacao.txt](athena-comparacao.txt). Os originais da segunda execução permanecem em `.local/evidencias-outra-execucao/` e `.local/evidencias-originais-revisao/`. [Roteiro de capturas](../../docs/GUIA_EVIDENCIAS.md).