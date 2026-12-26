# DDG-INFRA-001: Hybrid DNS Resolution (Azure DNS Private Resolver & On-Premises AD DNS)

> **Document Type:** Detailed Design & Deployment Guide (DDG)
> **Standards Baseline:** ISO/IEC/IEEE 42010 | IEEE 1016 | ISO/IEC/IEEE 29148 | TOGAF | NIST CSF 2.0 | ITIL 4
> **Note:** This is a reference example generated from the `ddg-generator` canonical template. Environment-specific values use `<PLACEHOLDER>` notation.

| Field | Value |
| :--- | :--- |
| **Document ID** | DDG-INFRA-001 |
| **Version** | 1.0 |
| **Status** | Approved (Example Baseline) |
| **Classification** | Internal |
| **Author(s)** | `<Name>`, Senior Systems Engineer |
| **Technical Owner** | Platform Infrastructure & Networking Team |
| **Business Owner** | `<Name>`, Director of IT Infrastructure |
| **Environment(s)** | Hub Production (`East US 2`) + On-Premises Active Directory Sites |
| **Target Go-Live / Effective Date** | `<YYYY-MM-DD>` |
| **Next Review Date** | `<YYYY-MM-DD + 12 months>` |
| **Related Change / Ticket / Repo** | `<CHG-XXXX>` / `https://github.com/<org>/infra-hub-dns` |

---

## 1. Executive Summary & Purpose

### 1.1 Business & Technical Context
Workloads deployed in Azure spoke virtual networks require reliable, low-latency DNS resolution for both Azure Private Link/Private DNS zones (`*.privatelink.*`) and on-premises Active Directory domains (`<corp.example.com>`). Currently, two IaaS Windows Server DNS forwarder VMs in the hub VNet handle forwarding, creating OS patching overhead, manual failover procedures, and single-zone risk.

### 1.2 Proposed Solution Summary
Replace the self-managed hub DNS forwarder VMs with a managed **Azure DNS Private Resolver** deployed in the hub VNet (`vnet-hub-eus2-001`) using dedicated inbound and outbound subnets, integrated with a DNS Forwarding Ruleset and existing on-premises Windows Server AD-integrated DNS conditional forwarders. The design eliminates VM patching on the DNS transit path while preserving split-horizon private resolution over ExpressRoute/Site-to-Site VPN.

### 1.3 Key Outcomes & Success Metrics
| Metric | Current State | Target State | Measurement Source |
| :--- | :--- | :--- | :--- |
| DNS forwarder OS patching hours/month | 4 hrs (2 IaaS VMs) | 0 hrs (PaaS managed) | IT Ops time log |
| Cross-premises DNS query latency (p95) | ~18 ms | < 20 ms | Azure Monitor / DNS diagnostics |
| Monthly DNS forwarding availability | 99.9% (single AZ VMs) | 99.95% (managed service) | Synthetic DNS probe |
| Infrastructure as Code coverage | 0% (portal/manual) | 100% (Terraform) | Git repository & CI drift check |

---

## 2. Scope, Stakeholders & Definitions

### 2.1 In Scope
- Deployment of Azure DNS Private Resolver in the `East US 2` hub VNet (`vnet-hub-eus2-001`).
- Dedicated `/28` inbound and outbound subnets delegated to `Microsoft.Network/dnsResolvers`.
- DNS Forwarding Ruleset linking spoke VNets to on-premises AD DNS servers for `<corp.example.com>`.
- On-premises Windows Server AD DNS conditional forwarders pointing Azure `privatelink.*` zones to the resolver inbound endpoint IP.
- Terraform automation, monitoring/alerting, validation, rollback, and operational handover.
- Decommissioning runbook note for legacy hub forwarder VMs (executed in a separate follow-up change).

### 2.2 Out of Scope
- Public internet DNS hosting (remains in existing public DNS provider).
- Redesign of ExpressRoute/VPN peering or BGP routing.
- Active Directory forest/domain DNS zone cleanup.
- Secondary region DR hub resolver deployment (tracked as a future phase in Section 13).

### 2.3 Stakeholders & Concerns
| Stakeholder / Role | Responsibility (R/A/C/I) | Primary Concerns |
| :--- | :--- | :--- |
| Director of IT Infrastructure | A | Availability, cost predictability, minimal outage risk |
| Senior Systems / Cloud Architect | R | Standards compliance, IaC repeatability, no routing loops |
| Information Security / SOC | C | Traffic inspection, DNS logging, zero public exposure |
| Network Engineering | C | CIDR allocation, NSG/firewall rules, ExpressRoute reachability |
| Active Directory Team | C | Conditional forwarder updates, AD replication of DNS zones |
| Operations / SRE / Service Desk | I | Monitoring alerts, escalation path, rollback clarity |

