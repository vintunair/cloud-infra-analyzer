# examples/sample_terraform.tf

provider "aws" {
  region = "us-east-1"
}

resource "aws_instance" "example" {
  ami           = "ami-1234567890abcdef0"
  instance_type = "t3.large"

  tags = {
    Name = "example-instance"
  }
}

resource "aws_s3_bucket" "logs" {
  bucket = "example-logs-bucket-123456"
  acl    = "public-read"

  versioning {
    enabled = false
  }
}
