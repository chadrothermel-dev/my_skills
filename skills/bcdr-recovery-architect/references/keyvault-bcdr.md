# Azure Key Vault BCDR Best Practices

## Why Key Vault DR Matters

Key Vault is a **foundational dependency** for nearly every Azure workload:

- VMs rely on Key Vault for disk encryption keys (ADE / DES).
- App Services, Functions, and Container Apps retrieve secrets and
  certificates.
- AVD session hosts may pull domain-join credentials and certificates.
- Storage accounts use customer-managed keys (CMK) stored in Key Vault.

> [!CAUTION]
> A Key Vault outage can cascade into failures across VMs, applications,
> storage, and AVD — even if those services are themselves healthy. Treat Key
> Vault as a **Tier 0** dependency.

---

## Built-in Resilience

Azure Key Vault provides **native high availability** without additional
configuration:

| Feature | Detail |
|---|---|
| Intra-region replication | Contents replicated to a secondary stamp within the same region |
| Cross-region replication | Contents replicated to the **Azure paired region** automatically |
| Read availability during failover | After failover, vault is available in **read-only mode** within ~20 min |
| Full read/write | Full read/write restored within a few hours after failover |
| Failover trigger | Automatic — initiated by Microsoft during a region-level outage |

> [!NOTE]
> You **cannot** initiate a Key Vault failover manually. Microsoft manages
> this. However, you can (and should) plan for the read-only window.

---

## Best Practices

### 1. Enable Soft Delete & Purge Protection

| Setting | Recommendation |
|---|---|
| Soft delete | **Enabled** (default since Feb 2025 — verify for older vaults) |
| Soft delete retention | **90 days** (maximum) for production vaults |
| Purge protection | **Enable** — prevents permanent deletion even by admins |

> [!WARNING]
> Purge protection **cannot be disabled** once enabled. This is by design and
> protects against insider threats. Ensure your team understands this before
> enabling.

### 2. Use Azure RBAC (Not Access Policies)

- Migrate to **Azure RBAC** for Key Vault data plane access.
- RBAC provides fine-grained roles: `Key Vault Secrets User`,
  `Key Vault Crypto Officer`, `Key Vault Certificates Officer`, etc.
- RBAC integrates with Privileged Identity Management (PIM) for just-in-time
  access to sensitive operations.
- Access policies are legacy and do not support conditional access or PIM.

### 3. Vault Segmentation

- Use **separate vaults** per environment (dev, staging, prod).
- Use **separate vaults** per application or team when workloads have
  different security or compliance boundaries.
- Avoid a single monolithic vault — it becomes a blast radius and a
  management bottleneck.
- Name vaults descriptively: `kv-<app>-<env>-<region>` (e.g.,
  `kv-payments-prod-eastus2`).

### 4. Backup & Export Secrets

Although Key Vault has built-in replication, create explicit backups for
critical secrets:

- Use `az keyvault secret backup` / `az keyvault key backup` /
  `az keyvault certificate backup` for individual items.
- **Backup files can only be restored to a vault in the same Azure
  subscription and geography.** They are encrypted and non-portable.
- For cross-geography scenarios, store secret values (not the vault backup
  files) in a secure secondary location (e.g., a separate vault in another
  geography, or a hardware security module).
- Automate backups with an Azure Automation runbook or Logic App on a weekly
  schedule.

### 5. Managed HSM for Tier 0 Workloads

- For workloads requiring **FIPS 140-2 Level 3** compliance, use
  **Azure Key Vault Managed HSM**.
- Managed HSM supports customer-controlled failover and multi-region
  configuration.
- Significantly higher cost — reserve for truly critical key material.

---

## Networking

| Setting | Recommendation |
|---|---|
| Public network access | **Disabled** |
| Private endpoints | **Enable** in each VNet that needs access |
| Firewall rules | Allow only known IP ranges if public access is required |
| Service endpoints | Acceptable as a simpler alternative to private endpoints for initial deployments |

---

## Monitoring & Alerting

- Enable **Diagnostic Settings** to send audit logs and metrics to a
  Log Analytics workspace.
- Alert on:
  - `ServiceApiResult` with `StatusCode >= 500` (service errors).
  - `Availability` metric drops below 100%.
  - `SaturationShoebox` approaching 100% (vault transaction limit nearing).
- Review audit logs for unexpected `DELETE` or `PURGE` operations.
- Integrate with Microsoft Sentinel for security analytics.

---

## DR Runbook Steps

1. **Detection**: Azure Monitor alerts on Key Vault availability drop.
2. **Assessment**: Check Azure Service Health for region-level incidents.
3. **Communication**: Notify application teams that Key Vault is in read-only
   or degraded mode.
4. **Impact mitigation**:
   - Applications should cache secrets locally (in-memory, short TTL) to
     survive transient Key Vault unavailability.
   - Ensure certificate auto-renewal won't fail during the read-only window
     (renew proactively).
5. **Post-failover**: Verify all dependent services reconnect successfully.
   Re-test secret retrieval and key operations.

---

## Interaction with Other Services

| Dependent Service | Key Vault Dependency | DR Implication |
|---|---|---|
| VMs (ADE) | Disk encryption keys | VM won't start if key is inaccessible; cache keys locally via key release |
| Storage (CMK) | Customer-managed encryption keys | Data inaccessible if key is unavailable |
| App Service / Functions | Connection strings, API keys | Apps fail to start or connect to backends |
| AVD | Domain join secrets, certificates | Session hosts can't register or renew |
| Azure SQL / Cosmos DB (TDE with CMK) | Transparent data encryption keys | Database inaccessible if key is lost |