### 2.4 Glossary & Acronyms
| Term / Acronym | Definition |
| :--- | :--- |
| **DNS Private Resolver** | Managed Azure PaaS service providing inbound and outbound conditional DNS forwarding without IaaS VMs. |
| **Inbound Endpoint** | Private IP address inside Azure that receives DNS queries from on-premises DNS servers. |
| **Outbound Endpoint** | Private subnet-based egress interface used by Azure VNets to forward queries to on-premises DNS servers. |
| **Forwarding Ruleset** | Collection of domain-based forwarding rules linked to one or more Azure VNets. |
| **SPOF** | Single Point of Failure. |

### 2.5 Reference Documents
| ID | Document Title | Location / Link |
| :--- | :--- | :--- |
| REF-01 | Microsoft Learn: Azure DNS Private Resolver overview | https://learn.microsoft.com/en-us/azure/dns/dns-private-resolver-overview |
| REF-02 | Internal Cloud Networking & IPAM Standard | `<internal-wiki-url>/networking-standard` |
| REF-03 | Internal Change Management Policy | `<internal-wiki-url>/change-policy` |

---

## 3. Requirements & Traceability Matrix

### 3.1 Functional Requirements
| Req ID | Requirement Description | Priority (MoSCoW) | Source | Design Section | Test ID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| FR-01 | Azure spoke VNets shall resolve `<corp.example.com>` FQDNs via on-premises AD DNS. | Must | App / Cloud Teams | §6.2, §6.3 | VAL-01 |
| FR-02 | On-premises clients shall resolve Azure Private Link zones (`*.privatelink.blob.core.windows.net`, `*.privatelink.database.windows.net`, etc.) to private endpoint IPs. | Must | Security / App Teams | §6.2, §6.3 | VAL-02 |
| FR-03 | Forwarding rules shall prevent DNS forwarding loops between Azure and on-premises AD DNS. | Must | Network Eng | §6.2, §10 | VAL-03 |
| FR-04 | All Azure resolver resources, subnets, and rulesets shall be deployed via version-controlled Terraform. | Must | Platform Eng | §11.2, §11.3 | VAL-04 |

### 3.2 Non-Functional Requirements (NFRs)
| Req ID | Category | Target / SLA | Measurement Method | Design Section | Test ID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| NFR-01 | Availability | >= 99.95% monthly forwarding availability | Synthetic DNS query probe every 60 s | §9.1 | VAL-05 |
| NFR-02 | Performance | p95 cross-premises DNS latency < 20 ms | Probe latency metric in Log Analytics | §7.3 | VAL-06 |
| NFR-03 | Security | No public IP exposure; UDP/TCP 53 restricted to authorized CIDRs | NSG audit + Azure Policy check | §7.2, §8.3 | VAL-07 |
| NFR-04 | Maintainability | Zero OS-level patching on Azure DNS transit path | Resource inventory | §5.2 | VAL-04 |
| NFR-05 | Auditability | Resolver configuration changes logged in Azure Activity Log | SIEM / Log Analytics query | §8.4 | VAL-08 |

---

## 4. Constraints, Assumptions & Dependencies

### 4.1 Constraints
- **Technical:** Azure DNS Private Resolver inbound and outbound subnets must each be dedicated, delegated exclusively to `Microsoft.Network/dnsResolvers`, and sized between `/28` and `/24` (minimum 16 IPs). No other resources or private endpoints may share those subnets.
- **Technical:** Outbound endpoints cannot forward directly to `168.63.129.16` (Azure WireServer) or share overlapping target rules that loop back to the inbound endpoint.
- **Regulatory / Compliance:** Internal policy prohibits exposing TCP/UDP port 53 to the public internet.
- **Schedule / Budget:** Cutover must occur inside the approved Sunday 01:00–03:00 ET maintenance window.

