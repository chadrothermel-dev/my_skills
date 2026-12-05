# VM BCDR Best Practices

## Availability Architecture

### Availability Zones (Recommended for Production)

- Deploy VMs across **at least 2 availability zones** within a region.
- Use **Zone-Redundant Load Balancer** (Standard SKU) to distribute traffic.
- SLA: **99.99%** for multi-zone deployments.
- Managed disks are automatically zone-aligned when the VM is zonal.

### Availability Sets (Legacy / Budget Option)

- Use when availability zones are not available in the region.
- Configure with **3 fault domains** and **5 update domains** (defaults).
- SLA: **99.95%**.

> [!IMPORTANT]
> Do not mix availability sets and availability zones in the same workload tier.

### Single-Instance VMs

- Only acceptable for Tier 3 / non-critical workloads.
- Use **Premium SSD or Ultra Disk** for a 99.9% single-instance SLA.

---

## Backup Strategy

### Azure Backup

| Setting | Recommended Value |
|---|---|
| Backup frequency | Daily (Tier 2-3), Every 4 hours (Tier 1), Continuous via ASR (Tier 0) |
| Instant restore snapshots | 2-5 days (keeps local snapshots for fast restore) |
| Daily retention | 30 days |
| Weekly retention | 12 weeks |
| Monthly retention | 12 months |
| Yearly retention | 1-10 years (compliance dependent) |
| Vault redundancy | GRS for cross-region protection; LRS acceptable for non-production |
| Cross-Region Restore | **Enable** — allows restoring VMs in the paired region from a GRS vault |
| Soft delete | **Enable** (14-day default, extendable to 180 days) |
| Multi-user authorization | **Enable** for production vaults using Resource Guard |

### Disk Snapshots (Supplementary)

- Use incremental snapshots for rapid point-in-time recovery.
- Automate with Azure Policy or an Azure Automation runbook.
- Store snapshots in ZRS for zone-level resilience.

---

## Disaster Recovery with Azure Site Recovery (ASR)

### When to Use ASR

- **Tier 0 and Tier 1** workloads where RTO must be < 1 hour.
- Cross-region replication with automated failover / failback.

### ASR Configuration Best Practices

1. **Replication policy**: Set RPO threshold to 15 minutes (alerting) or 5
   minutes (critical). Actual RPO depends on data change rate.
2. **Recovery plans**: Group VMs into recovery plans that define failover
   order (e.g., database before app servers before web front-ends).
3. **Network mapping**: Pre-configure virtual network mapping in the DR
   region. Use Azure Automation runbooks within recovery plans to update
   NSGs, UDRs, and DNS records.
4. **Test failover**: Run a **test failover** quarterly (minimum) to a
   isolated VNet in the DR region. Do NOT skip this.
5. **Capacity reservation**: Use **On-Demand Capacity Reservations** in the
   DR region for Tier 0 workloads to guarantee VM sizes are available during
   a regional outage.
6. **Managed identity**: If VMs use managed identities, ensure the
   corresponding role assignments exist in the DR region's resource groups.
7. **Extensions and agents**: Verify that all VM extensions (e.g., custom
   script, monitoring agent) are replicated and will re-install on failover.

### ASR Limitations to Be Aware Of

- Ultra Disks and Ephemeral OS disks are not supported.
- Shared disks require special handling.
- VMs with > 63 disks are not supported.
- Replication bandwidth: plan for ~5 Mbps per VM with moderate churn.

---

## Patching & Update Management

- Use **Azure Update Manager** for automated patching.
- Schedule maintenance windows to avoid simultaneous patching of all
  availability zone instances.
- Integrate with change management processes before applying updates to
  Tier 0/1 VMs.

---

## Monitoring & Alerting

- Enable **Azure Monitor VM Insights** for CPU, memory, disk, and network.
- Configure alerts for:
  - ASR replication health (RPO breach, replication lag).
  - Backup job failures.
  - VM availability drops (heartbeat loss).
- Route critical alerts to an action group with email + SMS + ITSM integration.

---

## Cost Optimisation for DR

| Strategy | Savings | Trade-off |
|---|---|---|
| Use ASR only (no hot standby VMs) | High | RTO is higher (VM boot time) |
| Dev/Test pricing for DR VMs | Moderate | Must shut down when not in use |
| Reserved Instances in primary; Pay-as-you-go in DR | Moderate | No RI discount in DR region |
| Capacity Reservation for Tier 0 only | Low additional cost | Guarantees capacity |
