#!/usr/bin/env bash
set -euo pipefail
bucket="${LAB_BUCKET:?Informe LAB_BUCKET}"
export AWS_DEFAULT_REGION=us-east-1 AWS_REGION=us-east-1 AWS_PAGER=""
case "${1:-}" in
  create)
    # us-east-1 pode aceitar recriação de um bucket que já pertence à conta.
    if aws s3api head-bucket --bucket "$bucket" >/dev/null 2>&1; then
      echo "O bucket $bucket já existe. Informe um nome novo." >&2
      exit 1
    fi
    aws s3api create-bucket --bucket "$bucket"
    # Buckets novos recebem os quatro bloqueios sem chamada PutPublicAccessBlock.
    if settings=$(aws s3api get-public-access-block --bucket "$bucket" --output text \
      --query 'PublicAccessBlockConfiguration.[BlockPublicAcls,IgnorePublicAcls,BlockPublicPolicy,RestrictPublicBuckets]'); then
      if [[ "$settings" != $'True\tTrue\tTrue\tTrue' ]]; then
        aws s3api delete-bucket --bucket "$bucket"
        echo "A configuração observada não bloqueia todo o acesso público." >&2
        exit 1
      fi
    else
      echo "Consulta do bloqueio indisponível. Mantidos os bloqueios padrão do S3." >&2
    fi
    ;;
  destroy)
    aws s3 rb "s3://$bucket" --force
    ;;
  *)
    echo "Uso: LAB_BUCKET=nome bash bucket.sh create|destroy" >&2
    exit 2
    ;;
esac

