# AWS Service Catalog & Well-Architected Reference

> Load this file when comparing AWS services, selecting storage/compute/database tiers, or reviewing a workload against the 6 AWS Well-Architected pillars.

## Contents

- Compute & Containers
- Storage & Data Protection
- Databases & Analytics
- Networking & Content Delivery
- Security, Identity & Governance
- Messaging, Integration & AI
- Well-Architected Quick Review Checklist

## Compute & Containers

| Service | Best Fit | Watch-Outs |
| :--- | :--- | :--- |
| **EC2** | Custom OS, Windows/SQL licensing, GPU, stateful legacy apps | Patching (SSM Patch Manager), IMDSv2 enforcement, right-sizing via Compute Optimizer |
| **Lambda** | Event-driven jobs, webhooks, async glue, low-traffic APIs | 15-min max duration, package limits, concurrency quotas, VPC ENI considerations |
| **ECS on Fargate** | Production microservices without K8s ops | Define CPU/memory sizing carefully; use task execution role vs. task role separately |
| **EKS** | Multi-team K8s platform, rich CNCF tooling, portable workloads | Control-plane fee + add-on lifecycle (VPC CNI, CoreDNS, CSI, Karpenter/Cluster Autoscaler) |
| **AWS Batch** | Large-scale parallel/HPC/data processing jobs | Spot interruption handling, container startup latency |
| **Lightsail** | Tiny isolated websites/dev boxes | Do not mix into complex enterprise VPC/IAM architectures |

## Storage & Data Protection

| Service | Type | Best Fit | Key Limits / Notes |
| :--- | :--- | :--- | :--- |
| **S3 Standard / IA / Glacier** | Object | Static assets, backups, data lakes, logs | Pick IA/Glacier only after checking minimum storage duration & retrieval fees |
| **S3 Object Lock** | Object (WORM) | Immutable backups / compliance archives | Compliance mode cannot be shortened or deleted even by root |
| **EBS (gp3 / io2)** | Block | EC2 boot and data volumes | Prefer `gp3` over `gp2` (cheaper, decouples IOPS/throughput from size) |
| **EFS** | NFS (POSIX) | Shared Linux app files, container volumes | Use lifecycle to IA for cold files |
| **FSx for Windows File Server** | SMB | AD-joined Windows file shares, SQL FCI | Multi-AZ for production |
| **FSx for NetApp ONTAP** | Multi-protocol | Enterprise NAS migrations, SnapMirror | High flexibility; size throughput capacity intentionally |
| **AWS Backup** | Centralized backup | Cross-account/region backup plans & Vault Lock | Test restores periodically — green job status ≠ recoverable app |

## Databases & Analytics

| Service | Engine / Model | Best Fit |
| :--- | :--- | :--- |
| **RDS** (PG, MySQL, MariaDB, SQL Server, Oracle) | Managed relational | Standard OLTP with lower baseline cost; enable Multi-AZ in prod |
| **Aurora** (PG, MySQL) | Cloud-native relational | Higher availability, fast failover, read replicas, Serverless v2 |
| **DynamoDB** | Key-value / document | Predictable single-digit ms latency at any scale; TTL for expiry |
| **ElastiCache** (Valkey / Redis / Memcached) | In-memory cache | Session store, hot-query caching; Valkey is the cost-efficient Redis-compatible default **[verify]** |
| **DocumentDB** | MongoDB-compatible | Legacy MongoDB lift-and-shift (check feature compatibility matrix) |
| **Redshift** | Data warehouse | Heavy enterprise BI/SQL analytics (Serverless or provisioned) |
| **Athena** | Serverless SQL on S3 | Ad-hoc queries over CUR, CloudTrail, VPC Flow Logs, Parquet lakes |

## Networking & Content Delivery

- **VPC:** Keep public subnets minimal (ALB, NAT Gateway, public bastions only if truly unavoidable).
- **NAT Gateway:** Charges per hour **plus** per GB processed — use S3/DynamoDB Gateway Endpoints and check Interface Endpoint break-even math for heavy traffic.
- **Transit Gateway vs. VPC Peering:** Peering is non-transitive and cheap (data transfer only); TGW simplifies hub-and-spoke + hybrid routing at a per-attachment/GB cost.
- **Route 53:** Alias records for ALB/CloudFront/S3 (free queries for AWS aliases); Private Hosted Zones for split-horizon DNS; Resolver endpoints for hybrid DNS.
- **CloudFront + WAF:** Standard edge entry point; always use **OAC** for private S3 origins.

## Security, Identity & Governance

- **IAM Identity Center:** Central SSO, permission sets, SCIM provisioning from Entra ID/Okta/Google.
- **SCPs & Permission Boundaries:** Preventive guardrails; test in a sandbox OU before applying broadly.
- **KMS:** Customer-managed keys (CMKs) when you need key policies, cross-account access, or custom rotation.
- **Security Hub + GuardDuty + Inspector + Macie:** Core posture, threat detection, vulnerability scanning, and S3 sensitive-data discovery (delegate admin to the `Audit/Security` account).
- **AWS Config:** Drift and compliance rules; watch rule-evaluation costs on high-churn accounts.

## Messaging, Integration & AI

- **SQS:** Decoupled pull queues (Standard = at-least-once; FIFO = ordered/exactly-once). Pair with DLQ and `maxReceiveCount`.
- **SNS:** Pub/sub fan-out to SQS, Lambda, email, HTTPS.
- **EventBridge:** Schema-driven event routing, Scheduler for cron jobs, Pipes for point-to-point filtering/enrichment.
- **Step Functions:** Visual/auditable durable orchestration for multi-step workflows (Standard vs. Express).
- **Amazon Bedrock:** Managed serverless foundation models, Knowledge Bases (RAG), Guardrails, and agent frameworks **[verify]** current model IDs and regional availability before locking a design.

## Well-Architected Quick Review Checklist

1. **Operational Excellence:** IaC-managed, runbooks exist, deployments automated with rollback, log retention set.
2. **Security:** No long-lived human/CI keys, IMDSv2 enforced, S3 Block Public Access on, least-privilege IAM, encryption at rest and in transit, CloudTrail org trail active.
3. **Reliability:** Multi-AZ for prod, tested backups/restores, explicit RPO/RTO, health checks wired to auto-recovery, quotas checked.
4. **Performance Efficiency:** Graviton evaluated, right-sized EBS (`gp3`), caching where read-heavy, VPC endpoints for internal traffic.
5. **Cost Optimization:** Tagging enforced, Savings Plans/RIs considered for steady state, idle resources hunted (EIPs, unattached EBS, old snapshots, unused NATs), S3 lifecycle rules configured.
6. **Sustainability:** Scale-to-zero/serverless where idle, regional proximity to users, efficient compute families (Graviton).
