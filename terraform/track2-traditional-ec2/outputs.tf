output "vpc_id" {
  description = "VPC ID"
  value       = aws_vpc.main.id
}

output "public_ip" {
  description = "Public IP address of the EC2 instance"
  value       = aws_instance.web.public_ip
}

output "ssh_command" {
  description = "SSH Command to access the instance directly"
  value       = "ssh -i ../../ansible/id_rsa ubuntu@${aws_instance.web.public_ip}"
}

output "app_url" {
  description = "HTTP URL to access the deployed web application"
  value       = "http://${aws_instance.web.public_ip}"
}
