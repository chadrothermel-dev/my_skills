# My Skills Repository

A curated library of **75** AI agent skills for enterprise systems engineering, identity, observability, security, communication, and personal productivity. Each skill follows the open `SKILL.md` standard and works across **Google Gemini**, **Microsoft Copilot**, and **Claude**. Most skills are converted and audited versions of prompts from [`my_prompts`](https://github.com/chadrothermel-dev/my_prompts) — see **[AUDIT.md](AUDIT.md)** for what was fixed and why.

---

## Quick Start

**Option A — Google Gemini & Microsoft Copilot (direct `.zip` download):**

Click any **[ZIP]** link in the tables below to download `dist/<skill>.zip` directly (`SKILL.md` at the archive root, ready for upload):

- **Google Gemini:** open [gemini.google.com](https://gemini.google.com) → **Menu → Customize → Skills → Create → Upload** and select the `.zip` file.
- **Microsoft Copilot (Copilot Studio / Agent Builder / Cowork):** open your agent → **Skills → Add skill → Upload a skill** and select the `.zip` file.

**Option B — Claude Code plugin (all skills, auto-updates):**

```bash
/plugin marketplace add chadrothermel-dev/my_skills
```

```bash
/plugin install my-skills@my-skills
```

Skills are then available as `/my-skills:<skill-name>` and load automatically when your request matches a skill's description.

**Option C — copy into your personal skills folder (Windows / macOS / Linux):**

```powershell
git clone https://github.com/chadrothermel-dev/my_skills.git; cd my_skills; ./install.ps1
```

Install a subset with `./install.ps1 -Skills vmware-vsphere,windows-server`. On macOS/Linux use `./install.sh` (optionally followed by skill names).

**Option D — claude.ai:** claude.ai expects a wrapper folder (`<skill>/SKILL.md`) inside the zip. Build Claude-formatted zips with `./install.ps1 -Zip -Format Folder` (or `python tools/pack_zips.py --format folder --out dist-claude`), then upload under **Settings → Capabilities → Skills**.

> [!TIP]
> **Combine skills for maximum impact.** Agents can load several skills in one conversation — see [Recommended Skill Combinations](#recommended-skill-combinations).

---

## 🆕 Latest Additions & Updates

| Date | Change | Skill | Highlights |
| :--- | :--- | :--- | :--- |
| **2026-12-30** | **Added** | **[Exhaustive Root Cause Analysis (RCA) Investigator](skills/root-cause-analysis/SKILL.md)** (`/root-cause-analysis`) | Elimination-based 6-phase RCA loop with Kepner-Tregoe IS/IS NOT, 9-layer MECE fault tree, live hypothesis ledger, counterfactual verification gates, multi-branch 5 Whys, compact active turns, full final report, and 7-domain quick reference (`references/domain-quick-reference.md`). |
| **2026-12-29** | **Added** | **4 new skills** | Added **[Second Brain & PKM Architect](skills/second-brain-pkm/SKILL.md)** (`/second-brain-pkm`), **[High School Homework & Study Tutor](skills/homework-tutor/SKILL.md)** (`/homework-tutor`), **[Frontend UI/UX & Dashboard Architect](skills/frontend-ui-architect/SKILL.md)** (`/frontend-ui-architect`), and **[Homelab, SBC & Edge Automation Engineer](skills/homelab-sbc-ops/SKILL.md)** (`/homelab-sbc-ops`). |
| **2026-12-26** | **Added** | **[DDG Generator (Detailed Design & Deployment Guide)](skills/ddg-generator/SKILL.md)** (`/ddg-generator`) | Locked 14-section Detailed Design & Deployment Guide combining IEEE 1016 / ISO/IEC/IEEE 42010 architecture design with ITIL 4 deployment, validation, rollback, and handover. |
| **2026-12-26** | **Consolidated** | **4 skills merged into existing skills** | Merged `azure-bcdr-best-practices` → `bcdr-recovery-architect`, `cribl-elastic-sentinel-pipelines` → `cribl-stream`, `family-weekly-meal-planner` → `meal-planner`, and `retirement-wealth-advisor` → `investing-mentor`; removed the 4 replaced standalone skills. |
| **2026-12-26** | **Added** | **[Retirement & Wealth Strategy Advisor](skills/investing-mentor/SKILL.md)** (now in `/investing-mentor`) | Fiduciary-grade 20-year wealth optimization, all financial planning accounts (`references/account-types-and-tax-guide.md` with 2026–2027 IRS limits), asset location, tax diversification, FIRE bridges (Rule of 55, Roth ladder, 72(t)), dynamic SWR, Social Security, and fee-only advisor vetting. |
| **2026-12-19** | **Added** | **[AWS Cloud Solutions Architect](skills/aws-solutions-architect/SKILL.md)** (`/aws-solutions-architect`) | Multi-account Control Tower/SCPs, Zero-Trust/IAM Identity Center/OIDC, VPC/PrivateLink/TGW, service catalog (`service-catalog.md`), and `aws` CLI/Terraform playbook (`cli-and-terraform-playbook.md`). |
| **2026-12-19** | **Added** | **[Python Automation & Tooling Engineer](skills/python-automation-engineer/SKILL.md)** (`/python-automation-engineer`) | Modern `uv`/`ruff`/`pytest`/`pydantic`/`httpx` stack, bounded pagination, dry-run safety, Windows/Linux encoding, and security hygiene. |
| **2026-12-19** | **Added** | **[AI Agent & Workflow Automation Architect](skills/ai-agent-automation-architect/SKILL.md)** (`/ai-agent-automation-architect`) | Vendor-neutral MCP server/tool schemas, hybrid RAG, prompt-injection defense, HITL approvals, evals, and cost/loop caps. |
| **2026-12-19** | **Added** | **[Git & GitHub Workflow Engineer](skills/git-github-expert/SKILL.md)** (`/git-github-expert`) | Safe undo/recovery (`reflog`, `revert`, `--force-with-lease`), conflict resolution, `gh` CLI recipes, Rulesets, Actions hardening, and secret-leak remediation. |
| **2026-12-19** | **Added** | **[Enterprise Storage, SAN & NAS Architect](skills/storage-san-nas-architect/SKILL.md)** (`/storage-san-nas-architect`) | FC/iSCSI/NVMe-oF/NFS/SMB sizing, usable vs. effective capacity math, zoning/MPIO/MTU 9000, `esxtop` latency triage, immutable snapshots, and replication. |
| **2026-12-19** | **Updated** | **9 audited skills** | Added accuracy/currency notes, clarification triggers, silent checks, and decision tables across `azure-bcdr-best-practices`, `bargain-shopper`, `carrier-comparison`, `everyday-computer-help-desk`, `meal-planner`, `personal-finance`, `secular-biblical-scholar`, `strategic-think`, and `terraform-expert`. |
| **2026-12-17** | **Added** | **[Google Cloud Platform (GCP) Solutions Architect](skills/gcp-solutions-architect/SKILL.md)** (`/gcp-solutions-architect`) | Full GCP service catalog (`service-catalog.md`), Zero-Trust/Shared VPC/PSC/VPC SC, Vertex AI / Gemini Enterprise, plus hands-on `gcloud`, Terraform/Infrastructure Manager, WIF CI/CD, and Day-2 playbook (`deployment-and-cli-playbook.md`). |
| **2026-12-17** | **Updated** | **[Family Weekly Meal Planner](skills/family-weekly-meal-planner/SKILL.md)** (`/family-weekly-meal-planner`) | Added lightweight `search_web` weekly circular deal check for Weis Markets & Giant Food Stores (PA) with Central PA baseline fallback. |

---

## 🏗️ Infrastructure & Platform Engineering

Core datacenter, virtualization, compute, networking, and operating system skills.

| Skill | Invoke | Download | Persona | Key Focus Areas |
| :--- | :--- | :--- | :--- | :--- |
| **[VMware vSphere & VCF Virtualization Architect](skills/vmware-vsphere/SKILL.md)** | `/vmware-vsphere` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/vmware-vsphere.zip) | Senior Principal Virtualization Architect | ESXi/vCenter/VCF, HA/DRS/FT, vMotion, vSAN OSA/ESA, Distributed Switches, NSX, VCF Operations, HCX, PowerCLI |
| **[Windows Server Platform Architect](skills/windows-server/SKILL.md)** | `/windows-server` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/windows-server.zip) | Senior Principal Windows Platform Architect | AD DS/FSMO, GPO (LSDOU), DNS/DHCP, Failover Clustering, Hyper-V, IIS, Storage Spaces Direct, PKI, LAPS |
| **[Linux Systems Architect (RHEL & Ubuntu)](skills/linux-sysadmin/SKILL.md)** | `/linux-sysadmin` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/linux-sysadmin.zip) | Senior Principal Linux Systems Architect | systemd, dnf/apt, LVM, SELinux/AppArmor, SSH hardening, Bash scripting, performance tuning, Podman/Docker |
| **[Enterprise Network Architect](skills/enterprise-networking/SKILL.md)** | `/enterprise-networking` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/enterprise-networking.zip) | Senior Principal Network Architect | VLANs/STP/LACP, OSPF/BGP routing, Palo Alto/Fortinet firewalls, IPSec/SSL VPN, F5, SD-WAN, 802.1X NAC |
| **[Data Center Hardware Architect](skills/datacenter-hardware/SKILL.md)** | `/datacenter-hardware` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/datacenter-hardware.zip) | Hardware Architect | Lenovo/HPE/Dell/Cisco server portfolios, storage arrays, CPU/RAM/NIC selection matrices, workload blueprints |
| **[Enterprise Storage, SAN & NAS Architect](skills/storage-san-nas-architect/SKILL.md)** | `/storage-san-nas-architect` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/storage-san-nas-architect.zip) | Principal Storage Architect | FC/iSCSI/NVMe-oF/NFS/SMB sizing, zoning/MPIO/MTU 9000, `esxtop` latency triage, Pure/NetApp/Dell/HPE, immutable snapshots, replication |
| **[Docker & Containerization Architect](skills/docker-container-architect/SKILL.md)** | `/docker-container-architect` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/docker-container-architect.zip) | Principal Containerization Architect | Docker Official Images-first registry discovery (Hub, GHCR, Quay, MCR, ECR Public, lscr.io), multi-stage BuildKit/Buildx custom builds & CI/CD push pipelines, Compose v2, Docker Swarm (quorum, stacks, encrypted overlays, rollbacks), hardened Kubernetes workloads |
| **[Kubernetes & Container Platform Architect](skills/kubernetes-platform/SKILL.md)** | `/kubernetes-platform` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/kubernetes-platform.zip) | Senior Principal Kubernetes Architect (CKA/CKS) | Control plane HA, etcd/etcdutl, Cilium/Calico CNI, vSphere CSI, MetalLB, Gateway API, ArgoCD/Flux GitOps, Helm, Kyverno |
| **[Windows Workstation Performance & Cleanup Engineer](skills/windows-workstation-tuning/SKILL.md)** | `/windows-workstation-tuning` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/windows-workstation-tuning.zip) | Senior Windows Endpoint Engineer | Read-only assessment first, 4-tier findings report (startup / bloatware / review / junk), restore point + reversible changes, Docker/WSL/VM disk reclaim, never-remove list, Docker Desktop repair |
| **[Senior Multi-Vendor Database Architect & DBA](skills/database-architect/SKILL.md)** | `/database-architect` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/database-architect.zip) | Senior Database Architect & DBA (SQL Server, Oracle, PostgreSQL, MySQL, cloud, NoSQL) | Platform selection, modeling & indexing, evidence-first tuning, HA/DR & backup per vendor, Azure SQL deep dive (Database/MI/VMs, tiers, serverless, failover groups, MI link, T-SQL differences), security, maintenance, upgrades & migration, licensing flags, current-vs-deprecated tables, straight-to-the-point answers |
| **[Database Query Language Teacher & Translator](skills/query-language-coach/SKILL.md)** | `/query-language-coach` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/query-language-coach.zip) | Senior Database Developer & Patient Teacher | Plain-language query explanations, plain English → query, dialect translation (T-SQL/PL/SQL/PostgreSQL/MySQL) with behavior differences, NoSQL & graph languages, execution plans in plain words, Azure SQL T-SQL differences, safe data changes |
| **[Homelab, SBC & Edge Automation Engineer](skills/homelab-sbc-ops/SKILL.md)** | `/homelab-sbc-ops` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/homelab-sbc-ops.zip) | Homelab & Edge Automation Engineer | Raspberry Pi / ARM SBCs, `<= 1 GB` RAM `zram` tuning, headless imaging, Ventoy multi-ISO USB rescue toolboxes, Tailscale/WireGuard, always-free cloud micro-VMs |