### 4.2 Assumptions
| ID | Assumption | Impact if False | Owner to Confirm |
| :--- | :--- | :--- | :--- |
| ASM-01 | ExpressRoute circuit and on-premises firewall permit UDP/TCP 53 between hub resolver subnets and on-prem DCs. | Queries time out at cutover. | Network Eng |
| ASM-02 | Hub VNet `vnet-hub-eus2-001` has two contiguous unused `/28` CIDR blocks available. | Subnet creation fails; IPAM re-allocation required. | Network Eng |
| ASM-03 | All target Azure Private DNS zones are already linked to `vnet-hub-eus2-001`. | On-prem clients receive NXDOMAIN for unlinked zones. | Cloud Platform |

### 4.3 Dependencies
| ID | Dependency | Type (Upstream / Downstream) | Owner | Status |
| :--- | :--- | :--- | :--- | :--- |
| DEP-01 | Two `/28` subnets reserved in IPAM (`<10.10.2.0/28>`, `<10.10.2.16/28>`) | Upstream | Network Eng | Ready |
| DEP-02 | ExpressRoute / NVA firewall rules allowing UDP/TCP 53 | Upstream | Network Sec | Ready |
| DEP-03 | AD-integrated DNS conditional forwarder access on primary DC | Downstream | AD Team | Ready |
| DEP-04 | Legacy forwarder VM decommission (`CHG-FOLLOWUP`) | Downstream | Platform Ops | Pending |

---

## 5. Solution Architecture Overview

### 5.1 Architecture Diagram (Context & Logical View)
```mermaid
flowchart LR
    subgraph OnPrem["On-Premises Network"]
        ClientOP["On-Premises Clients"]
        ADNS["AD-Integrated DNS Servers (DC01 / DC02)"]
        ClientOP --> ADNS
    end

    subgraph AzureHub["Azure Hub VNet (vnet-hub-eus2-001)"]
        InEP["Resolver Inbound Endpoint (10.10.2.4)"]
        OutEP["Resolver Outbound Endpoint (10.10.2.16/28)"]
        Ruleset["DNS Forwarding Ruleset"]
        PrivDNS["Azure Private DNS Zones (*.privatelink.*)"]
        InEP --> PrivDNS
        Ruleset --> OutEP
    end

    subgraph AzureSpoke["Azure Spoke VNets"]
        SpokeVM["Spoke Workloads / PaaS Clients"]
    end

    ADNS -- "UDP/TCP 53 (privatelink.*)" --> InEP
    SpokeVM -- "Linked Ruleset" --> Ruleset
    OutEP -- "UDP/TCP 53 (corp.example.com)" --> ADNS
```

### 5.2 Architecture Principles & Alignment
- **Zero-VM Managed Transit:** Eliminates OS maintenance, patching windows, and host-level drift on the core DNS path.
- **Private-Only Exposure:** Inbound/outbound endpoints use RFC 1918 private IPs only; no public IPs are provisioned.
- **Infrastructure as Code:** Every Azure resource, subnet delegation, VNet link, and forwarding rule is declared in Terraform.

### 5.3 Transition / Target State Summary
| Aspect | Current State | Target State | Transition Approach |
| :--- | :--- | :--- | :--- |
| Azure-to-OnPrem forwarding | 2 IaaS Windows DNS VMs | DNS Private Resolver outbound endpoint + ruleset | Coexist during validation, then switch spoke VNet DNS/links |
| OnPrem-to-Azure forwarding | Conditional forwarder -> IaaS VM IPs | Conditional forwarder -> Inbound endpoint IP | Update AD conditional forwarders after `VAL-02` passes against new IP |
| Legacy forwarder VMs | Active | Stopped (7-day soak), then decommissioned | Follow-up change after stable cutover |

---

## 6. Detailed Component & Interface Design

### 6.1 Component Inventory
| Component ID | Name / Resource | Platform / SKU / Version | Environment | Purpose | Owner |
| :--- | :--- | :--- | :--- | :--- | :--- |
| CMP-01 | `snet-dns-inbound-eus2-001` | Azure Subnet `/28` (delegated) | Hub Prod | Hosts inbound endpoint | Network Eng |
| CMP-02 | `snet-dns-outbound-eus2-001` | Azure Subnet `/28` (delegated) | Hub Prod | Hosts outbound endpoint | Network Eng |
| CMP-03 | `dnspr-hub-eus2-001` | Azure DNS Private Resolver | Hub Prod | Core managed resolver | Platform Eng |
| CMP-04 | `in-ep-hub-eus2-001` | Inbound Endpoint (static IP `10.10.2.4`) | Hub Prod | Accepts on-prem queries | Platform Eng |
| CMP-05 | `out-ep-hub-eus2-001` | Outbound Endpoint | Hub Prod | Egresses Azure queries | Platform Eng |
| CMP-06 | `dnsfrs-hub-eus2-001` | DNS Forwarding Ruleset | Hub Prod | Routes `<corp.example.com>` | Platform Eng |
| CMP-07 | `<DC01 / DC02>` Conditional Forwarders | Windows Server AD DNS | On-Prem Prod | Forwards `privatelink.*` to Azure | AD Team |

