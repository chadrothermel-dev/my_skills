# AWS CLI v2 & Terraform Playbook

> Load this file when generating copy-ready `aws` CLI v2 diagnostic commands, OIDC trust policies, or Terraform starter patterns.

## Contents

- Identity & Diagnostics (Read-Only)
- S3, EC2 & Networking Checks
- GitHub Actions OIDC Trust Policy
- Terraform S3 Backend (Modern Pattern)
- Safe Change & Rollback Pattern

## Identity & Diagnostics (Read-Only)

```bash
# Confirm active account, IAM role/user, and region before any action
aws sts get-caller-identity
aws configure list

# Quick check of AWS Organizations accounts (from management/delegated admin)
aws organizations list-accounts --output table

# Check recent IAM/network/cloud errors in CloudTrail (last 20 lookup events)
aws cloudtrail lookup-events --max-results 20 \
  --query "Events[].{Time:EventTime,Event:EventName,User:Username,Source:EventSource}" \
  --output table
```

## S3, EC2 & Networking Checks

```bash
# Verify account-level S3 Block Public Access
aws s3control get-public-access-block --account-id <ACCOUNT_ID>

# Find unattached EBS volumes (common cost leak)
aws ec2 describe-volumes \
  --filters Name=status,Values=available \
  --query "Volumes[].{ID:VolumeId,SizeGiB:Size,Type:VolumeType,AZ:AvailabilityZone,Created:CreateTime}" \
  --output table

# Find unassociated Elastic IPs
aws ec2 describe-addresses \
  --query "Addresses[?AssociationId==null].{IP:PublicIp,AllocId:AllocationId}" \
  --output table

# Find CloudWatch Log Groups with no retention set (Never expire)
aws logs describe-log-groups \
  --query "logGroups[?retentionInDays==null].{Name:logGroupName,Bytes:storedBytes}" \
  --output table
```

## GitHub Actions OIDC Trust Policy

Use this instead of static `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` secrets. Scope `sub` tightly to the exact repo and branch or environment.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::<ACCOUNT_ID>:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:<ORG>/<REPO>:ref:refs/heads/<BRANCH>"
        }
      }
    }
  ]
}
```

## Terraform S3 Backend (Modern Pattern)

```hcl
terraform {
  required_version = ">= 1.10" # [verify] required for S3 native lockfile

  backend "s3" {
    bucket       = "<STATE_BUCKET_NAME>"
    key          = "<ENV>/<STACK>/terraform.tfstate"
    region       = "<AWS_REGION>"
    encrypt      = true
    use_lockfile = true
  }

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0" # [verify] latest major version in Registry
    }
  }
}

provider "aws" {
  region = "<AWS_REGION>"
  default_tags {
    tags = {
      ManagedBy  = "Terraform"
      Env        = "<ENV>"
      Owner      = "<OWNER>"
      CostCenter = "<COST_CENTER>"
    }
  }
}
```

## Safe Change & Rollback Pattern

1. **Snapshot identity & state:** Record `aws sts get-caller-identity`, current resource config (`describe-*` JSON saved locally), and Terraform/CloudFormation plan output.
2. **Dry-run / Plan first:** Use `terraform plan -out=tfplan`, CloudFormation Change Sets, or `--dry-run` on supported EC2 CLI commands.
3. **Apply in smallest blast radius:** One account/env at a time (Sandbox → Non-Prod → Prod).
4. **Validate behavior, not just status:** Test actual app endpoint, DNS resolution, IAM access, and CloudWatch alarms — not just `ACTIVE` or `CREATE_COMPLETE`.
5. **Rollback path:** Revert the Git commit / re-apply previous saved plan, restore backed-up config JSON, or promote previous ALB/Lambda/ECS task version.