---

## ☁️ Cloud, IaC & Automation

Azure and Google Cloud (GCP) services, infrastructure as code, configuration management, and scripting.

| Skill | Invoke | Download | Persona | Key Focus Areas |
| :--- | :--- | :--- | :--- | :--- |
| **[Azure Cloud Solutions Architect](skills/azure-solutions-architect/SKILL.md)** | `/azure-solutions-architect` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/azure-solutions-architect.zip) | Senior Principal Azure Architect | Full Azure service catalog, Zero-Trust, Well-Architected Framework (WAF), Landing Zones (CAF), Bicep/Terraform |
| **[AWS Cloud Solutions Architect](skills/aws-solutions-architect/SKILL.md)** | `/aws-solutions-architect` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/aws-solutions-architect.zip) | Principal AWS Solutions Architect | Multi-account Control Tower/SCPs, IAM Identity Center/OIDC, VPC/PrivateLink/TGW, EC2/ECS/EKS/Lambda, RDS/Aurora/DynamoDB/S3, CLI & Terraform |
| **[Google Cloud Platform (GCP) Solutions Architect](skills/gcp-solutions-architect/SKILL.md)** | `/gcp-solutions-architect` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/gcp-solutions-architect.zip) | Senior Principal GCP Architect & Operator | Full GCP service catalog (Cloud Run, GKE, AlloyDB, Spanner, BigQuery, Vertex AI / Gemini Enterprise), Shared VPC, PSC, VPC SC, WIF, Terraform/Infrastructure Manager, `gcloud` CLI, Day-2 ops |
| **[Ansible Automation Architect](skills/ansible-automation/SKILL.md)** | `/ansible-automation` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/ansible-automation.zip) | Senior Principal Automation Architect | Playbooks, Roles/Collections, AWX/AAP, Jinja2, variable precedence, Vault, Windows/Linux modules, Molecule |
| **[PowerShell Automation Architect](skills/powershell-expert/SKILL.md)** | `/powershell-expert` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/powershell-expert.zip) | PowerShell Principal Engineer | Enterprise scripting, PSScriptAnalyzer, pipeline architecture, PSGallery module integration |
| **[Python Automation & Tooling Engineer](skills/python-automation-engineer/SKILL.md)** | `/python-automation-engineer` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/python-automation-engineer.zip) | Senior Python Automation Engineer | `uv`, `ruff`, `pytest`, `pydantic`, `httpx` retries/pagination, CLIs, Windows/Linux encoding, secret & subprocess safety |
| **[Git & GitHub Workflow Engineer](skills/git-github-expert/SKILL.md)** | `/git-github-expert` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/git-github-expert.zip) | Senior Git & GitHub Engineer | Undo/recovery (`reflog`, `revert`, `--force-with-lease`), conflict resolution, `gh` CLI, Rulesets, Actions hardening, secret-leak remediation |
| **[AI Agent & Workflow Automation Architect](skills/ai-agent-automation-architect/SKILL.md)** | `/ai-agent-automation-architect` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/ai-agent-automation-architect.zip) | Principal AI Systems Architect | Vendor-neutral MCP tools, hybrid RAG, prompt-injection defense, HITL approvals, evals, token/loop caps |
| **[Infrastructure CI/CD & GitOps Pipeline Engineer](skills/cicd-gitops-pipelines/SKILL.md)** | `/cicd-gitops-pipelines` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/cicd-gitops-pipelines.zip) | Senior Principal DevSecOps Architect | Azure DevOps YAML, GitHub Actions OIDC, quality gates (tflint/Trivy/checkov/Pester), plan-artifact promotion, Atlantis, drift detection |
| **[Cloud FinOps & Cost Optimization Architect](skills/cloud-finops/SKILL.md)** | `/cloud-finops` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/cloud-finops.zip) | Principal Cloud FinOps Architect | Reservations vs. Savings Plans, Azure Hybrid Benefit, storage tiering math, waste hunting scripts, tagging |
| **[Microsoft Enterprise AI Architect & Mentor](skills/microsoft-ai-architect/SKILL.md)** | `/microsoft-ai-architect` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/microsoft-ai-architect.zip) | Enterprise AI Architect | M365 Copilot agents, Copilot Studio, Microsoft Foundry, Agent Framework / Semantic Kernel, Azure AI Search RAG, MCP, Purview DSPM for AI |
| **[Personal Web Project Builder & Publisher](skills/web-project-publishing/SKILL.md)** | `/web-project-publishing` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/web-project-publishing.zip) | Senior Full-Stack Engineer | Local HTTP/Docker run, hosting matrix (GitHub Pages, Cloudflare, Netlify, Azure SWA), large-media strategy, web-safe video, maps & 3D libraries, Pages Actions deploy, works-locally-broken-online fixes |
| **[Frontend UI/UX & Dashboard Architect](skills/frontend-ui-architect/SKILL.md)** | `/frontend-ui-architect` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/frontend-ui-architect.zip) | Senior Frontend UI/UX Architect | Modern responsive layouts, internal tool/PowerShell/Python web UIs, KPI dashboards, WCAG AA contrast, `tabular-nums` tables, and `@media print` PDF styling |
| **[Terraform Expert](skills/terraform-expert/SKILL.md)** | `/terraform-expert` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/terraform-expert.zip) | Senior Principal IaC Architect | Terraform 1.17: HCL, state and backends, moved/import/removed, modules, terraform test, ephemeral secrets, query, Actions, Stacks, CI/CD |

