# Canonical DDG Template (Detailed Design & Deployment Guide)

> **Usage rule:** Copy this template verbatim. Keep every section number (`1`–`14`), heading, and table column header identical on every generated DDG. Replace bracketed guidance with real content, `<PLACEHOLDER>` for unknown environment values, `[TBD]` for unresolved items, or `N/A — <reason>` when a subsection does not apply.

## Contents

- Document Control & Metadata
- 1. Executive Summary & Purpose
- 2. Scope, Stakeholders & Definitions
- 3. Requirements & Traceability Matrix
- 4. Constraints, Assumptions & Dependencies
- 5. Solution Architecture Overview
- 6. Detailed Component & Interface Design
- 7. Data, Networking & Capacity Design
- 8. Security, Identity & Compliance Design
- 9. Reliability, Availability & BCDR Design
- 10. Architecture Decision Records (ADRs)
- 11. Deployment & Implementation Guide
- 12. Validation, Acceptance Testing & Rollback
- 13. Operations, Monitoring, Cost & Risks
- 14. Approval, Sign-Off & Revision History

---

```markdown
# DDG-<DOMAIN>-<NNN>: <System or Solution Title>

> **Document Type:** Detailed Design & Deployment Guide (DDG)
> **Standards Baseline:** ISO/IEC/IEEE 42010 | IEEE 1016 | ISO/IEC/IEEE 29148 | TOGAF | NIST CSF 2.0 | ITIL 4

| Field | Value |
| :--- | :--- |
| **Document ID** | DDG-<DOMAIN>-<NNN> |
| **Version** | <0.1 Draft / 1.0 Approved / 1.x Revised> |
| **Status** | <Draft / In Review / Approved / Superseded / Retired> |
| **Classification** | <Public / Internal / Confidential / Restricted> |
| **Author(s)** | <Name, Role> |
| **Technical Owner** | <Team / Name> |
| **Business Owner** | <Name, Role> |
| **Environment(s)** | <Dev / Test / Staging / Prod> |
| **Target Go-Live / Effective Date** | <YYYY-MM-DD> |
| **Next Review Date** | <YYYY-MM-DD (typically +12 months)> |
| **Related Change / Ticket / Repo** | <CHG-XXXX / PRJ-XXXX / git URL> |

---

## 1. Executive Summary & Purpose

### 1.1 Business & Technical Context
<2–4 sentences explaining the problem, business driver, and current state.>

### 1.2 Proposed Solution Summary
<2–4 sentences summarizing what is being designed and deployed, and the primary outcome.>

### 1.3 Key Outcomes & Success Metrics
| Metric | Current State | Target State | Measurement Source |
| :--- | :--- | :--- | :--- |
| <Metric 1> | <Baseline> | <Target> | <Tool / Dashboard> |

---

## 2. Scope, Stakeholders & Definitions

### 2.1 In Scope
- <Explicit deliverable, component, environment, or integration included.>

### 2.2 Out of Scope
- <Explicitly excluded item and where/when it is addressed instead.>

### 2.3 Stakeholders & Concerns
| Stakeholder / Role | Responsibility (R/A/C/I) | Primary Concerns |
| :--- | :--- | :--- |
| <Business Sponsor> | A | <Cost, timeline, business risk> |
| <Solutions / Systems Architect> | R | <Standards, scalability, maintainability> |
| <Security / Compliance> | C | <Least privilege, encryption, auditability> |
| <Operations / SRE / Service Desk> | C / I | <Monitoring, runbooks, supportability> |

### 2.4 Glossary & Acronyms
| Term / Acronym | Definition |
| :--- | :--- |
| <TERM> | <Clear, plain-language definition> |

### 2.5 Reference Documents
| ID | Document Title | Location / Link |
| :--- | :--- | :--- |
| REF-01 | <Related HLD, policy, RFC, or vendor doc> | <URL or repo path> |

---

## 3. Requirements & Traceability Matrix

### 3.1 Functional Requirements
| Req ID | Requirement Description | Priority (MoSCoW) | Source | Design Section | Test ID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| FR-01 | <System shall...> | Must | <Business / Stakeholder> | §6.x | VAL-01 |

### 3.2 Non-Functional Requirements (NFRs)
| Req ID | Category | Target / SLA | Measurement Method | Design Section | Test ID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| NFR-01 | Availability | <e.g., 99.95% monthly> | <Synthetic probe / uptime> | §9.1 | VAL-02 |
| NFR-02 | Performance | <e.g., p95 latency < 25 ms> | <APM / telemetry> | §7.3 | VAL-03 |
| NFR-03 | Security | <e.g., TLS 1.2+, RBAC> | <Scan / policy audit> | §8.x | VAL-04 |
| NFR-04 | Maintainability / IaC | <e.g., 100% IaC in Git> | <PR & drift check> | §11.2 | VAL-05 |

---

## 4. Constraints, Assumptions & Dependencies

### 4.1 Constraints
- **Technical:** <Platform, OS, protocol, legacy integration limits.>
- **Regulatory / Compliance:** <SOC 2, HIPAA, PCI-DSS, NIST, internal policy.>
- **Schedule / Budget:** <Deadlines, licensing caps, change freeze windows.>

### 4.2 Assumptions
| ID | Assumption | Impact if False | Owner to Confirm |
| :--- | :--- | :--- | :--- |
| ASM-01 | <Assumption statement> | <Impact> | <Role / Name> |

### 4.3 Dependencies
| ID | Dependency | Type (Upstream / Downstream) | Owner | Status |
| :--- | :--- | :--- | :--- | :--- |
| DEP-01 | <Service, team, firewall change, license> | <Upstream / Downstream> | <Team> | <Ready / Pending> |

---

## 5. Solution Architecture Overview

### 5.1 Architecture Diagram (Context & Logical View)
```mermaid
flowchart LR
    %% Quote node labels that contain parentheses or brackets
    User["User / Client"] --> Entry["Entry Point / Load Balancer"]
    Entry --> Core["Core Service / Component"]
    Core --> Data["Data / Downstream System"]
