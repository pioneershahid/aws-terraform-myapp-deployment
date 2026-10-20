variable "aws_region" {
  description = "AWS region to deploy resources (Free tier friendly)"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Prefix for resources"
  type        = string
  default     = "math-power-app"
}

variable "environment" {
  description = "Target environment"
  type        = string
  default     = "dev"
}