### 6.2 Configuration Specifications
| Component ID | Setting / Parameter | Value | Rationale | Managed By |
| :--- | :--- | :--- | :--- | :--- |
| CMP-01 | Subnet Delegation | `Microsoft.Network/dnsResolvers` | Required by Azure platform | Terraform |
| CMP-02 | Subnet Delegation | `Microsoft.Network/dnsResolvers` | Required by Azure platform | Terraform |
| CMP-04 | Private IP Allocation | `Static` (`<10.10.2.4>`) | Prevents on-prem forwarder IP drift | Terraform |
| CMP-06 | Rule `corp-example-com` | Target IPs: `<10.20.1.10>:53`, `<10.20.1.11>:53` | Dual AD DCs for HA | Terraform |
| CMP-06 | VNet Links | Spoke VNets (`vnet-spoke-*`) — **do not link hub inbound subnet** | Prevents forwarding loops | Terraform |
| CMP-07 | Conditional Forwarder Zones | `privatelink.blob.core.windows.net`, `privatelink.database.windows.net` -> `<10.10.2.4>` | Forest-wide AD-integrated replication | PowerShell (`Add-DnsServerConditionalForwarderZone`) |

### 6.3 Interface & Integration Contracts
| Interface ID | Source | Destination | Protocol / Port | Auth Method | Payload / Format | Failure Behavior |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| INT-01 | On-prem AD DNS (`<10.20.1.0/24>`) | Inbound Endpoint (`<10.10.2.4>`) | UDP/TCP 53 | Private network + NSG allowlist | DNS Query | SERVFAIL after timeout; alert |
| INT-02 | Outbound Endpoint (`<10.10.2.16/28>`) | On-prem AD DNS (`<10.20.1.10>`, `<10.20.1.11>`) | UDP/TCP 53 | Private network + FW allowlist | DNS Query | Fallback to second DC IP |
| INT-03 | Spoke VNets | Azure Private DNS / Ruleset | Azure backbone | VNet Link | DNS Query | Managed HA fallback |

### 6.4 Key Request / Operational Flow
```mermaid
sequenceDiagram
    participant C as On-Prem Client
    participant DC as AD DNS (DC01)
    participant InEP as Resolver Inbound (10.10.2.4)
    participant PDNS as Azure Private DNS Zone

    C->>DC: Query storage01.privatelink.blob.core.windows.net
    DC->>InEP: Conditional forward (UDP/53)
    InEP->>PDNS: Lookup linked Private DNS zone
    PDNS-->>InEP: 10.30.4.12
    InEP-->>DC: 10.30.4.12
    DC-->>C: 10.30.4.12 (cached per TTL)
```

---

## 7. Data, Networking & Capacity Design

### 7.1 Data Architecture, Classification & Retention
`N/A — Stateless DNS forwarding service; no persistent application database is introduced.` Control-plane activity logs are classified as **Internal** and retained per Section 8.4.

### 7.2 Network Topology, IP Addressing & Firewall Rules
| Rule ID | Source | Destination | Protocol / Port | Action | Direction | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| FW-01 | `<10.20.1.10/32>`, `<10.20.1.11/32>` | `<10.10.2.4/32>` | UDP/TCP 53 | Allow | Inbound | On-prem AD DNS -> Azure inbound endpoint |
| FW-02 | `<10.10.2.16/28>` | `<10.20.1.10/32>`, `<10.20.1.11/32>` | UDP/TCP 53 | Allow | Outbound | Azure outbound endpoint -> On-prem AD DNS |
| FW-03 | `Any` | `<10.10.2.0/28>` | Any | Deny | Inbound | Explicit deny (least privilege) |

- **VNet / Subnet Allocation:** `vnet-hub-eus2-001` (`<10.10.0.0/16>`); inbound `<10.10.2.0/28>`, outbound `<10.10.2.16/28>`.
- **DNS Zones & Naming Convention:** `dnspr-<env>-<region>-<seq>`, `dnsfrs-<env>-<region>-<seq>`.