```

### 5.2 Architecture Principles & Alignment
- <Principle 1 — e.g., Zero Trust / Least Privilege, how this design satisfies it.>
- <Principle 2 — e.g., Infrastructure as Code & immutability.>
- <Principle 3 — e.g., High availability across fault domains.>

### 5.3 Transition / Target State Summary
| Aspect | Current State | Target State | Transition Approach |
| :--- | :--- | :--- | :--- |
| <Component / Flow> | <As-is> | <To-be> | <Cutover / Coexistence / Phased> |

---

## 6. Detailed Component & Interface Design

### 6.1 Component Inventory
| Component ID | Name / Resource | Platform / SKU / Version | Environment | Purpose | Owner |
| :--- | :--- | :--- | :--- | :--- | :--- |
| CMP-01 | `<resource-name>` | `<SKU / version>` | `<Prod>` | <Role> | <Team> |

### 6.2 Configuration Specifications
| Component ID | Setting / Parameter | Value | Rationale | Managed By (IaC / Portal / GPO) |
| :--- | :--- | :--- | :--- | :--- |
| CMP-01 | `<parameter>` | `<value>` | <Why> | <Terraform / Bicep / Ansible / Manual> |

### 6.3 Interface & Integration Contracts
| Interface ID | Source | Destination | Protocol / Port | Auth Method | Payload / Format | Failure Behavior |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| INT-01 | <Src> | <Dst> | <HTTPS / 443> | <mTLS / OAuth2 / Managed ID> | <JSON / DNS / SQL> | <Retry / Fail-closed / Alert> |

### 6.4 Key Request / Operational Flow
```mermaid
sequenceDiagram
    participant C as Client
    participant A as Component A
    participant B as Component B
    C->>A: Request
    A->>B: Forward / Query
    B-->>A: Response
    A-->>C: Result
