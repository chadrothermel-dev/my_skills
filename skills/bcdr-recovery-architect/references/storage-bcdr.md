# Storage Account BCDR Best Practices

## Replication Options — Decision Matrix

| Replication Type | Copies | Zone Resilient | Region Resilient | Read in Secondary | Best For |
|---|---|---|---|---|---|
| **LRS** | 3 in one zone | ❌ | ❌ | ❌ | Dev/test, easily re-created data |
| **ZRS** | 3 across zones | ✅ | ❌ | ❌ | Production data needing zone resilience |
| **GRS** | 6 (3 primary + 3 paired) | ❌ | ✅ | ❌ | DR with manual failover |
| **RA-GRS** | 6 (3 primary + 3 paired) | ❌ | ✅ | ✅ | DR with read access during outage |
| **GZRS** | 6 (3 zones + 3 paired) | ✅ | ✅ | ❌ | Maximum durability |
| **RA-GZRS** | 6 (3 zones + 3 paired) | ✅ | ✅ | ✅ | Maximum durability + read during outage |

> [!IMPORTANT]
> **For production workloads**: Use ZRS minimum within a region, or RA-GZRS for
> cross-region protection. LRS is only appropriate for data that can be
> regenerated.

---

## Backup & Point-in-Time Recovery

### Blob Storage

- **Blob versioning**: Enable for automatic version tracking of every write.
- **Soft delete for blobs**: Enable with a retention of **14-30 days**.
- **Soft delete for containers**: Enable with a retention of **7-30 days**.
- **Point-in-time restore**: Enable for block blobs (requires versioning +
  change feed + soft delete). Allows restore to any point within the
  retention window.
- **Change feed**: Enable to get an append-only log of all changes — useful
  for auditing and replication validation.

### Azure Files

- **Azure Backup for file shares**: Use Azure Backup vault with snapshot-based
  backups.
- **Snapshot frequency**: Daily for Tier 1-2 workloads.
- **Soft delete for file shares**: Enable with **14-day** retention minimum.
- **Previous versions (SMB)**: Enable snapshot integration for end-user
  self-service recovery.

### Table & Queue Storage

- No native backup — use **AzCopy** or **Azure Data Factory** for periodic
  exports.
- Consider migrating critical table data to Cosmos DB (with native multi-region
  replication) if BCDR requirements are strict.

---

## Cross-Region Replication & Failover

### Storage Account Failover

- GRS/RA-GRS accounts support **customer-initiated failover**.
- After failover, the account becomes LRS in the (formerly secondary) region.
  You must manually reconfigure GRS afterward.
- **RPO**: ~15 minutes (async replication lag). Check `Last Sync Time` property
  to assess potential data loss before initiating failover.

### Object Replication (Async)

- Use **Object Replication** for granular, policy-based replication of specific
  blob containers to another storage account (same or different region).
- Requires versioning and change feed on both source and destination.
- Useful for selective DR (e.g., replicate critical containers only).

---

## Access & Security Hardening

| Setting | Recommendation |
|---|---|
| Minimum TLS version | **1.2** |
| Secure transfer required | **Enabled** |
| Public network access | **Disabled** (use Private Endpoints) |
| Shared Key access | **Disable** where possible; prefer Entra ID RBAC |
| Infrastructure encryption | **Enable** for double encryption at rest |
| Immutability policies | Apply to compliance-critical containers (WORM) |
| Diagnostic logging | Enable for Blob, File, Queue, Table to a Log Analytics workspace |

---

## Lifecycle Management

- Configure lifecycle policies to transition data through tiers:
  `Hot → Cool (30 days) → Cold (90 days) → Archive (180 days)`.
- Archive-tier data has high rehydration latency (up to 15 hours for
  Standard priority). Factor this into RTO calculations.
- Delete old snapshots and versions via lifecycle rules to control costs.

---

## Azure Data Lake Storage Gen2 (ADLS)

- Same replication options as standard Blob storage.
- Use **hierarchical namespace** — does NOT prevent GRS/GZRS configuration.
- Enable ACL + RBAC for fine-grained access control.
- For analytics DR, combine with Azure Synapse or Databricks workspace
  replication strategies.

---

## Monitoring & Alerting

- Monitor `Availability`, `E2ELatency`, `ServerLatency`, and
  `SuccessServerLatency` via Azure Monitor metrics.
- Alert on `Availability` < 99.9% to detect degradation early.
- Alert on backup job failures in Azure Backup.
- Use Storage Analytics logging or Diagnostic Settings to capture 4xx/5xx
  errors.

---

## Cost Considerations

| Choice | Impact |
|---|---|
| LRS → ZRS upgrade | ~25% cost increase |
| ZRS → RA-GZRS | ~2x cost of ZRS |
| Enabling versioning + soft delete | Storage grows with retained versions — use lifecycle rules |
| Object replication | Bandwidth egress charges + destination storage costs |
| Archive tier | 90% cheaper than Hot — but rehydration has cost and latency |
