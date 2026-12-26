# DDG Standards Compliance Checklist

> Internal verification guide mapping every section of the canonical DDG template to recognized engineering, architecture, security, and operational standards.

## Contents

- Standards Referenced
- Section-to-Standard Traceability
- Silent Pre-Delivery Verification Checklist

## Standards Referenced

| Standard | Full Scope | How Applied in the DDG |
| :--- | :--- | :--- |
| **ISO/IEC/IEEE 42010** | Architecture Description | Metadata, stakeholders & concerns, viewpoints, architecture decisions/rationale, sign-off. |
| **IEEE 1016** | Software / System Design Description (SDD) | Context, composition, interfaces, data, networking, and behavioral/sequence views. |
| **ISO/IEC/IEEE 29148** | Requirements Engineering | Numbered functional (`FR-xx`) and non-functional (`NFR-xx`) requirements traced to design sections and test IDs. |
| **TOGAF** | Architecture Development Method (ADM) | Current-to-target transition summary, architecture principles, constraints, assumptions, and dependencies. |
| **NIST CSF 2.0 / CIS Controls v8** | Cybersecurity & Hardening | RBAC/least privilege, PAM/JIT, encryption, key/secret rotation, threat controls, audit logging. |
| **ITIL 4** | Service Transition & Operations | Pre-deployment readiness, change/release steps, acceptance testing, rollback, monitoring, handover, cost/risk tracking. |

## Section-to-Standard Traceability

| DDG Section | Must-Have Artifacts | Mapped Standards |
| :--- | :--- | :--- |
| **Control Block** | Document ID, Version, Status, Classification, Owners, Effective & Review dates, Change/Repo link | ISO/IEC/IEEE 42010, ITIL 4 |
| **1. Executive Summary** | Problem statement, proposed solution summary, measurable baseline vs. target outcomes | ISO/IEC/IEEE 42010, TOGAF |
| **2. Scope & Stakeholders** | Explicit In/Out of Scope, RACI stakeholder table with concerns, glossary, reference docs | ISO/IEC/IEEE 42010, IEEE 1016 |
| **3. Requirements & Traceability** | Numbered `FR-xx` and `NFR-xx` rows mapped to both a design section (`§x.y`) and a test ID (`VAL-xx`) | ISO/IEC/IEEE 29148 |
| **4. Constraints, Assumptions & Dependencies** | Technical/regulatory/budget constraints; assumptions with impact-if-false; upstream/downstream dependencies with status | ISO/IEC/IEEE 42010, TOGAF |
| **5. Solution Architecture Overview** | Mermaid Context/Logical diagram, architecture principles, current-to-target transition table | ISO/IEC/IEEE 42010, IEEE 1016, TOGAF |
| **6. Detailed Component & Interface Design** | Component inventory, config table (with IaC/tool source), interface contract table, Mermaid sequence/flow diagram | IEEE 1016 |
| **7. Data, Networking & Capacity Design** | Data classification/encryption/retention, CIDR/DNS/firewall rule table, peak vs. headroom sizing & growth | IEEE 1016, Well-Architected |
| **8. Security, Identity & Compliance** | Least-privilege RBAC table, secrets/cert vault & rotation, threat/control mapping, SIEM/audit logging | NIST CSF 2.0, CIS Controls |
| **9. Reliability, Availability & BCDR** | SLA/SLO, fault domains & SPOFs, explicit RTO/RPO table with DR test cadence, failure modes & degradation | Well-Architected, ITIL 4 |
| **10. Architecture Decision Records (ADRs)** | Decision title, status, context, chosen option, rejected alternatives + reasons, trade-offs | ISO/IEC/IEEE 42010 |
| **11. Deployment & Implementation Guide** | Readiness checklist, IaC/tooling/versions, phased steps with **bold** disruptive warnings, verification gate per phase, cleanup | ITIL 4 Release & Change |
| **12. Validation, Acceptance & Rollback** | Acceptance test table traced back to `FR-xx`/`NFR-xx`; rollback triggers, authority, point of no return, exact backout steps | ITIL 4, IEEE 1016 |
| **13. Operations, Monitoring, Cost & Risks** | Alert thresholds/severity/runbooks, support tier & escalation, monthly cost estimate, open risks/TBDs/debt | ITIL 4, FinOps |
| **14. Approval & Revision History** | Role-based sign-off table, versioned revision history | ISO/IEC/IEEE 42010, ITIL 4 |

## Silent Pre-Delivery Verification Checklist

Check every item internally before delivering a DDG (do not print this checklist):

- [ ] All 14 numbered sections and the Document Control block are present in exact order with canonical titles.
- [ ] Every `FR-xx` and `NFR-xx` requirement maps to a design section and a `VAL-xx` test in Section 12.
- [ ] Both required Mermaid diagrams (architecture `flowchart` and operational `sequenceDiagram`/`flowchart`) are included with quoted labels for special characters.
- [ ] Unknown environment values use `<PLACEHOLDER>`; inferred details use `[ASSUMED — confirm]`; unresolved items appear as `[TBD]` in Section 13.
- [ ] Version-sensitive SKUs, limits, commands, and prices are verified or marked `[verify]`.
- [ ] Destructive or downtime-causing deployment steps are **bolded** with their impact.
- [ ] Rollback includes objective trigger criteria, decision authority, point of no return, and executable backout steps.
- [ ] Security covers RBAC, PAM/JIT (if privileged), secrets/certificates, encryption in transit/at rest, and audit logging.
- [ ] BCDR includes explicit RTO/RPO targets and a test cadence.
- [ ] Non-applicable subsections retain their heading with `N/A — <reason>` rather than being silently deleted.