### 7.3 Sizing, Capacity & Growth Planning
| Resource | Current Peak | Design Capacity (Headroom) | 12-Month Growth | Scaling Trigger / Method |
| :--- | :--- | :--- | :--- | :--- |
| Resolver QPS | ~450 QPS | Platform-managed up to Azure DNS Private Resolver limits **[verify]** | +25% (~560 QPS) | Managed elastic scaling; add secondary resolver if approaching service limit |
| Forwarding Ruleset | 2 domains | Up to Azure ruleset limit (check current quota **[verify]**) | +5 domains | Split into additional rulesets if needed |

---

## 8. Security, Identity & Compliance Design

### 8.1 Authentication, Authorization & RBAC
| Identity / Role / Group | Scope | Permissions / Role | Privileged? (PAM/PIM) | Review Cadence |
| :--- | :--- | :--- | :--- | :--- |
| `SG-Azure-Network-Admins` | `rg-hub-dns-eus2-001` | Network Contributor (via PIM) | Yes (JIT 4 hr) | Quarterly |
| `sp-terraform-hub-dns` | `rg-hub-dns-eus2-001` | Custom DNS Resolver Contributor | Service Principal (OIDC) | Semi-annual |
| `SG-IT-Operations-ReadOnly` | `rg-hub-dns-eus2-001` | Reader | No | Semi-annual |

### 8.2 Secrets, Certificates & Key Management
- **Vault / Store:** `N/A — No application secrets or TLS certificates required for plain UDP/TCP 53 private DNS transit.` Terraform CI uses federated OIDC identity (no static client secret).
- **Rotation Policy:** Federated trust reviewed semi-annually.
- **Certificate Lifecycle:** `N/A — No certificates used by resolver endpoints.`

### 8.3 Security Controls & Threat Considerations
| Threat / Risk | Control Implemented | Standard Mapping (NIST CSF / CIS) | Residual Risk |
| :--- | :--- | :--- | :--- |
| Unauthorized DNS queries / spoofing | Private RFC 1918 endpoints only; explicit NSG/FW allowlist to AD DCs | PR.AC / CIS 12 | Low |
| Unauthorized config modification | PIM-gated RBAC + Terraform PR approval + branch protection | PR.AA / CIS 5, 6 | Low |
| Forwarding loop / DNS amplification | Strict separation of inbound vs. outbound rule targets; no hub self-link | PR.PT / CIS 13 | Low |

### 8.4 Audit Logging & Compliance
- **Audit Events Captured:** Azure Activity Log (create/update/delete on resolver, endpoints, rulesets, VNet links) and Windows DNS Server event logs on DCs.
- **Log Destination & Retention:** Central Log Analytics workspace (`<law-sec-prod-001>`), 90-day hot retention / 365-day archive.
- **Compliance Mapping:** Internal Cloud Baseline; supports SOC 2 change-control and logging controls.

---

## 9. Reliability, Availability & BCDR Design

### 9.1 Availability & Redundancy Model
- **Target SLA / SLO:** >= 99.95% monthly forwarding availability.
- **Fault Domains / Zones / Regions:** Managed Azure PaaS service deployed in zone-redundant region (`East US 2`). Two target on-premises AD DNS servers configured in the forwarding rule for active failover.
- **Single Points of Failure (SPOFs) & Mitigations:** Single-region hub resolver is an accepted Phase 1 SPOF for cross-premises resolution; mitigated by short rollback to legacy forwarder IPs during soak and tracked in `RSK-01` for secondary-region hub expansion.

### 9.2 Backup, Restore & Disaster Recovery (RTO / RPO)
| Scenario | RTO Target | RPO Target | Recovery Mechanism | Test Frequency |
| :--- | :--- | :--- | :--- | :--- |
| On-prem DC01 Failure | < 1 min | 0 | Automatic query retry to DC02 in forwarding rule | Quarterly |
| Resolver Config Deletion / Drift | < 15 min | 0 | Re-apply version-controlled Terraform state/code | Semi-annual |
| Regional Outage (`East US 2`) | `[TBD]` | 0 | Failover to future secondary-region resolver (`RSK-01`) | Annual |

### 9.3 Failure Modes & Degradation Behavior
| Failure Mode | User / System Impact | Detection | Automated Recovery / Manual Action |
| :--- | :--- | :--- | :--- |
| ExpressRoute outage | Cross-prem queries time out | ExpressRoute & DNS probe P1 alert | Fail over to secondary WAN/VPN path |
| Misconfigured forwarding rule | NXDOMAIN or SERVFAIL for target domain | Synthetic DNS probe failure | Roll back Terraform commit & re-apply |

