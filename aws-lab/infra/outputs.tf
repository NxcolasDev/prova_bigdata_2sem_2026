output "bucket_name" {
  value = terraform_data.bucket.output
}

output "database_name" {
  value = aws_glue_catalog_database.lake.name
}

output "job_name" {
  value = aws_glue_job.etl.name
}

output "crawler_name" {
  value = aws_glue_crawler.gold.name
}

