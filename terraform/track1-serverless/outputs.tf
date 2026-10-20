output "dynamodb_table_name" {
  description = "Name of the DynamoDB table"
  value       = aws_dynamodb_table.math_calculations.name
}

output "api_gateway_endpoint" {
  description = "Base URL of the HTTP API Gateway"
  value       = aws_apigatewayv2_api.http_api.api_endpoint
}

output "calculate_api_url" {
  description = "Full URL to invoke the calculation endpoint"
  value       = "${aws_apigatewayv2_api.http_api.api_endpoint}/calculate"
}

output "s3_bucket_name" {
  description = "S3 bucket name hosting the static assets"
  value       = aws_s3_bucket.frontend.id
}

output "cloudfront_domain_name" {
  description = "Domain name for CloudFront distribution"
  value       = aws_cloudfront_distribution.s3_distribution.domain_name
}

output "cloudfront_distribution_id" {
  description = "ID of CloudFront distribution for cache invalidation"
  value       = aws_cloudfront_distribution.s3_distribution.id
}