---

## 10. Architecture Decision Records (ADRs)

| ADR ID | Decision Title | Status | Context & Drivers | Decision Made | Alternatives Rejected | Consequences / Trade-offs |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| ADR-001 | Use Azure DNS Private Resolver over IaaS Windows DNS VMs | Accepted | Two hub DNS VMs require patching, monitoring, and manual HA | Managed Azure DNS Private Resolver | Keep IaaS Windows DNS VMs (high ops overhead); Linux BIND VMs (adds unsupported OS) | Zero OS patching; small ongoing monthly PaaS endpoint fee |
| ADR-002 | Use static IP on inbound endpoint | Accepted | On-prem AD conditional forwarders require stable target IPs | Static private IP `<10.10.2.4>` | Dynamic IP (risks breaking on-prem forwarding after recreation) | Slightly tighter IPAM reservation |
| ADR-003 | Retain single-region resolver for Phase 1 | Accepted | Secondary DR region hub VNet not yet deployed | Single-region `East US 2` now; track `RSK-01` for Phase 2 | Delay project until DR region built (unacceptable schedule slip) | Regional outage remains an accepted temporary risk |

---

## 11. Deployment & Implementation Guide

### 11.1 Pre-Deployment Readiness Checklist
- [ ] Approved Change Request (`<CHG-XXXX>`) scheduled for Sunday 01:00–03:00 ET.
- [ ] PIM elevation verified for `SG-Azure-Network-Admins` and AD DNS admin access confirmed.
- [ ] IPAM subnets (`<10.10.2.0/28>`, `<10.10.2.16/28>`) and firewall rules (`FW-01`, `FW-02`) confirmed `Ready`.
- [ ] Current on-premises conditional forwarder configuration exported to backup CSV/JSON.
- [ ] Legacy hub DNS VM IP addresses recorded for instant rollback.
- [ ] Synthetic DNS probe configured and maintenance alert suppression armed.

### 11.2 Deployment Method & Tooling
- **Primary Method:** Terraform (`azurerm` provider) via GitHub Actions CI/CD + PowerShell 7.x for AD DNS conditional forwarders.
- **Source Repository & Branch/Tag:** `https://github.com/<org>/infra-hub-dns` @ `v1.0.0`
- **Execution Host / Runner:** GitHub Actions self-hosted runner (Azure) + domain-joined jump host `<jump-mgmt-01>`.
- **Required Tool Versions:** Terraform `1.10+` **[verify]**, PowerShell `7.x`, `DnsServer` RSAT module.

### 11.3 Ordered Deployment Phases
| Phase | Action Summary | Disruptive? | Impact | Est. Duration | Verification Gate |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Export existing on-prem conditional forwarders & run `terraform plan` | No | None | 10 min | Backup file created; plan shows only additive creates |
| 2 | Apply Terraform to create subnets, resolver, endpoints, and ruleset | No | None | 15 min | Endpoints report `Succeeded`; inbound IP `<10.10.2.4>` |
| 3 | Test new resolver directly before cutover | No | None | 10 min | `VAL-01` and `VAL-02` pass against `<10.10.2.4>` |
| 4 | **Update on-prem AD conditional forwarders & link spoke VNets** | **Yes** | Brief DNS cache transition (< 60 s) | 15 min | All `VAL-01` through `VAL-08` pass |

#### Phase 1 — Backup & Plan
1. On `<jump-mgmt-01>`, export existing conditional forwarders:
   ```powershell
   Get-DnsServerZone -ComputerName "<DC01>" |
       Where-Object { $_.ZoneType -eq "Forwarder" } |
       Select-Object ZoneName, MasterServers |
       Export-Csv -Path ".\backup-forwarders-$(Get-Date -Format yyyyMMdd).csv" -NoTypeInformation
   ```
   **Expected result:** Backup CSV created containing all existing `privatelink.*` zones and legacy master server IPs.
2. Run `terraform plan -out=tfplan` in CI/CD and verify zero unexpected destroys/replacements.

#### Phase 2 — Provision Resolver via Terraform
1. Apply the saved plan (`terraform apply tfplan`).
   **Expected result:** `dnspr-hub-eus2-001`, `in-ep-hub-eus2-001` (`<10.10.2.4>`), `out-ep-hub-eus2-001`, and `dnsfrs-hub-eus2-001` all show provisioning state `Succeeded`.

