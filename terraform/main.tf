terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# S3 bucket for product images
resource "aws_s3_bucket" "nasa_images" {
  bucket = var.bucket_name

  tags = {
    Name        = "NASA Images"
    Environment = var.environment
  }
}

# Block public access settings - we need to allow public access for images
resource "aws_s3_bucket_public_access_block" "nasa_images" {
  bucket = aws_s3_bucket.nasa_images.id

  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}

# Bucket policy to allow public read access
resource "aws_s3_bucket_policy" "nasa_images_policy" {
  bucket = aws_s3_bucket.nasa_images.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "PublicReadGetObject"
        Effect    = "Allow"
        Principal = "*"
        Action    = "s3:GetObject"
        Resource  = "${aws_s3_bucket.nasa_images.arn}/*"
      }
    ]
  })

  depends_on = [aws_s3_bucket_public_access_block.nasa_images]
}

# CORS configuration for web access
resource "aws_s3_bucket_cors_configuration" "nasa_images" {
  bucket = aws_s3_bucket.nasa_images.id

  cors_rule {
    allowed_headers = ["*"]
    allowed_methods = ["GET", "HEAD"]
    allowed_origins = ["*"]
    expose_headers  = ["ETag"]
    max_age_seconds = 3000
  }
}

# Versioning (optional - can be disabled to save costs)
resource "aws_s3_bucket_versioning" "nasa_images" {
  bucket = aws_s3_bucket.nasa_images.id

  versioning_configuration {
    status = "Disabled"
  }
}

# Server-side encryption
resource "aws_s3_bucket_server_side_encryption_configuration" "nasa_images" {
  bucket = aws_s3_bucket.nasa_images.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}