# Azure Virtual Desktop (AVD) BCDR Best Practices

## Architecture Components to Protect

| Component | Managed By | DR Responsibility |
|---|---|---|
| AVD Control Plane (broker, gateway, diagnostics) | Microsoft | Microsoft — globally redundant, no customer action needed |
| Host Pool metadata | Microsoft | Microsoft — replicated; customer must rebuild if metadata is lost |
| Session Hosts (VMs) | Customer | Customer — full DR responsibility |
| User Profiles (FSLogix) | Customer | Customer — critical to protect |
| Application data | Customer | Customer — application-dependent |
| Golden Image | Customer | Customer — store in Azure Compute Gallery |
| Network (VNet, DNS, NSG) | Customer | Customer — replicate to DR region |

---

## Host Pool Strategies

### Pooled Host Pools (Multi-session)

**Recommended DR approach**: **Active-Passive with automated rebuild**

1. **Primary region**: Active host pool with session hosts running.
2. **DR region**: Pre-configured host pool definition (IaC) with zero or
   minimal session hosts. Scale out on failover.
3. Use **Bicep / Terraform / ARM** templates to deploy session hosts in the
   DR region on demand.
4. Store the golden image in **Azure Compute Gallery** with replication to
   the DR region.

**Why not active-active for pooled?** Cost — pooled session hosts consume
compute even when idle. Deploy on-demand in DR to save costs.

### Personal Host Pools (Single-session)

**Recommended DR approach**: **Azure Site Recovery (ASR)**

1. Replicate personal session host VMs to the DR region using ASR.
2. Create a recovery plan that orchestrates failover of all personal desktops.
3. Personal desktops contain user-installed apps and customizations that
   cannot be rebuilt from a golden image — ASR preserves this state.

---

## FSLogix Profile DR

> [!CAUTION]
> User profiles are the **most critical data** in an AVD deployment. If
> profiles are lost, users lose all their settings, OneDrive cache, Outlook
> OST files, browser data, and application preferences.

### Storage Options for Profiles

| Storage Backend | Replication Options | Recommended For |
|---|---|---|
| Azure Files (Premium) | ZRS, GRS, RA-GRS | Most deployments (simple, managed) |
| Azure NetApp Files (ANF) | Cross-region replication (CRR) | High-performance, large-scale deployments |
| VM-based file server | ASR replication | Legacy or specialised scenarios |

### Best Practices

1. **Azure Files with RA-GZRS**: Provides zone + region redundancy with
   read access during outage. Most cost-effective DR for profiles.
2. **Cloud Cache**: Enable FSLogix Cloud Cache to write profiles to
   **two storage locations simultaneously** (primary + DR). This provides:
   - **RPO ≈ 0** (dual-write).
   - Seamless failover — if primary storage fails, sessions continue using
     the secondary copy.
   - Trade-off: higher IOPS and network consumption; more complex
     configuration.
3. **Backup profiles**: Even with replication, schedule Azure Backup on the
   file share for point-in-time recovery (ransomware protection).
4. **Profile container size limits**: Set reasonable size limits (30-50 GB)
   to keep replication and backup manageable.

---

## Golden Image Management

1. **Azure Compute Gallery**: Store all golden images with replication to
   the DR region.
2. **Version control**: Maintain at least the last 3 image versions for
   rollback capability.
3. **Image build pipeline**: Use Azure Image Builder or Packer with a
   DevOps pipeline. The pipeline should publish to the gallery with
   multi-region replication as a built-in step.
4. **Applications**: Install applications in the golden image wherever
   possible (reduces profile size and login time). Use MSIX App Attach or
   App Volumes for apps that change frequently.

---

## Networking for DR

1. **Hub-spoke topology**: Ensure the DR region has a mirrored hub-spoke
   VNet with:
   - Peering to the DR hub (or VPN/ExpressRoute connectivity).
   - Domain Controller or Entra Domain Services replica.
   - DNS configured to resolve the DR region's resources.
2. **Entra Conditional Access**: Ensure policies allow sign-in from the DR
   region's IP ranges and locations.
3. **RDP Shortpath**: If using UDP Shortpath, configure STUN/TURN endpoints
   accessible from the DR region.

---

## Identity & Domain Join

| Join Type | DR Consideration |
|---|---|
| Entra ID Join | No domain controller dependency — simplest for DR |
| Hybrid Entra Join | Requires AD DS domain controller in the DR region |
| AD DS Join (traditional) | Requires AD DS domain controller + line-of-sight to the DC |

**Recommendation**: Migrate to **Entra ID Join** where possible. It removes
the dependency on domain controllers in the DR region and simplifies the
failover process.

---

## Monitoring & Alerting

- Use **AVD Insights** (Azure Monitor workbook) for session host health,
  connection reliability, and user experience.
- Alert on:
  - Session host unavailability (heartbeat loss).
  - FSLogix profile load failures (`frx_error`).
  - High user disconnect rates.
  - Storage latency on profile shares (> 5ms P95 for Premium Files).
- Enable diagnostic settings on host pools, workspaces, and application
  groups → Log Analytics.

---

## DR Testing Checklist

- [ ] Deploy session hosts in DR region from golden image (IaC pipeline).
- [ ] Verify FSLogix profiles mount correctly from DR storage.
- [ ] Confirm users can connect via the AVD client to DR host pool.
- [ ] Validate application access (line-of-business apps, printers, network
      drives).
- [ ] Test Conditional Access policies for DR region sign-in.
- [ ] Measure end-to-end connection time and user experience in DR.
- [ ] Tear down DR session hosts after test to avoid ongoing costs.

---

## Cost Optimisation

| Strategy | Detail |
|---|---|
| No standing DR session hosts (pooled) | Deploy on-demand via IaC during failover |
| Auto-scale in primary | Use scaling plans to shut down session hosts during off-hours |
| Reserved Instances (primary only) | Use pay-as-you-go in DR to avoid paying for idle RIs |
| Azure Compute Gallery replication | Only replicate to 1 DR region (not all regions) |
| FSLogix Cloud Cache vs. RA-GRS | Cloud Cache costs more (dual storage) but gives RPO ≈ 0; evaluate against business need |
