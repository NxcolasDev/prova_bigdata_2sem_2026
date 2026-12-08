variable "bucket_name" {
  description = "Nome globalmente único do bucket exclusivo desta sessão."
  type        = string

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,48}[a-z0-9]$", var.bucket_name)) && !startswith(var.bucket_name, "xn--") && !startswith(var.bucket_name, "sthree-") && !endswith(var.bucket_name, "-s3alias") && !endswith(var.bucket_name, "--x-s3") && !endswith(var.bucket_name, "--table-s3")
    error_message = "Informe de 3 a 50 caracteres usando letras minúsculas, dígitos e hífen, com início em letra e final alfanumérico. Evite nomes reservados pelo S3."
  }
}

variable "lab_role_arn" {
  description = "ARN da LabRole existente no Learner Lab."
  type        = string

  validation {
    condition     = can(regex("^arn:aws:iam::[0-9]{12}:role/(.*/)?LabRole$", var.lab_role_arn))
    error_message = "Informe o ARN IAM da LabRole existente, sem credenciais."
  }
}

variable "workers" {
  description = "Número de workers Glue G.1X."
  type        = number
  default     = 2

  validation {
    condition     = var.workers >= 2 && var.workers == floor(var.workers)
    error_message = "Use um número inteiro de workers a partir de dois."
  }
}

variable "timeout_minutes" {
  description = "Limite de duração do Glue Job em minutos."
  type        = number
  default     = 45

  validation {
    condition     = var.timeout_minutes >= 1 && var.timeout_minutes < 10080 && var.timeout_minutes == floor(var.timeout_minutes)
    error_message = "O timeout deve ser um inteiro entre 1 e 10079 minutos."
  }
}

