resource "terraform_data" "bucket" {
  input            = var.bucket_name
  triggers_replace = var.bucket_name

  provisioner "local-exec" {
    command     = "bash ../scripts/bucket.sh create"
    working_dir = path.module
    environment = {
      LAB_BUCKET = self.input
    }
  }

  provisioner "local-exec" {
    when        = destroy
    command     = "bash ../scripts/bucket.sh destroy"
    working_dir = path.module
    environment = {
      LAB_BUCKET = self.input
    }
  }
}

resource "aws_s3_object" "etl" {
  bucket      = terraform_data.bucket.output
  key         = "scripts/etl.py"
  source      = "${path.module}/../job/etl.py"
  source_hash = filemd5("${path.module}/../job/etl.py")
}

resource "aws_glue_catalog_database" "lake" {
  name = "${replace(var.bucket_name, "-", "_")}_gold"
}

resource "aws_glue_job" "etl" {
  name              = "${var.bucket_name}-etl"
  role_arn          = var.lab_role_arn
  glue_version      = "4.0"
  worker_type       = "G.1X"
  number_of_workers = var.workers
  timeout           = var.timeout_minutes
  max_retries       = 0

  command {
    name            = "glueetl"
    script_location = "s3://${aws_s3_object.etl.bucket}/${aws_s3_object.etl.key}"
    python_version  = "3"
  }

  default_arguments = {
    "--job-language"        = "python"
    "--job-bookmark-option" = "job-bookmark-disable"
    "--TempDir"             = "s3://${terraform_data.bucket.output}/tmp/"
    "--RAW_PATH"            = "s3://${terraform_data.bucket.output}/raw"
    "--OUTPUT_PATH"         = "s3://${terraform_data.bucket.output}"
  }

  execution_property {
    max_concurrent_runs = 1
  }
}

resource "aws_glue_crawler" "gold" {
  name          = "${var.bucket_name}-crawler"
  database_name = aws_glue_catalog_database.lake.name
  role          = var.lab_role_arn

  s3_target {
    path = "s3://${terraform_data.bucket.output}/gold/revenue_by_category/"
  }

  s3_target {
    path = "s3://${terraform_data.bucket.output}/gold/events_by_day/"
  }

  schema_change_policy {
    delete_behavior = "LOG"
    update_behavior = "UPDATE_IN_DATABASE"
  }
}

