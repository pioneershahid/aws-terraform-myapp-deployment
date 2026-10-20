# DynamoDB Table - Free Tier: 25 RCU/WCU & 25 GB storage free permanently
resource "aws_dynamodb_table" "math_calculations" {
  name         = "${var.project_name}-calculations-${var.environment}"
  billing_mode = "PAY_PER_REQUEST" # On-demand: Zero cost when not in use
  hash_key     = "ID"

  attribute {
    name = "ID"
    type = "S"
  }

  point_in_time_recovery {
    enabled = false
  }

  tags = {
    Name = "${var.project_name}-table"
  }
}
