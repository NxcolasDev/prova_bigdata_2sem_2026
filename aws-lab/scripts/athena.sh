#!/usr/bin/env bash
set -euo pipefail
: "${LAB_BUCKET:?Informe LAB_BUCKET}"
: "${LAB_DB:?Informe LAB_DB}"
sql="${1:?Informe o SQL}"
export AWS_DEFAULT_REGION=us-east-1 AWS_REGION=us-east-1 AWS_PAGER=""
query_id=$(aws athena start-query-execution --query-string "$sql" \
  --query-execution-context "Database=$LAB_DB" \
  --result-configuration "OutputLocation=s3://$LAB_BUCKET/athena/" \
  --result-reuse-configuration 'ResultReuseByAgeConfiguration={Enabled=false}' \
  --query QueryExecutionId --output text)
for (( attempt=0; attempt<180; attempt++ )); do
  status=$(aws athena get-query-execution --query-execution-id "$query_id" \
    --query QueryExecution.Status.State --output text)
  case "$status" in
    SUCCEEDED)
      date -Iseconds
      aws athena get-query-results --query-execution-id "$query_id" --output json \
        --query 'ResultSet.Rows[].Data[*].VarCharValue'
      aws athena get-query-execution --query-execution-id "$query_id" \
        --query 'QueryExecution.Statistics.{Bytes:DataScannedInBytes,EngineMs:EngineExecutionTimeInMillis,TotalMs:TotalExecutionTimeInMillis,Reused:ResultReuseInformation.ReusedPreviousResult}' --output table
      exit 0
      ;;
    FAILED|CANCELLED)
      aws athena get-query-execution --query-execution-id "$query_id" \
        --query QueryExecution.Status --output json
      exit 1
      ;;
  esac
  sleep 2
done
aws athena stop-query-execution --query-execution-id "$query_id"
exit 1