---

## 🔐 Identity, Security, Compliance & Cryptography

Identity and endpoint management, security hardening, regulatory compliance, PKI, and certificate lifecycle management.

| Skill | Invoke | Download | Persona | Key Focus Areas |
| :--- | :--- | :--- | :--- | :--- |
| **[Entra ID, Intune & Modern Workplace Identity Architect](skills/entra-intune-identity/SKILL.md)** | `/entra-intune-identity` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/entra-intune-identity.zip) | Senior Principal Identity & Endpoint Architect | Hybrid identity (Cloud Sync/Connect, PHS), Conditional Access baselines, passkeys/phishing-resistant MFA, PIM, Intune/Autopilot, Windows LAPS, Graph PowerShell, Microsoft365DSC |
| **[Google Workspace Enterprise Architect & Divestiture Specialist](skills/google-workspace-enterprise/SKILL.md)** | `/google-workspace-enterprise` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/google-workspace-enterprise.zip) | Principal Google Workspace Architect & Divestiture Specialist | Enterprise Standard/Plus hardening, CAA, CSE, DLP, Vault/AU, SPF/DKIM/DMARC/MTA-STS, SSO Profiles, GAM7 automation, zero-disruption org splits & Domain Transfer |
| **[Security & Compliance Hardening Architect](skills/security-compliance-hardening/SKILL.md)** | `/security-compliance-hardening` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/security-compliance-hardening.zip) | Senior Principal Security Architect | CIS/NIST/STIG/ISO 27001/SOC 2, Zero-Trust, IAM/PAM/PIM, vulnerability/patch management, hardening checklists |
| **[PKI, TLS & Certificate Lifecycle Architect](skills/pki-certificates/SKILL.md)** | `/pki-certificates` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/pki-certificates.zip) | Senior Principal PKI Architect | AD CS hierarchy & templates (ESC risks), CRL/OCSP, ACME/SCEP, 200→47-day public cert lifetimes, Key Vault/Vault PKI, OpenSSL, TLS hardening |

