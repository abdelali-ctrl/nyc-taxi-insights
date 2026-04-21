variable "snowflake_account" {
  type        = string
  description = "Snowflake account identifier (e.g., abcd1234.us-east-1)"
}

variable "snowflake_user" {
  type      = string
  sensitive = true
}

variable "snowflake_password" {
  type      = string
  sensitive = true
}

variable "snowflake_role" {
  type    = string
  default = "DBT_ROLE"
}

variable "database_name" {
  type    = string
  default = "DBT_DB"
}