#### Phase 3 — Pre-Cutover Direct Query Test
1. From `<jump-mgmt-01>`, query the new inbound endpoint directly before altering AD DNS:
   ```powershell
   Resolve-DnsName -Name "<storage01.privatelink.blob.core.windows.net>" -Server "<10.10.2.4>"
   ```
   **Expected result:** Returns the expected Private Endpoint RFC 1918 IP address (no timeout/NXDOMAIN).

#### Phase 4 — Cutover On-Premises Conditional Forwarders & Spoke Links
1. **Disruptive step — updates forest-wide AD DNS forwarding target.** Execute on `<DC01>` for each in-scope `privatelink.*` zone:
   ```powershell
   Set-DnsServerConditionalForwarderZone -Name "privatelink.blob.core.windows.net" -MasterServers "<10.10.2.4>" -PassThru
   ```
   **Expected result:** `MasterServers` updates to `<10.10.2.4>` and replicates across AD DCs.
2. Enable forwarding ruleset VNet links to spoke VNets via Terraform (`link_spokes = true`) and execute Section 12.1 acceptance tests.

### 11.4 Post-Deployment Cleanup & Cutover Tasks
- Keep legacy hub forwarder VMs powered on (idle) for a 7-day soak period, then decommission under `<CHG-FOLLOWUP>`.
- Update CMDB, IPAM, and network architecture diagrams with deployed endpoint IP `<10.10.2.4>`.
- Remove temporary PIM elevation.

---

## 12. Validation, Acceptance Testing & Rollback

### 12.1 Acceptance Test Plan
| Test ID | Traces To | Test Scenario | Exact Command / Steps | Expected Pass Criteria | Actual Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| VAL-01 | FR-01 | Spoke VM resolves on-prem AD FQDN | `Resolve-DnsName <server01.corp.example.com>` from spoke VM | Returns valid on-prem IP | `[ ] Pass / [ ] Fail` |
| VAL-02 | FR-02 | On-prem client resolves Private Link FQDN | `Resolve-DnsName <storage01.privatelink.blob.core.windows.net>` | Returns Private Endpoint IP | `[ ] Pass / [ ] Fail` |
| VAL-03 | FR-03 | No forwarding loops detected | Query nonexistent record; check resolver & DC latency/QPS | Immediate NXDOMAIN (< 50 ms), no QPS spike | `[ ] Pass / [ ] Fail` |
| VAL-04 | FR-04, NFR-04 | Terraform drift check | `terraform plan -detailed-exitcode` | Exit code `0` (no drift) | `[ ] Pass / [ ] Fail` |
| VAL-05 | NFR-01 | Synthetic probe uptime | Review probe results over 15-min post-cutover window | 100% success | `[ ] Pass / [ ] Fail` |
| VAL-06 | NFR-02 | Query latency check | Measure 20 consecutive lookups | p95 < 20 ms | `[ ] Pass / [ ] Fail` |
| VAL-07 | NFR-03 | No public IP / NSG audit | Inspect resolver NIC/subnet NSG | RFC 1918 only; only `FW-01`/`FW-02` allow 53 | `[ ] Pass / [ ] Fail` |
| VAL-08 | NFR-05 | Activity log ingestion | Query Azure Activity Log in `<law-sec-prod-001>` | Deploy events visible in workspace | `[ ] Pass / [ ] Fail` |

### 12.2 Rollback / Backout Plan
- **Rollback Trigger Criteria:** Any `VAL-01`, `VAL-02`, or `VAL-03` failure unresolved within 10 minutes, OR > 2% DNS SERVFAIL/timeout rate sustained for 5 minutes.
- **Decision Authority:** Change Owner / On-Call Infrastructure Lead.
- **Rollback Window / Point of No Return:** Fully reversible during the entire 7-day soak period (while legacy forwarder VMs remain running).
- **Estimated Rollback Duration:** `< 10 minutes`

| Step | Rollback Action | Command / Procedure | Verification |
| :--- | :--- | :--- | :--- |
| RB-01 | Revert on-prem conditional forwarders to legacy VM IPs | `Set-DnsServerConditionalForwarderZone -Name "<zone>" -MasterServers "<legacy-vm-ip-1>","<legacy-vm-ip-2>"` | `Get-DnsServerZone` shows legacy IPs; `VAL-02` passes |
| RB-02 | Detach spoke VNet links from new ruleset | Revert PR and run `terraform apply` with `link_spokes = false` | `VAL-01` succeeds via legacy forwarder VMs |
| RB-03 | Confirm DNS stability | Re-run synthetic probe and verify 0% SERVFAIL | Alert clears |