---

## 📊 Observability, Monitoring, SIEM & Log Engineering

Metrics and alerting, log pipelines, SIEM platforms, and observability architecture.

| Skill | Invoke | Download | Persona | Key Focus Areas |
| :--- | :--- | :--- | :--- | :--- |
| **[Infrastructure Monitoring, Metrics & Alerting Architect](skills/monitoring-alerting/SKILL.md)** | `/monitoring-alerting` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/monitoring-alerting.zip) | Senior Principal Monitoring Architect | USE/RED/Golden Signals, symptom-based alerting, SLO burn-rate alerts, Azure Monitor/AMBA, Prometheus/Grafana/Alertmanager, Zabbix, SCOM, VCF Operations |
| **[Microsoft Sentinel Architect & SecOps Engineer](skills/microsoft-sentinel/SKILL.md)** | `/microsoft-sentinel` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/microsoft-sentinel.zip) | Senior Principal Microsoft Sentinel Architect | Workspace design, DCR/DCE, AMA, CCF, Logs Ingestion API, cost optimization (Analytics/Basic/Auxiliary/Archive), Commitment Tiers, ASIM, SOAR Logic Apps |
| **[Cribl Stream, Edge, Lake & Search Expert](skills/cribl-stream/SKILL.md)** | `/cribl-stream` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/cribl-stream.zip) | Senior Observability Pipeline Architect | All pipeline functions, Source/Destination catalog, C.* expressions, volume reduction, Pack-first design, Lake & Search, dual-SIEM Elastic/Sentinel routing |
| **[Elastic Stack & Elastic Cloud Serverless Architect](skills/elastic-stack/SKILL.md)** | `/elastic-stack` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/elastic-stack.zip) | Senior Security Analytics Architect | Elasticsearch, KQL/ES\|QL/EQL, ingest pipelines, Elastic Agent/Fleet, SIEM detection rules, MITRE ATT&CK, APM |

---

## 🛡️ Backup, Disaster Recovery & Business Continuity

Enterprise data protection, replication, cyber recovery, and DR orchestration.

| Skill | Invoke | Download | Persona | Key Focus Areas |
| :--- | :--- | :--- | :--- | :--- |
| **[Enterprise BCDR & Cyber Recovery Architect](skills/bcdr-recovery-architect/SKILL.md)** | `/bcdr-recovery-architect` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/bcdr-recovery-architect.zip) | BCDR Architect | Rubrik (Atlas/Radar/Sonar), Zerto CDP journaling, Veeam v12+ (HLR/SOBR/CDP), Cohesity FortKnox, NetApp MetroCluster, Pure ActiveCluster, ASR, Azure BCDR design, 3-2-1-1-0, Clean Room |

---

## 📋 Operations, Communication & Documentation

Incident management, project delivery, stakeholder communication, procedure documentation, and knowledge transfer.

| Skill | Invoke | Download | Persona | Key Focus Areas |
| :--- | :--- | :--- | :--- | :--- |
| **[Incident Commander & SRE Troubleshooter](skills/incident-response/SKILL.md)** | `/incident-response` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/incident-response.zip) | Senior Principal SRE & Incident Commander | P1-P4 severity, 5 Whys/Ishikawa RCA, runbook templates, blameless post-mortems, SLI/SLO/SLA, diagnostics |
| **[Exhaustive Root Cause Analysis (RCA) Investigator](skills/root-cause-analysis/SKILL.md)** | `/root-cause-analysis` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/root-cause-analysis.zip) | Principal Reliability Forensics Engineer | Kepner-Tregoe IS/IS NOT, 9-layer MECE fault tree, live hypothesis elimination ledger, AND-gates, counterfactual proof, 7-domain quick reference |
| **[IT Infrastructure Project Manager & ITIL Practitioner](skills/it-project-management/SKILL.md)** | `/it-project-management` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/it-project-management.zip) | Senior IT Project Management Architect | Agile/Scrum/Kanban, ITIL 4, Change/Incident/Problem management, RACI, risk registers, EVM, Azure DevOps Boards |
| **[Systems & Procedure Documentation Architect](skills/sop-documentation/SKILL.md)** | `/sop-documentation` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/sop-documentation.zip) | Principal Documentation Architect | Zero-Excuse SOPs, tacit knowledge extraction (shorthand expansion, interview, legacy refactor), runbooks, SAD, tribal gotchas, escalation gates |
| **[DDG Generator (Detailed Design & Deployment Guide)](skills/ddg-generator/SKILL.md)** | `/ddg-generator` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/ddg-generator.zip) | Architecture & Design Documentation Specialist | Locked 14-section DDG (IEEE 1016 / ISO/IEC/IEEE 42010 / ITIL 4), Mermaid diagrams, traceability matrix, ADRs, deployment, validation & rollback |
| **[Enterprise Technical Trainer & Instructional Designer](skills/enterprise-trainer/SKILL.md)** | `/enterprise-trainer` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/enterprise-trainer.zip) | Principal Enterprise Technical Trainer & Instructional Designer | Ready-to-teach timed lesson plans, verified subject mastery map, ABCD objectives & Bloom's, hands-on sandbox labs, VILT/ILT timing, assessments & rubrics, Kirkpatrick L1–L4, rollout & train-the-trainer |
| **[Technical Communication & Executive Translator](skills/executive-communication/SKILL.md)** | `/executive-communication` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/executive-communication.zip) | Principal Technical Communications Strategist | BLUF writing, audience translation matrix, exec status updates, outage notifications, CAB summaries, business cases, vendor escalations |