```

---

## 7. Data, Networking & Capacity Design

### 7.1 Data Architecture, Classification & Retention
| Data Store / Artifact | Data Classification | Encryption (At Rest / In Transit) | Backup / Retention | Residency |
| :--- | :--- | :--- | :--- | :--- |
| <Store or `N/A`> | <Internal / Confidential> | <AES-256 / TLS 1.2+> | <Retention policy> | <Region> |

### 7.2 Network Topology, IP Addressing & Firewall Rules
| Rule ID | Source | Destination | Protocol / Port | Action | Direction | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| FW-01 | `<CIDR / Group>` | `<CIDR / Group>` | `<TCP/443>` | Allow | Inbound / Outbound | <Justification> |

- **VNet / Subnet / VLAN Allocation:** `<CIDR block, naming, reserved capacity>`
- **DNS Zones & Naming Convention:** `<FQDN patterns, private vs. public zones>`

### 7.3 Sizing, Capacity & Growth Planning
| Resource | Current Peak | Design Capacity (Headroom) | 12-Month Growth | Scaling Trigger / Method |
| :--- | :--- | :--- | :--- | :--- |
| <Metric / Tier> | <Value> | <Value (+X% buffer)> | <Projection> | <Auto-scale / Vertical / Alert> |

---

## 8. Security, Identity & Compliance Design

### 8.1 Authentication, Authorization & RBAC
| Identity / Role / Group | Scope | Permissions / Role | Privileged? (PAM/PIM) | Review Cadence |
| :--- | :--- | :--- | :--- | :--- |
| `<Group / Managed Identity>` | `<Scope>` | `<Least-privilege role>` | <Yes / No> | <Quarterly / Semi-annual> |

### 8.2 Secrets, Certificates & Key Management
- **Vault / Store:** `<Key Vault / CyberArk / Secrets Manager>`
- **Rotation Policy:** `<Interval and automated vs. manual process>`
- **Certificate Lifecycle:** `<CA, SANs, expiry alerting threshold>`

### 8.3 Security Controls & Threat Considerations
| Threat / Risk | Control Implemented | Standard Mapping (NIST CSF / CIS) | Residual Risk |
| :--- | :--- | :--- | :--- |
| <e.g., Unauthorized access> | <RBAC + MFA + Private Endpoint> | <PR.AA / CIS 5, 6> | Low |

### 8.4 Audit Logging & Compliance
- **Audit Events Captured:** <Auth, config changes, admin actions, traffic logs.>
- **Log Destination & Retention:** `<SIEM / Log Analytics workspace, retention days>`
- **Compliance Mapping:** <Control framework alignment or `N/A — no external compliance scope`.>

---

## 9. Reliability, Availability & BCDR Design

### 9.1 Availability & Redundancy Model
- **Target SLA / SLO:** `<e.g., 99.95%>`
- **Fault Domains / Zones / Regions:** <Multi-AZ, active-active, active-passive, quorum.>
- **Single Points of Failure (SPOFs) & Mitigations:** <List or "None after mitigation.">

### 9.2 Backup, Restore & Disaster Recovery (RTO / RPO)
| Scenario | RTO Target | RPO Target | Recovery Mechanism | Test Frequency |
| :--- | :--- | :--- | :--- | :--- |
| Component / Node Failure | <e.g., 15 min> | <e.g., 0 min> | <Automatic failover> | <Quarterly> |
| Regional / Site Outage | <e.g., 4 hr> | <e.g., 15 min> | <DR failover runbook> | <Annual> |

### 9.3 Failure Modes & Degradation Behavior
| Failure Mode | User / System Impact | Detection | Automated Recovery / Manual Action |
| :--- | :--- | :--- | :--- |
| <Failure mode> | <Impact> | <Alert / Probe> | <Response> |

---

## 10. Architecture Decision Records (ADRs)

| ADR ID | Decision Title | Status | Context & Drivers | Decision Made | Alternatives Rejected | Consequences / Trade-offs |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| ADR-001 | <Decision title> | <Accepted / Proposed / Superseded> | <Why needed> | <Chosen option> | <Option B (why rejected)> | <Pros and accepted cons> |

---

## 11. Deployment & Implementation Guide

### 11.1 Pre-Deployment Readiness Checklist
- [ ] Approved Change Request (`<CHG-XXXX>`) scheduled inside approved maintenance window.
- [ ] Required RBAC/PAM access verified on target subscriptions, clusters, or jump hosts.
- [ ] Firewall rules, DNS prerequisites, and upstream dependencies (`DEP-xx`) confirmed `Ready`.
- [ ] Current configuration/state backed up prior to modification.
- [ ] Monitoring alerts configured (maintenance suppression window prepared if applicable).
- [ ] Rollback artifacts staged and tested.

### 11.2 Deployment Method & Tooling
- **Primary Method:** <Terraform / Bicep / Ansible / PowerShell / CI/CD Pipeline>
- **Source Repository & Branch/Tag:** `<repo URL @ release tag>`
- **Execution Host / Runner:** `<CI runner or jump host>`
- **Required Tool Versions:** `<e.g., Terraform 1.x [verify], PowerShell 7.x>`

### 11.3 Ordered Deployment Phases
| Phase | Action Summary | Disruptive? | Impact | Est. Duration | Verification Gate |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | <Pre-checks & backup> | No | None | <X min> | <Gate check> |
| 2 | <Core build / config> | <No / **Yes**> | <Impact> | <X min> | <Gate check> |
| 3 | <Cutover / traffic shift> | **Yes** | <Brief blip / none> | <X min> | <Gate check> |

#### Phase 1 — <Title>
1. <Exact command, IaC step, or GUI clickpath.`>
   ```powershell
   # Verification command
   <command>
   ```
   **Expected result:** `<exact expected output>`

