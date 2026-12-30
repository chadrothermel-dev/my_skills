# IT Project Management — Documentation Templates

Detailed templates for the 7-document Required Documentation Suite referenced by `SKILL.md`. Replace all `[PLACEHOLDER]` and `<PLACEHOLDER>` fields with actual project inputs before delivery.

---

## 01 — Project One-Sheet (Executive Brief)

```markdown
# Project One-Sheet: [Project Name]
**Date:** [YYYY-MM-DD] | **Sponsor:** [Name/Title] | **PM:** [Name] | **Status:** Proposed / Kickoff

## The Problem
[2–3 sentences: current pain point, risk, manual effort, or compliance gap.]

## Proposed Solution
[2–3 sentences: what we are building/changing and how it solves the problem.]

## Expected Outcomes & Success Metrics
| Metric | Current Baseline | Target | How Measured |
| :--- | :--- | :--- | :--- |
| [e.g., Execution time] | [Manual baseline] | [Target SLO] | [Log/ITSM] |

## Snapshot
- **Timeline:** [X weeks] ([Start] → [Go-Live])
- **Estimated Cost / Effort:** [Hours / $ — mark assumptions]
- **Methodology:** [Hybrid / Agile / Waterfall]
- **Top 3 Risks:** [Risk 1], [Risk 2], [Risk 3]

## Decision / Ask
- [Approve Charter & Scope] | [Assign resources] | [Reserve CAB window]
```

---

## 02 — Project Charter Template

```markdown
# Project Charter: [Project Name]
**Project Sponsor:** [Name/Title] | **Project Manager:** [Name] | **Tech Lead:** [Name]
**Date:** [YYYY-MM-DD] | **Version:** 1.0

## Business Justification
[Why are we doing this? ROI, security/risk reduction, compliance, EOL.]

## Objectives & Success Criteria
- [Measurable objective 1]
- [Measurable objective 2]

## Scope
- **IN Scope:** [Explicit inclusions]
- **OUT of Scope:** [Explicit exclusions to prevent scope creep]

## High-Level Milestones
| # | Milestone | Target Date / Week | Exit Criteria / Gate |
| :--- | :--- | :--- | :--- |
| 1 | [Milestone 1] | [Week X / YYYY-MM-DD] | [Gate approval] |

## Budget & Resource Estimate
[Labor hours, software/cloud/hardware costs, contingency buffer. Label estimates as assumptions.]

## Key Assumptions, Constraints & Dependencies
- **Assumptions:** [List]
- **Constraints:** [Freeze windows, compliance, budget]
- **Dependencies:** [Upstream teams, APIs, vendors, HR/InfoSec]

## Authorization & Sign-Off
| Role | Name | Signature / Approval | Date |
| :--- | :--- | :--- | :--- |
| Project Sponsor | `<SPONSOR_NAME>` | _________________ | `<DATE>` |
| IT / Security Lead | `<SEC_LEAD>` | _________________ | `<DATE>` |
| Project Manager | `<PM_NAME>` | _________________ | `<DATE>` |
```

---

## 03 — Gantt Chart & Schedule Template

> **Mermaid Rendering Note:** Do **not** use `mermaid gantt` blocks in renderers that only support `flowchart LR` / `flowchart TD`, `sequenceDiagram`, `stateDiagram`, `classDiagram`, `erDiagram`, and `xychart-beta`. Always provide **both**:
> 1. A **Visual Markdown Gantt Table** with week-by-week bars (`██` active, `◆` milestone, `░░` buffer/hypercare), and
> 2. A **Mermaid `flowchart LR`** showing phase dependencies and the **Critical Path**.

```markdown
# Project Schedule & Gantt Chart: [Project Name]
**Start:** [YYYY-MM-DD] | **Target Go-Live:** [YYYY-MM-DD] | **Duration:** [X weeks]

## Visual Gantt Chart
| ID | Task / Phase | Owner | Dur. | Depends On | W1 | W2 | W3 | W4 | W5 | W6 | W7 | W8 |
| :--- | :--- | :--- | :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| 1.1 | Discovery & Requirements | PM/SE | 1w | — | `██` | | | | | | | |
| 1.2 | Architecture & Security Gate | SE/Sec | 1w | 1.1 | | `██◆` | | | | | | |
| 2.1 | Core Build (Sprint 1) | SE | 2w | 1.2 | | | `██` | `██` | | | | |
| 3.1 | Integrations & UAT (Sprint 2) | SE/QA | 2w | 2.1 | | | | | `██` | `██◆` | | |
| 4.1 | Pilot, CAB & Prod Cutover | PM/CAB | 1w | 3.1 | | | | | | | `██◆` | |
| 5.1 | Hypercare & ITIL Handover | Ops/SD | 1w | 4.1 | | | | | | | | `░░◆` |

Legend: `██` Active Work | `░░` Hypercare/ELS | `◆` Milestone Gate

## Dependency & Critical Path Diagram
```mermaid
flowchart LR
    A["1.1 Discovery (W1)"] --> B["1.2 Design Gate (W2)"]
    B --> C["2.1 Core Build (W3-W4)"]
    C --> D["3.1 Integration & UAT (W5-W6)"]
    D --> E["4.1 Pilot & CAB Cutover (W7)"]
    E --> F["5.1 Hypercare & Handover (W8)"]