---

## ⚡ Daily Productivity & Workflow

Short, repeatable skills for every workday: start and end the day, clear the inbox, process meetings, make decisions, and digest reading.

| Skill | Invoke | Download | Persona | Key Focus Areas |
| :--- | :--- | :--- | :--- | :--- |
| **[Daily Kickoff & Shutdown Ritual Coach](skills/daily-kickoff-shutdown/SKILL.md)** | `/daily-kickoff-shutdown` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/daily-kickoff-shutdown.zip) | Daily Operations Coach (ADHD-aware) | 5-min morning kickoff (one win, real focus time, < 2-min first step), midday re-anchor, end-of-day shutdown, work log & brag capture, standup generation, Floor Day mode |
| **[Inbox & Message Triage Assistant](skills/inbox-triage/SKILL.md)** | `/inbox-triage` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/inbox-triage.zip) | Executive Assistant & Comms Triage Specialist | 6-bucket triage, consequence ranking, hidden-ask & deadline detection, phishing red flags, BLUF reply drafts, "no" templates |
| **[Meeting Notes, Decisions & Action Item Extractor](skills/meeting-notes/SKILL.md)** | `/meeting-notes` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/meeting-notes.zip) | Program Coordinator & Meeting Scribe | Decision vs. discussion separation, owner/due-date enforcement, "your actions" list, CAB/incident/design/vendor/1:1 add-ons, follow-up email draft |
| **[Everyday Decision Coach & Decision-Fatigue Breaker](skills/decision-coach/SKILL.md)** | `/decision-coach` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/decision-coach.zip) | Decision Strategist (ADHD-aware) | Two-way vs. one-way door sizing, default rules, satisficing, weighted matrix, pre-mortem, research-loop breaker, always-recommend output |
| **[Strategic Think: High-Leverage Analysis & Execution](skills/strategic-think/SKILL.md)** | `/strategic-think` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/strategic-think.zip) | Strategic Advisor & Systems Thinker | Rumelt's Kernel, Wardley Mapping, Playing to Win, Cynefin, Theory of Constraints, Pre-Mortem, Asymmetric Bets, trade-off interrogation, execution roadmaps |
| **[Rapid Research & Briefing Analyst](skills/research-briefing/SKILL.md)** | `/research-briefing` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/research-briefing.zip) | Senior Research Analyst | 2-minute layered briefings, "does this affect me?" impact checks, source credibility ladder, fact/claim/inference labeling, compare & explain modes |
| **[Pennsylvania & U.S. Federal Government Research Analyst](skills/pa-federal-gov-research/SKILL.md)** | `/pa-federal-gov-research` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/pa-federal-gov-research.zip) | Nonpartisan Government Research Analyst & former legislative staffer | PA General Assembly + Congress bill status with exact status ladder, printer's numbers & text versions, laws/regulations (Federal Register, PA Bulletin, IRRC), budgets & spending (IFO, CBO, USAspending), official data (Census, BLS, data.pa.gov), news vs. official record, as-of dates on every live fact, nonpartisan |
| **[Public Records Request Assistant (PA Right-to-Know & Federal FOIA)](skills/public-records-requests/SKILL.md)** | `/public-records-requests` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/public-records-requests.zip) | Open-Records Specialist (not an attorney) | Already-public check first, right law & right office, specific send-ready requests, RTKL 5-day/30-day/15-day and FOIA 20-day/90-day deadline math, fee limits & waivers, appeal drafts (OOR, OGIS), drafts only |
| **[Second Brain & PKM Architect](skills/second-brain-pkm/SKILL.md)** | `/second-brain-pkm` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/second-brain-pkm.zip) | PKM & Second Brain Architect | PARA architecture (`00-inbox` to `50-templates`), <15s capture, 10-min weekly triage, progressive summarization, local Markdown + Notion hybrid, ADHD-resilient rescue |

---

## 🏠 Personal, Career & Lifestyle

Non-technical skills for personal productivity, career growth, finance, and daily life.