---

## 13. Operations, Monitoring, Cost & Risks

### 13.1 Monitoring, Logging & Alerting
| Signal / Metric | Threshold | Severity | Destination / Alert Rule | Runbook Link |
| :--- | :--- | :--- | :--- | :--- |
| Synthetic DNS probe failure (on-prem -> Azure) | 2 consecutive failures | P1 | On-Call Pager / Teams | `<SOP-NET-014>` |
| Synthetic DNS probe failure (Azure -> on-prem) | 2 consecutive failures | P1 | On-Call Pager / Teams | `<SOP-NET-014>` |
| DNS query latency p95 | > 50 ms for 10 min | P2 | Platform Queue / Email | `<SOP-NET-015>` |
| Resolver endpoint provisioning state != `Succeeded` | Any change | P1 | Cloud Ops Alert | `<SOP-NET-016>` |

### 13.2 Operational Handover & Support Model
- **Primary Support Tier / Team:** Platform Infrastructure & Networking (`Tier 2`).
- **Escalation Path:** Service Desk (Tier 1) -> Platform Networking (Tier 2) -> Cloud Architecture On-Call -> Microsoft Support Premier.
- **Routine Maintenance Cadence:** Quarterly RBAC review, semi-annual Terraform drift audit, annual DR tabletop review.
- **Associated SOPs / Runbooks:** `<SOP-NET-014>` (DNS Resolution Failure), `<SOP-NET-015>` (Adding Conditional Forwarder Rules).

### 13.3 Estimated Cost / FinOps Summary
| Component / Tier | Billing Metric | Est. Monthly Cost (USD) | Notes / Optimization |
| :--- | :--- | :--- | :--- |
| Inbound Endpoint (x1) | Per endpoint/month | `~$180 [verify]` | Confirm current `East US 2` retail pricing |
| Outbound Endpoint (x1) | Per endpoint/month | `~$180 [verify]` | Confirm current `East US 2` retail pricing |
| Forwarding Ruleset (x1) | Per ruleset/month | `~$1 [verify]` | Negligible rule count |
| Offset: Decommission 2x IaaS DNS VMs | VM + disk savings | `~-$140 to -$300 [verify]` | Realized after 7-day soak |
| **Total Estimated Net** | — | **`~$60 to $220/mo net [verify]`** | Confirm in Azure Pricing Calculator |

### 13.4 Open Issues, Risks & Technical Debt
| ID | Type (Issue / Risk / Debt) | Description | Likelihood / Impact | Mitigation / Action Plan | Owner | Due Date |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| RSK-01 | Risk | Single-region resolver (`East US 2`) has no secondary-region failover yet. | Low / High | Track secondary-region hub resolver deployment in Phase 2 project. | Cloud Architect | `<YYYY-MM-DD + 90d>` |
| DEBT-01 | Debt | Legacy hub DNS VMs remain idle for 7-day soak post-cutover. | Low / Low | Execute `<CHG-FOLLOWUP>` decommission ticket after soak completes. | Platform Ops | `<YYYY-MM-DD + 7d>` |

---

## 14. Approval, Sign-Off & Revision History

### 14.1 Design & Deployment Sign-Off
| Role | Name | Decision | Date | Comments |
| :--- | :--- | :--- | :--- | :--- |
| Author / Lead Architect | `<Name>` | `[ ] Approved` | `<YYYY-MM-DD>` | Example baseline ready for review |
| Security / Compliance | `<Name>` | `[ ] Approved` | `<YYYY-MM-DD>` | — |
| Operations / SRE | `<Name>` | `[ ] Approved` | `<YYYY-MM-DD>` | — |
| Business / Service Owner | `<Name>` | `[ ] Approved` | `<YYYY-MM-DD>` | — |

### 14.2 Revision History
| Version | Date | Author | Summary of Changes | Approved By |
| :--- | :--- | :--- | :--- | :--- |
| 0.1 | `<YYYY-MM-DD>` | `<Name>` | Initial draft for technical review | — |
| 1.0 | `<YYYY-MM-DD>` | `<Name>` | Approved baseline for deployment | `<Approver>` |
