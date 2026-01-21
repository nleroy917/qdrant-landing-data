variable "aws_region" {
  description = "AWS region for resources"
  type        = string
  default     = "us-east-1"
}

variable "bucket_name" {
  description = "Name of the S3 bucket for NASA images"
  type        = string
  default     = "qdrant-landing-page-nasa-images"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "production"
}