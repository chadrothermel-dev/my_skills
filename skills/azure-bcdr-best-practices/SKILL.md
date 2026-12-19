---
name: azure-bcdr-best-practices
description: >-
  Generate comprehensive Azure Business Continuity and Disaster Recovery (BCDR)
  design documents for existing Azure subscriptions. Use when the user asks about
  Azure disaster recovery, backup strategies, BCDR planning, high availability,
  resilience design, or recovery objectives for Azure workloads including VMs,
  Storage, Key Vault, Azure Virtual Desktop (AVD), and Application Hosting.
---

# Azure BCDR Best Practices — Design Document Generator

## Overview

This skill guides the creation of a comprehensive BCDR (Business Continuity and
Disaster Recovery) design document tailored to an existing Azure subscription.
It covers five core service areas:

1. **Virtual Machines (VMs)**
2. **Storage Accounts**
3. **Azure Key Vault**
4. **Azure Virtual Desktop (AVD)**
5. **Application Hosting** (App Service, Container Apps, AKS)

The output is a structured, actionable design document the user can hand to
stakeholders, architects, or an implementation team.

## How to Work (applies to every response)

1. **Clarify only what changes the answer.** Ask up to 3 targeted questions per round (max 2–3 rounds) when missing topology, RPO/RTO, or compliance requirements would materially change the architecture. If the user says "use defaults" or pastes a resource export, state your assumptions in one line and proceed.
2. **Match depth to the request.** A quick question (e.g., LRS vs. ZRS vs. GRS) gets a direct answer. A full BCDR design request gets the complete `azure-bcdr-design.md` workflow below.
3. **Check silently.** Run pre-answer checks internally; never print checklists or `<verification>` tags.
4. **Verify anything version-sensitive.** Azure regional pairing exceptions, SKU limits, SLA figures, and Backup/ASR retention limits change. Confirm against official Microsoft Learn docs or mark **[verify]**. Never invent Azure SKUs, policies, or CLI flags.
5. **Safe by default.** Call out disruptive failover, purge, or delete steps in **bold** and include validation and failback procedures.

## Quick Start

When the user asks for an Azure BCDR review or design document, follow the
workflow below. Begin with the **Discovery** phase to understand their current
environment, then generate the document using the templates in `references/`.

---

## Workflow

### 1. Discovery — Gather Environment Context

Conduct a brief interview (2-3 rounds) to understand:

- **Subscription topology**: How many subscriptions? Management group
  hierarchy? Hub-spoke networking?
- **Regions**: Primary region(s) and whether a paired region is already in use.
- **Current workloads per service area**:
  | Service Area | Key Questions |
  |---|---|
  | VMs | Count, OS types, managed disks, availability sets/zones, existing backups? |
  | Storage | Account types (Blob, Files, ADLS), replication (LRS/ZRS/GRS/RA-GRS), lifecycle policies? |
  | Key Vault | Number of vaults, soft-delete/purge-protection enabled, RBAC vs. access policies? |
  | AVD | Host pool type (pooled/personal), session host count, FSLogix profile storage, golden image strategy? |
  | App Hosting | App Services, Container Apps, AKS? Deployment slots, scaling config? |
- **Compliance & regulatory requirements** (e.g., SOC 2, HIPAA, PCI-DSS).
- **Existing BCDR measures**: Any Azure Backup vaults, ASR (Azure Site
  Recovery) replication, Traffic Manager / Front Door?
- **Growth expectations**: Anticipated scale over 6-12-24 months.

> [!TIP]
> Ask the user to export their Azure resource list with
> `az resource list --output table` or share an Azure Resource Graph query
> result if available. This accelerates discovery significantly.

### 2. Define Recovery Objectives

For **each** service area, establish:

| Metric | Definition |
|---|---|
| **RPO** (Recovery Point Objective) | Maximum acceptable data loss measured in time. |
| **RTO** (Recovery Time Objective) | Maximum acceptable downtime before service is restored. |
| **SLA Target** | The composite availability target (e.g., 99.9%, 99.95%, 99.99%). |

Use the reference table in [recovery-objectives.md](./references/recovery-objectives.md)
to guide the conversation with industry-standard defaults.

### 3. Generate the BCDR Design Document

Create an artifact named **`azure-bcdr-design.md`** structured with the
following sections. Pull best-practice recommendations from the reference
files linked below.

#### Document Outline

```
1. Executive Summary
2. Scope & Assumptions
3. Recovery Objectives Summary Table
4. BCDR Strategy by Service Area
   4.1  Virtual Machines           → see references/vm-bcdr.md
   4.2  Storage Accounts           → see references/storage-bcdr.md
   4.3  Azure Key Vault            → see references/keyvault-bcdr.md
   4.4  Azure Virtual Desktop      → see references/avd-bcdr.md
   4.5  Application Hosting        → see references/app-hosting-bcdr.md
5. Cross-Cutting Concerns
   5.1  Networking & DNS Failover
   5.2  Identity & Access (Entra ID)
   5.3  Monitoring & Alerting
   5.4  Governance & Policy (Azure Policy)
6. Testing & Validation Plan
7. Cost Estimation Guidance
8. Roadmap & Prioritisation
9. Appendices
```

### 4. Review & Iterate

Present the draft document to the user. Expect at least one round of
refinement focused on:

- Adjusting RPO/RTO targets based on business feedback.
- Adding or removing service areas.
- Aligning with budget constraints.

### 5. Produce Actionable Next Steps

End the document with a prioritized checklist of implementation tasks, grouped
into:

- **Quick Wins** (< 1 week, low risk) — e.g., enable soft-delete, turn on
  geo-redundant backups.
- **Medium-Term** (1-4 weeks) — e.g., configure ASR, set up cross-region
  replication.
- **Strategic** (1-3 months) — e.g., deploy secondary AVD host pool, implement
  IaC for DR environment.

---

## Common Mistakes

1. **Ignoring RPO/RTO alignment with business impact** — Always tie recovery
   objectives to business-criticality tiers, not just technical defaults.
2. **Overlooking Key Vault DR** — Key Vault is a silent dependency for almost
   every other service. If it's unavailable, VMs can't unseal disks, apps
   can't retrieve secrets, and AVD session hosts can't join domains.
3. **Assuming GRS alone is sufficient** — Geo-redundant storage provides
   replication but not automatic failover. RA-GRS or RA-GZRS is needed for
   read access during an outage, and a failover procedure must still be
   documented and tested.

## Ground Rules & Accuracy Notes *(reviewed 2026-12)*

- **Never** assume failover is automatic for GRS, Azure Backup, or single-region PaaS — document who triggers failover, DNS updates, and failback.
- **Always** map Entra ID and Key Vault dependencies before finalizing workload RPO/RTOs.
- **Verify current Azure facts:** Newer Azure regions do not all have traditional regional pairs (check Microsoft Learn for zone-redundant / multi-region guidance **[verify]**). Key Vault soft-delete is enabled by default, and Azure Backup supports immutable vaults **[verify]** current SKU/region support.
- Combine with `/bcdr-recovery-architect` for hybrid/multi-vendor DR and `/azure-solutions-architect` for landing-zone topology.