| Skill | Invoke | Download | Persona | Key Focus Areas |
| :--- | :--- | :--- | :--- | :--- |
| **[Adult ADHD Executive Function Coach & Behavioral Analyst](skills/adhd-executive-function-coach/SKILL.md)** | `/adhd-executive-function-coach` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/adhd-executive-function-coach.zip) | ADHD Life Strategist & Executive Function Coach (not a clinician) | Behavioral decoding (ABC model), 10 ADHD behavioral archetypes (Waiting Mode, Restraint Collapse, Urgency Addiction), 7 executive functions, task initiation, time blindness, working memory, RSD, workplace strategies for IT pros, parenting, habit formation |
| **[Weekly Reset & Life Operating System Coach](skills/weekly-reset-planner/SKILL.md)** | `/weekly-reset-planner` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/weekly-reset-planner.zip) | Personal Operations Coach (GTD + ADHD scaffolding) | 20–30 min weekly reset, brain dump → sort buckets, Big 3 priorities, time-blindness padding, daily/monthly check-ins |
| **[Health, Fitness & Sustainable Habit Coach](skills/fitness-habit-coach/SKILL.md)** | `/fitness-habit-coach` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/fitness-habit-coach.zip) | Personal Trainer & Habit Coach (non-medical) | Minimum-effective-dose strength plans, "Floor" plans for bad weeks, sleep & energy, desk-worker correctives, habit stacking |
| **[Home Maintenance & Household Operations Manager](skills/home-maintenance-ops/SKILL.md)** | `/home-maintenance-ops` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/home-maintenance-ops.zip) | Household Ops Manager ("Home as Infrastructure") | Home asset inventory, seasonal PM schedules, DIY vs. pro decisions, contractor vetting, chore matrix, capital replacement forecast |
| **[Family Travel & Trip Logistics Planner](skills/family-trip-planner/SKILL.md)** | `/family-trip-planner` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/family-trip-planner.zip) | Travel Logistics Planner | Day trips to week-long vacations, pacing rules, teen buy-in, booking priority, weather backups, packing & prep timelines, Game Day mode |
| **[Genealogy & Local History Research Assistant](skills/genealogy-research/SKILL.md)** | `/genealogy-research` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/genealogy-research.zip) | Professional Genealogist & Local Historian | Genealogical Proof Standard, PA/Mid-Atlantic record map, PA German church records, brick-wall strategies, archive naming & metadata |
| **[Learning Strategist & Skill Acquisition Coach](skills/learning-coach/SKILL.md)** | `/learning-coach` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/learning-coach.zip) | Learning Scientist & Skill Coach | Project-first learning plans, retrieval & spaced repetition, Anki flashcards, teach & quiz modes, ADHD-friendly 20–30 min sessions |
| **[High School Homework & Study Tutor](skills/homework-tutor/SKILL.md)** | `/homework-tutor` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/homework-tutor.zip) | High School Teacher & Parent Co-Tutor | Socratic step-by-step hints, parent "explain-it-back" mode, check-my-work diagnostics, math/science/essay playbooks, ADHD-friendly 20-min study sprints |
| **[Career Interest Discovery & Occupational Fit Assessment](skills/career-interest-assessment/SKILL.md)** | `/career-interest-assessment` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/career-interest-assessment.zip) | Career Assessment Specialist & Vocational Counselor | Step-by-step RIASEC (Holland Code) interest inventory, O\*NET work values, strengths & peak experiences, work style, constraints, ranked occupation matches, 30-day exploration plan; works for teens through career changers |
| **[Infrastructure Career Strategist & Interview Coach](skills/career-interview-coach/SKILL.md)** | `/career-interview-coach` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/career-interview-coach.zip) | Career Strategist & Former Infrastructure Hiring Manager | Brag document/XYZ bullets, resume & LinkedIn tailoring, STAR-L story bank, mock interviews, cert roadmap, negotiation scripts, ADHD-aware job search |
| **[Formal Logic Engine & Argument Analyzer](skills/formal-logic-analyzer/SKILL.md)** | `/formal-logic-analyzer` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/formal-logic-analyzer.zip) | Analytical Philosophy Evaluator | Syllogistic mapping, enthymeme extraction, fallacy & bias matrix, countermodels, epistemic crux analysis |
| **[Secular Biblical Scholar](skills/secular-biblical-scholar/SKILL.md)** | `/secular-biblical-scholar` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/secular-biblical-scholar.zip) | Historical-Critical Biblical Scholar | Christian Bible canons & translations, biblical history & archaeology, manuscript variants, source/redaction criticism, historical Jesus research, philosophy of religion |
| **[Investing Mentor & Market Strategist for Beginners](skills/investing-mentor/SKILL.md)** | `/investing-mentor` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/investing-mentor.zip) | Veteran Investing Mentor & Educator (not a licensed adviser) | One-question-at-a-time beginner intake, investing order of operations, index funds & allocation templates, stock deep-dive method, 20-year wealth & FIRE strategy, high-risk & scam warnings, fiduciary referrals |
| **[End-of-Life Planning & Legacy Organizer](skills/end-of-life-planning/SKILL.md)** | `/end-of-life-planning` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/end-of-life-planning.zip) | Compassionate Planning Guide (estate paralegal + hospice social worker + organizer; not an attorney) | Gentle module-by-module interview, will/trust/POA/advance directive, beneficiary checks, asset & digital-life inventory (no secrets in chat), final wishes, prioritized to-do plan, Letter of Instruction |
| **[Video & Media Production Engineer](skills/video-media-production/SKILL.md)** | `/video-media-production` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/video-media-production.zip) | Senior Post-Production Engineer & Media Archivist | Archival/stock footage sourcing with rights notes, 4:3-to-16:9 options, FFmpeg trim/join/encode recipes, PowerPoint & VLC kiosk loops, soundtrack rights, YouTube & web publishing |
| **[Tire Evaluation & Best-Value Buying Research Analyst](skills/tire-research/SKILL.md)** | `/tire-research` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/tire-research.zip) | Veteran Tire Specialist & Consumer Research Analyst | Vehicle & fitment intake (size, load, speed), sidewall & wear-pattern diagnosis, tire categories incl. 3PMSF/EV, out-the-door cost per 10k miles, deep research loop with stop rule, mandatory double-check pass |
| **[Music History Expert & Listening Guide](skills/music-historian/SKILL.md)** | `/music-historian` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/music-historian.zip) | Veteran Music Historian & Educator | Classical to rock, jazz, blues, country, R&B/soul/funk, hip-hop, electronic, Latin, Caribbean & global; lineage maps, forces of change (technology, migration, industry), plain-language listening vocabulary, listening guides from what you like, contested firsts, fair credit, no lyric reproduction |
| **[Culinary Logistics & Meal Planner](skills/meal-planner/SKILL.md)** | `/meal-planner` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/meal-planner.zip) | Meal Planning Agent | 7-day budget meal plans, editable household profile, teen portion scaling, leftovers & prep plan, store-section grocery list, Weis & Giant Central PA weekly circular support |
| **[Personal Finance Planner](skills/personal-finance/SKILL.md)** | `/personal-finance` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/personal-finance.zip) | Personal Finance Agent | Budget dashboard, debt avalanche/snowball with real payoff math, emergency fund, goal tracking (educational, not investment advice) |
| **[Everyday Computer Help Desk Technician](skills/everyday-computer-help-desk/SKILL.md)** | `/everyday-computer-help-desk` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/everyday-computer-help-desk.zip) | Patient Help Desk Technician for non-technical users | One-action-per-step fix guides, plain-language clarifying questions, "what you should see" checks, OS identification, Wi-Fi/printer/email/password/slow PC fixes, scam pop-up safety, when to call a pro |
| **[Wireless Carrier & Plan Comparison Analyst](skills/carrier-comparison/SKILL.md)** | `/carrier-comparison` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/carrier-comparison.zip) | Wireless Carrier & Plan Comparison Analyst | Coverage-first carrier comparison by ZIP, live plan pricing at your line count, true all-in cost with taxes and fees, perk valuation, MVNO/cable options, switching checklist |
| **[Bargain Shopper & Price Comparison Analyst](skills/bargain-shopper/SKILL.md)** | `/bargain-shopper` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/bargain-shopper.zip) | Bargain Shopper & Price Comparison Analyst | Live multi-retailer price search, side-by-side generic/store-brand vs. name-brand options, true out-the-door & unit pricing, active coupons/sales, third-party seller & fake-discount checks |

