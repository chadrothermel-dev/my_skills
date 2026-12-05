# Recovery Objectives — Industry Defaults & Guidance

Use this table as a starting point when discussing RPO/RTO with stakeholders.
Adjust based on the organisation's actual business-impact analysis (BIA).

## Tiered Recovery Objectives

| Tier | Description | RPO | RTO | Example Workloads |
|------|-------------|-----|-----|-------------------|
| **Tier 0 — Mission Critical** | Revenue-generating, customer-facing, zero tolerance for data loss | ≤ 5 min | ≤ 15 min | Payment processing, primary databases, identity (Entra ID) |
| **Tier 1 — Business Critical** | Core business operations, significant impact if unavailable | ≤ 1 hr | ≤ 1 hr | Line-of-business apps, ERP, CRM, shared file services |
| **Tier 2 — Important** | Internal productivity, moderate impact | ≤ 4 hr | ≤ 4 hr | AVD session hosts, internal web apps, dev/test databases |
| **Tier 3 — Non-Critical** | Deferrable workloads, minimal immediate impact | ≤ 24 hr | ≤ 24 hr | Reporting, batch processing, archival storage |

## Mapping Azure Capabilities to Tiers

| Azure Capability | Best Fit Tier | Notes |
|---|---|---|
| Availability Zones | 0, 1 | 99.99% SLA for VMs across zones |
| Azure Site Recovery (ASR) | 0, 1, 2 | Continuous replication, automated failover |
| Azure Backup (daily) | 2, 3 | 24-hr RPO by default; can be reduced to 4-hr with enhanced policy |
| Azure Backup (hourly) | 1, 2 | Enhanced backup policy for every 4 hours |
| GRS / RA-GRS Storage | 1, 2 | Async replication to paired region; 15-min RPO typical |
| ZRS Storage | 0, 1 | Synchronous replication within region across zones |
| Azure Front Door | 0, 1 | Global load balancing with health probes and auto-failover |
| Traffic Manager (DNS) | 1, 2 | DNS-based failover; TTL-dependent RTO |

## Questions to Ask the Business

1. What is the **financial impact per hour** of downtime for each workload?
2. Are there **regulatory mandates** that dictate specific RPO/RTO values?
3. What is the **maximum tolerable data loss** — and does it differ between
   transactional data and user-generated content?
4. Has the organisation conducted a formal **Business Impact Analysis (BIA)**?
5. What is the **DR budget** as a percentage of the overall Azure spend?
