#!/usr/bin/env bash
set -euo pipefail
: "${LAB_JOB:?Informe LAB_JOB}"
: "${LAB_CRAWLER:?Informe LAB_CRAWLER}"
export AWS_DEFAULT_REGION=us-east-1 AWS_REGION=us-east-1 AWS_PAGER=""

run_id=$(aws glue start-job-run --job-name "$LAB_JOB" --query JobRunId --output text)
printf 'JobRunId %s\n' "$run_id"
while true; do
  status=$(aws glue get-job-run --job-name "$LAB_JOB" --run-id "$run_id" \
    --query JobRun.JobRunState --output text)
  printf '%s Glue %s\n' "$(date -Iseconds)" "$status"
  case "$status" in
    SUCCEEDED) break ;;
    STARTING|RUNNING|STOPPING|WAITING) sleep 15 ;;
    *) aws glue get-job-run --job-name "$LAB_JOB" --run-id "$run_id" \
         --query 'JobRun.{Estado:JobRunState,Erro:ErrorMessage}' --output json; exit 1 ;;
  esac
done
aws glue get-job-run --job-name "$LAB_JOB" --run-id "$run_id" \
  --query 'JobRun.{Estado:JobRunState,Inicio:StartedOn,Fim:CompletedOn,Segundos:ExecutionTime,DPUSeconds:DPUSeconds}' \
  --output table

before=$(aws glue get-crawler --name "$LAB_CRAWLER" \
  --query Crawler.LastCrawl.StartTime --output text)
aws glue start-crawler --name "$LAB_CRAWLER"
for (( attempt=0; attempt<120; attempt++ )); do
  IFS=$'\t' read -r state started result < <(aws glue get-crawler --name "$LAB_CRAWLER" \
    --query 'Crawler.[State,LastCrawl.StartTime,LastCrawl.Status]' --output text)
  if [[ "$state" == READY && "$started" != "$before" && "$started" != None ]]; then
    printf '%s Crawler %s\n' "$(date -Iseconds)" "$result"
    [[ "$result" == SUCCEEDED ]]
    exit
  fi
  sleep 10
done
echo "O crawler não terminou no intervalo de monitoramento." >&2
exit 1