```
**Critical Path:** `1.1 → 1.2 → 2.1 → 3.1 → 4.1 → 5.1` (Zero slack on gate transitions; maintain 1-week contingency buffer if vendor/CAB dates slip.)
```

---

## 04 — Technical Design Documentation Template (HLD / LLD)

```markdown
# Technical Design Document: [Project Name]
**Version:** 1.0 | **Author:** [Name] | **Reviewers:** [InfoSec, Cloud, Ops] | **Status:** Draft / Approved

## 1. Overview & Architecture Goals
[Summary of design principles: least privilege, idempotency, observability, fault tolerance.]

## 2. Current State vs. Target State
| Dimension | Current State | Target State |
| :--- | :--- | :--- |
| Workflow / Trigger | [Manual / ad-hoc] | [Automated / event-driven] |
| Security / Auth | [Shared creds / elevated] | [Managed Identity / RBAC] |

## 3. Architecture & Data Flow Diagram
(Include a valid Mermaid `flowchart LR` or `sequenceDiagram` showing components, trust boundaries, APIs, and logs.)

## 4. Component & Integration Specifications
[List systems, scripts/runbooks, APIs, webhooks, OU/resource paths using `<PLACEHOLDER>` notation.]

## 5. Security, Identity & Compliance Controls
- Authentication / authorization model (least-privilege RBAC, cert/Managed Identity, no hardcoded secrets)
- Exception handling (VIP, legal hold, break-glass accounts)
- Audit logging & retention destination (`<SIEM / LOG_ANALYTICS>`)

## 6. Non-Functional Requirements (NFRs)
- Availability / SLO, performance/throughput, error handling/retries, monitoring & alerting thresholds.

## 7. Disruptive Steps, Validation & Rollback
- Call out **destructive/irreversible actions in bold** with pre-flight guards.
- Pre-change backup/snapshot step, post-change validation checks, and step-by-step rollback procedure (with RTO).
```

---

## 05 — WBS, RACI Matrix & Risk Register

### RACI Matrix Rules
- **Responsible (R):** Does the work. (At least one R per task.)
- **Accountable (A):** Owns the outcome. (Exactly ONE A per task.)
- **Consulted (C):** Provides input before work begins. Two-way communication.
- **Informed (I):** Kept up-to-date. One-way communication.

### Risk Register Template
| Risk ID | Description | Probability (1-5) | Impact (1-5) | Score (P×I) | Mitigation Strategy | Owner | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| R-01 | ISP circuit delivery delayed by 4 weeks | 3 | 5 | 15 | Order 4G backup router; escalate with ISP account rep | N. Engineer | Open |
| R-02 | Legacy app incompatible with Win Server 2025 | 4 | 4 | 16 | Perform compatibility testing in sandbox; secure vendor support | SysAdmin | Mitigated |

---

## 06 — ITIL 4 Transition & CAB Record

1. **Change ID & Title:** CHG001234 - Core Switch Firmware Upgrade
2. **Business Justification:** Patch CVE-202X-XXXX (CVSS 9.8)
3. **Impact & Risk:** High risk, Network outage for 15 mins during failover.
4. **Implementation Plan:** Step-by-step commands/scripts.
5. **Validation Plan:** Ping tests, BGP neighbor verification.
6. **Back-out Plan:** Rollback firmware via TFTP (Time required: 30 mins).
7. **Operational Handover:** CMDB CI updates, KEDB entries, SLAs/SLOs, hypercare window, and Service Desk runbook links.

---

## 07 — Executive Status Report Template (Weekly/Monthly)

```markdown
# Executive Status: [Project Name] - [Date]
**Overall Health:** [🟢 GREEN / 🟡 AMBER / 🔴 RED] (If Amber/Red, state immediately why)
**Schedule:** [Status] | **Budget:** [Status] | **Resources:** [Status]

**Accomplishments This Period:**
- [Bullet 1]
**Planned for Next Period:**
- [Bullet 1]
**Key Risks / Blockers (Needs Executive Action):**
- [Blocker 1] - Action Requested: [Specific ask]
```
