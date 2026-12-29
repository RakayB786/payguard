terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
    http = {
      source  = "hashicorp/http"
      version = "~> 3.0"
    }
  }
}

provider "aws" {
  region = "us-east-2"
}

# ---------- Look-ups (read only, nothing is created) ----------

# My public IP address, so only my computer can reach the server
data "http" "my_ip" {
  url = "https://checkip.amazonaws.com"
}

locals {
  my_cidr = "${chomp(data.http.my_ip.response_body)}/32"
}

# Latest Ubuntu 24.04 image (the server's operating system)
data "aws_ssm_parameter" "ubuntu" {
  name = "/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}

# The account's default network
data "aws_vpc" "default" {
  default = true
}

# ---------- Firewall: app ports open only to my IP ----------

resource "aws_security_group" "payguard" {
  name        = "payguard-lab"
  description = "PayGuard lab: app ports open only to my IP"
  vpc_id      = data.aws_vpc.default.id

  ingress {
    description = "Payment API"
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = [local.my_cidr]
  }

  ingress {
    description = "Grafana"
    from_port   = 3000
    to_port     = 3000
    protocol    = "tcp"
    cidr_blocks = [local.my_cidr]
  }

  ingress {
    description = "Prometheus"
    from_port   = 9090
    to_port     = 9090
    protocol    = "tcp"
    cidr_blocks = [local.my_cidr]
  }

  egress {
    description = "Allow the server to reach the internet (downloads)"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Project = "payguard"
  }
}

# ---------- Permission for browser shell access (Session Manager, no SSH) ----------

resource "aws_iam_role" "ssm" {
  name = "payguard-lab-ssm"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "ssm" {
  role       = aws_iam_role.ssm.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_instance_profile" "ssm" {
  name = "payguard-lab-ssm"
  role = aws_iam_role.ssm.name
}

# ---------- The server ----------

resource "aws_instance" "payguard" {
  ami                         = data.aws_ssm_parameter.ubuntu.value
  instance_type               = "t3.small"
  vpc_security_group_ids      = [aws_security_group.payguard.id]
  iam_instance_profile        = aws_iam_instance_profile.ssm.name
  user_data                   = file("${path.module}/user_data.sh")
  user_data_replace_on_change = true

  root_block_device {
    volume_size = 20
    volume_type = "gp3"
    encrypted   = true
  }

  # Require secure (token-based) access to the server's metadata
  metadata_options {
    http_tokens = "required"
  }

  tags = {
    Name    = "payguard-lab"
    Project = "payguard"
  }
}

# ---------- Printed after apply ----------

output "public_ip" {
  value = aws_instance.payguard.public_ip
}

output "health_url" {
  value = "http://${aws_instance.payguard.public_ip}:8000/health"
}

output "grafana_url" {
  value = "http://${aws_instance.payguard.public_ip}:3000"
}

output "prometheus_url" {
  value = "http://${aws_instance.payguard.public_ip}:9090/targets"
}