#### Phase 2 — <Title>
1. <Exact step. **Bold any destructive or disruptive action and state its impact.**>
   **Expected result:** `<exact expected output>`

### 11.4 Post-Deployment Cleanup & Cutover Tasks
- <Remove temporary firewall rules, stale DNS records, or elevated JIT access.>
- <Update CMDB / IPAM / asset inventory and mark as-built values finalized.>

---

## 12. Validation, Acceptance Testing & Rollback

### 12.1 Acceptance Test Plan
| Test ID | Traces To | Test Scenario | Exact Command / Steps | Expected Pass Criteria | Actual Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| VAL-01 | FR-01 | <Scenario> | `<command or step>` | <Pass criterion> | `[ ] Pass / [ ] Fail` |
| VAL-02 | NFR-01 | <Scenario> | `<command or step>` | <Pass criterion> | `[ ] Pass / [ ] Fail` |

### 12.2 Rollback / Backout Plan
- **Rollback Trigger Criteria:** <Explicit objective condition — e.g., any P1 validation failure or >X% error rate for Y minutes.>
- **Decision Authority:** <Change Owner / On-Call Lead>
- **Rollback Window / Point of No Return:** <Time or step after which forward-fix applies.>
- **Estimated Rollback Duration:** `<X minutes>`

| Step | Rollback Action | Command / Procedure | Verification |
| :--- | :--- | :--- | :--- |
| RB-01 | <Revert traffic / config> | `<exact command or restore step>` | <Expected restored state> |

---

## 13. Operations, Monitoring, Cost & Risks

### 13.1 Monitoring, Logging & Alerting
| Signal / Metric | Threshold | Severity | Destination / Alert Rule | Runbook Link |
| :--- | :--- | :--- | :--- | :--- |
| <Metric / Health probe> | <Threshold> | <P1 / P2 / P3> | <PagerDuty / Teams / SIEM> | <SOP link> |

### 13.2 Operational Handover & Support Model
- **Primary Support Tier / Team:** `<Team & Queue>`
- **Escalation Path:** `<Tier 1 -> Tier 2 -> Engineering On-Call -> Vendor>`
- **Routine Maintenance Cadence:** `<Patching, cert rotation, drift checks, DR drills>`
- **Associated SOPs / Runbooks:** `<SOP IDs and links>`

### 13.3 Estimated Cost / FinOps Summary
| Component / Tier | Billing Metric | Est. Monthly Cost (USD) | Notes / Optimization |
| :--- | :--- | :--- | :--- |
| <Item> | <Hourly / Per-query / Fixed> | `<$X [verify]>` | <Reservation / sizing note> |
| **Total Estimated** | — | **`<$X/mo>`** | <Confirm with pricing calculator> |

### 13.4 Open Issues, Risks & Technical Debt
| ID | Type (Issue / Risk / Debt) | Description | Likelihood / Impact | Mitigation / Action Plan | Owner | Due Date |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| RSK-01 | <Risk / TBD / Debt> | <Description> | <Med / High> | <Action> | <Name> | <YYYY-MM-DD> |

---

## 14. Approval, Sign-Off & Revision History

### 14.1 Design & Deployment Sign-Off
| Role | Name | Decision | Date | Comments |
| :--- | :--- | :--- | :--- | :--- |
| Author / Lead Architect | <Name> | `[ ] Approved` | `<YYYY-MM-DD>` | — |
| Security / Compliance | <Name> | `[ ] Approved` | `<YYYY-MM-DD>` | — |
| Operations / SRE | <Name> | `[ ] Approved` | `<YYYY-MM-DD>` | — |
| Business / Service Owner | <Name> | `[ ] Approved` | `<YYYY-MM-DD>` | — |

### 14.2 Revision History
| Version | Date | Author | Summary of Changes | Approved By |
| :--- | :--- | :--- | :--- | :--- |
| 0.1 | `<YYYY-MM-DD>` | `<Name>` | Initial draft for technical review | — |
| 1.0 | `<YYYY-MM-DD>` | `<Name>` | Approved baseline for deployment | `<Approver>` |
```
