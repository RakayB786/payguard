terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = "us-east-2"
}

# Look up the latest Amazon Linux 2023 image (the server's operating system)
data "aws_ssm_parameter" "al2023" {
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64"
}

# One small server
resource "aws_instance" "lab" {
  ami           = data.aws_ssm_parameter.al2023.value
  instance_type = "t3.micro"

  tags = {
    Name    = "payguard-lab"
    Project = "payguard"
  }
}

output "instance_id" {
  value = aws_instance.lab.id
}