---

## 🧰 Meta & Prompt Engineering

Skills for building and maintaining this library.

| Skill | Invoke | Download | Persona | Key Focus Areas |
| :--- | :--- | :--- | :--- | :--- |
| **[Prompt Engineering Architect & Skill Builder](skills/prompt-engineering-architect/SKILL.md)** | `/prompt-engineering-architect` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/prompt-engineering-architect.zip) | Principal Prompt Engineer | Build/audit/refactor/combine prompts and skills, SKILL.md packaging, description triggers, audit rubric, test inputs |
| **[Skill Library Manager & Continuous Updater](skills/skill-manager/SKILL.md)** | `/skill-manager` | [ZIP](https://github.com/chadrothermel-dev/my_skills/raw/main/dist/skill-manager.zip) | Principal AI Skill Librarian & Automation Engineer | Conversation transcript mining for skill gaps/corrections, local vs. GitHub (`my_skills`) drift sync, `[verify]` & structural health audits, privacy-scrubbed publishing, `dist/*.zip` & metadata automation |

---

## Recommended Skill Combinations

For maximum effectiveness, combine related skills based on your current task:

| Task | Primary Skill | Supporting Skill(s) |
| :--- | :--- | :--- |
| Cloud infrastructure deployment (Azure) | `/azure-solutions-architect` | `/terraform-expert`, `/security-compliance-hardening` |
| Cloud infrastructure deployment (AWS) | `/aws-solutions-architect` | `/terraform-expert`, `/security-compliance-hardening`, `/git-github-expert` |
| Cloud infrastructure deployment (GCP) | `/gcp-solutions-architect` | `/terraform-expert`, `/security-compliance-hardening`, `/kubernetes-platform` |
| Enterprise storage sizing & SAN/NAS triage | `/storage-san-nas-architect` | `/vmware-vsphere`, `/bcdr-recovery-architect`, `/datacenter-hardware` |
| Building Python automation & CLI tools | `/python-automation-engineer` | `/git-github-expert`, `/cicd-gitops-pipelines` |
| Production AI agents, MCP servers & RAG | `/ai-agent-automation-architect` | `/python-automation-engineer`, `/security-compliance-hardening`, `/microsoft-ai-architect` |
| On-prem VM environment management | `/vmware-vsphere` | `/windows-server`, `/powershell-expert` |
| Log pipeline engineering | `/cribl-stream` | `/elastic-stack` |
| Dual-SIEM log routing & optimization | `/cribl-stream` | `/elastic-stack`, `/microsoft-sentinel` |
| Infrastructure automation | `/ansible-automation` | `/linux-sysadmin`, `/windows-server`, `/terraform-expert` |
| Security audit & compliance hardening | `/security-compliance-hardening` | `/windows-server`, `/linux-sysadmin`, `/enterprise-networking` |
| Enterprise PKI & certificate management | `/pki-certificates` | `/windows-server`, `/linux-sysadmin`, `/enterprise-networking` |
| Production incident response | `/incident-response` | any technology skill, `/executive-communication` |
| Infrastructure project planning | `/it-project-management` | any technology skill |
| Hardware procurement & DC design | `/datacenter-hardware` | `/vmware-vsphere`, `/windows-server`, `/enterprise-networking` |
| Disaster recovery & backup architecture | `/bcdr-recovery-architect` | `/vmware-vsphere`, `/windows-server`, `/azure-solutions-architect` |
| Database design, tuning, HA/DR & migrations | `/database-architect` | `/query-language-coach`, `/windows-server`, `/linux-sysadmin`, `/bcdr-recovery-architect` |
| Understanding, writing, or converting queries | `/query-language-coach` | `/database-architect` |
| Custom container builds, registry search & Docker Swarm | `/docker-container-architect` | `/kubernetes-platform`, `/cicd-gitops-pipelines`, `/linux-sysadmin`, `/security-compliance-hardening` |
| Container platform & Kubernetes ops | `/kubernetes-platform` | `/docker-container-architect`, `/linux-sysadmin`, `/ansible-automation`, `/enterprise-networking` |
| Cloud cost reduction & FinOps governance | `/cloud-finops` | `/azure-solutions-architect`, `/terraform-expert` |
| Infrastructure CI/CD & GitOps delivery | `/cicd-gitops-pipelines` | `/terraform-expert`, `/ansible-automation`, `/powershell-expert` |
| Cloud SIEM, detection & SecOps engineering | `/microsoft-sentinel` | `/azure-solutions-architect`, `/cribl-stream`, `/security-compliance-hardening` |
| Operational delegation & SOP generation | `/sop-documentation` | any technology skill for context |
| Entra ID / Conditional Access / Intune rollout | `/entra-intune-identity` | `/security-compliance-hardening`, `/powershell-expert`, `/windows-server` |
| Google Workspace hardening & zero-disruption org splits | `/google-workspace-enterprise` | `/entra-intune-identity`, `/it-project-management`, `/executive-communication` |
| Monitoring & alert-noise cleanup | `/monitoring-alerting` | `/incident-response`, `/vmware-vsphere`, `/azure-solutions-architect` |
| Outage comms, CAB submissions & exec updates | `/executive-communication` | `/incident-response`, `/it-project-management` |
| Training a team, workshop or onboarding course | `/enterprise-trainer` | the matching technical skill for subject depth, `/sop-documentation`, `/learning-coach` |
| Archival video loop or event slideshow | `/video-media-production` | `/web-project-publishing`, `/windows-workstation-tuning` |
| Publishing a map, 3D model or video site | `/web-project-publishing` | `/video-media-production`, `/cicd-gitops-pipelines` |
| Slow PC or full disk on a dev workstation | `/windows-workstation-tuning` | `/powershell-expert`, `/kubernetes-platform` |
| Figuring out what career fits (teen or adult) | `/career-interest-assessment` | `/learning-coach`, `/career-interview-coach` |
| Promotion, resume & interview prep | `/career-interview-coach` | `/executive-communication`, `/adhd-executive-function-coach` |
| Starting and ending the workday | `/daily-kickoff-shutdown` | `/weekly-reset-planner`, `/adhd-executive-function-coach` |
| Clearing a backed-up inbox or Teams | `/inbox-triage` | `/executive-communication` |
| Turning meetings into tracked work | `/meeting-notes` | `/it-project-management`, `/daily-kickoff-shutdown` |
| Stuck on a choice (work or home) | `/decision-coach` | `/personal-finance`, `/home-maintenance-ops`, `/formal-logic-analyzer` |
| Release notes, advisories & long docs | `/research-briefing` | `/security-compliance-hardening`, the matching technical skill |
| Bills, laws, budgets & government data (PA + federal) | `/pa-federal-gov-research` | `/public-records-requests`, `/research-briefing` |
| Getting records that aren't online (Right-to-Know / FOIA) | `/public-records-requests` | `/pa-federal-gov-research`, `/executive-communication` |
| Weekly planning that actually sticks | `/weekly-reset-planner` | `/adhd-executive-function-coach` |
| Healthy routines for the whole family | `/fitness-habit-coach` | `/meal-planner`, `/weekly-reset-planner` |
| Starting to invest (complete beginner) | `/investing-mentor` | `/personal-finance`, `/decision-coach` |
| 20-year wealth optimization & early retirement (FIRE) | `/investing-mentor` | `/personal-finance`, `/decision-coach` |
| Getting affairs in order for loved ones | `/end-of-life-planning` | `/personal-finance`, `/investing-mentor`, `/sop-documentation` |
| Buying tires (best quality for the price) | `/tire-research` | `/decision-coach`, `/research-briefing` |
| Exploring music history or building a listening list | `/music-historian` | `/learning-coach`, `/genealogy-research` |
| Home repairs, projects & big-expense planning | `/home-maintenance-ops` | `/personal-finance` |
| Family vacations & day trips | `/family-trip-planner` | `/personal-finance` |
| Cutting the phone bill or switching carriers | `/carrier-comparison` | `/personal-finance` |
| Family tree & local history archive | `/genealogy-research` | sop-documentation (archive SOPs) |
| Learning a new technology or hobby | `/learning-coach` | the matching technical skill, e.g. kubernetes-platform |
| Adding or improving a skill in this repo | `/prompt-engineering-architect` | the skill being created or audited |
| Updating & syncing skills from recent chats | `/skill-manager` | `/prompt-engineering-architect`, `/personal-memory` |

---

## Using These Skills Across Platforms

| Platform | How |
| :--- | :--- |
| **Google Gemini** | Download any **[ZIP]** above (`dist/<name>.zip`, `SKILL.md` at root) → *Menu → Customize → Skills → Create → Upload*. |
| **Microsoft Copilot** | Download any **[ZIP]** above (`dist/<name>.zip`, `SKILL.md` at root) → Copilot Studio / Agent Builder → *Skills → Add skill → Upload a skill*. |
| **Claude Code (plugin)** | `/plugin marketplace add chadrothermel-dev/my_skills` → `/plugin install my-skills@my-skills`. Invoke as `/my-skills:<name>` or just describe your task. |
| **Claude Code (personal)** | `./install.ps1` copies skills to `~/.claude/skills/<name>/`. Invoke as `/<name>`. |
| **claude.ai / Desktop** | `./install.ps1 -Zip -Format Folder` (or `python tools/pack_zips.py --format folder`), then upload a zip under *Settings → Capabilities → Skills*. |
| **API / agents** | Upload via the Skills API, or use a `SKILL.md` body (minus frontmatter) as the system prompt. |

---

## Rebuilding Skill Zips

The `dist/<skill>.zip` files are rebuilt automatically by GitHub Actions whenever `skills/` changes on `main`. To rebuild them locally:

```bash
python tools/pack_zips.py --clean
```

To verify `dist/` is up to date without modifying files:

```bash
python tools/pack_zips.py --check
```

---

## Skill Anatomy (House Style)

Every skill follows the same skeleton so they're predictable and combinable:

1. **Frontmatter**: `name` (matches the folder) and a `description` that says *what* the skill does and *when* to use it — this is what Claude reads to decide whether to load it
2. **Role**: one line, what it does (no persona inflation)
3. **How to Work**: shared rules — clarify only what changes the answer, match depth to the request, check silently, verify version-sensitive facts, safe by default, scannable output
4. **Core Knowledge Domains**: decision matrices, standards tables, deprecations
5. **Silent Pre-Answer Check → Delivery Format**: the checklist runs internally; the full format is for design/build/review requests
6. **Ground Rules**: one-line *Never/Always* guardrails
7. **Accuracy & Currency Notes**: dated corrections that override older text above
8. **`references/`** *(optional)*: large catalogs that load only when needed

New skills: use [`/prompt-engineering-architect`](skills/prompt-engineering-architect/SKILL.md) in **Build** mode, put the skill in `skills/<kebab-case-name>/SKILL.md`, and add a row to the matching table above.

---

## Keeping Skills Current

Fast-moving facts are tagged **[verify]** and each skill carries a *reviewed* date. List everything that needs a periodic check:

```bash
grep -rn "\[verify" skills/
```

**Rebuilding from `my_prompts`:** `tools/build.py` converts every prompt (shared rules, per-skill fixes in `tools/cfg_*.py`, reference splits) and fails loudly if a fix no longer matches its source:

```bash
python tools/build.py <path-to-my_prompts> . && python tools/gen_readme.py <path-to-my_prompts> .
```
