output "raw_schema" {
  value = "${var.database_name}.${snowflake_schema.raw.name}"
}

output "tlc_stage" {
  value = "@${var.database_name}.${snowflake_schema.raw.name}.${snowflake_stage.tlc.name}"
}

output "etl_stage" {
  value = "@${var.database_name}.${snowflake_schema.raw.name}.${snowflake_stage.etl.name}"
}