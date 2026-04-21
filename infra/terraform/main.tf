provider "snowflake" {
  organization_name = split("-", var.snowflake_account)[0]
  account_name      = split("-", var.snowflake_account)[1]
  user              = var.snowflake_user
  password          = var.snowflake_password
  role              = var.snowflake_role

  preview_features_enabled = [
    "snowflake_file_format_resource",
    "snowflake_stage_resource"
  ]
}

# Raw schema for landing ingested data
resource "snowflake_schema" "raw" {
  database = var.database_name
  name     = "RAW"
  comment  = "Landing zone for ingested data from TLC, weather, and zones"
}

# File format for TLC parquet
resource "snowflake_file_format" "parquet" {
  name        = "FF_PARQUET"
  database    = var.database_name
  schema      = snowflake_schema.raw.name
  format_type = "PARQUET"
}

# Internal stage for TLC parquet files
resource "snowflake_stage" "tlc" {
  name        = "STG_TLC"
  database    = var.database_name
  schema      = snowflake_schema.raw.name
  file_format = "FORMAT_NAME = ${var.database_name}.${snowflake_schema.raw.name}.${snowflake_file_format.parquet.name}"
  comment     = "Internal stage for TLC monthly parquet files"
}

# Internal stage for weather + zones (JSON/CSV)
resource "snowflake_stage" "etl" {
  name     = "STG_ETL"
  database = var.database_name
  schema   = snowflake_schema.raw.name
  comment  = "Internal stage for weather and zones files"
}