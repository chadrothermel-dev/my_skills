# Google Cloud Platform (GCP) Complete Service Catalog & Decision Guide

*Reference for `gcp-solutions-architect`. Always verify regional availability, quotas, machine-type specs, and current pricing against Google Cloud documentation before sizing production workloads.*

---

## 1. Compute, Containers & Serverless

| Service | Best For | Key Capabilities & Modes | When to Avoid / Alternative |
| :--- | :--- | :--- | :--- |
| **Cloud Run** | Stateless HTTP APIs, microservices, webhooks, scheduled/batch **Jobs**, **Worker Pools**, AI inference with GPUs | Scale-to-zero, **Direct VPC Egress** & **Direct VPC Ingress**, Cloud Storage FUSE volume mounts, traffic splitting, GPU support (L4/Blackwell), OpenTelemetry | Long-running stateful workloads requiring local cluster scheduling or custom K8s CRDs → **GKE**. |
| **Cloud Run functions** *(formerly Cloud Functions 2nd gen)* | Lightweight event-driven handlers (Pub/Sub, Cloud Storage, Firestore, Eventarc) | Unified on Cloud Run infrastructure: concurrency >1 per instance, up to 60 min HTTP timeout, Direct VPC egress, traffic splitting | Multi-step orchestration with branching/retries → **Workflows**; complex container apps → **Cloud Run** service. |
| **Google Kubernetes Engine (GKE)** | Container orchestration at scale, microservices, custom K8s operators, AI/ML training & inference | **Autopilot** (Google-managed nodes, pay-per-pod, hardened defaults) vs **Standard** (full node control, custom kernel/GPUs/TPUs); **Gateway API**, **GKE Enterprise / Fleet**, Workload Identity | Simple stateless APIs or teams without K8s ops need → **Cloud Run**. |
| **Compute Engine (GCE)** | Lift-and-shift VMs, custom OS/kernel, Windows/Linux legacy apps, specialized GPU/TPU VMs | **E2** (cost-optimized), **N2/N4** (general purpose), **C3/C4** (compute-intensive), **C4A** (Google **Axion** Arm64), **M3/X4** (memory), **G2/A3/A4** (GPU), **Spot VMs** (60–91% discount), **Managed Instance Groups (MIGs)** | Cloud-native stateless apps → **Cloud Run** or **GKE**. |
| **Batch** | Managed batch job scheduling (HPC, rendering, genomics, ETL) | Provisions GCE/Spot VMs automatically, runs Docker/scripts, cleans up on completion | Short (<60 min) containerized jobs → **Cloud Run Jobs**. |
| **Google Cloud VMware Engine (GCVE)** | Fast lift-and-shift of on-prem vSphere/vSAN/NSX workloads | Dedicated bare-metal SDDC in GCP, native vMotion/HCX, Private Service Access to GCP services | Long-term modernization → refactor to **GKE / Cloud Run / Cloud SQL**. |
| **App Engine** *(Standard / Flex)* | Legacy PaaS apps already running on App Engine | Managed runtimes; **new projects should prefer Cloud Run** for container portability and VPC features | New greenfield web apps → **Cloud Run**. |

---

## 2. Networking, Edge & Hybrid Connectivity

| Service | Best For | Key Architectural Notes |
| :--- | :--- | :--- |
| **Virtual Private Cloud (VPC)** | Software-defined global networking | **Global resource** (subnets are regional). Always use **Custom Mode VPCs** (never Auto Mode) with non-overlapping RFC 1918 CIDRs. |
| **Shared VPC** | Enterprise multi-project networking | **Host Project** (owned by NetOps) shares subnets with **Service Projects** (owned by app teams). Standard pattern for enterprise landing zones. |
| **Network Connectivity Center (NCC)** | Hub-and-spoke across VPCs, VPNs, Interconnects, and SD-WAN | Replaces brittle full-mesh VPC Peering at scale; centralizes routing visibility with **Network Intelligence Center**. |
| **Cloud Load Balancing** | Global or regional L7 (HTTP/S) and L4 (TCP/UDP) load balancing | **Global External Application LB** (Anycast single IP, Cloud CDN, Cloud Armor); **Internal Application LB** (Envoy-based, PSC/VPC); **Passthrough Network LB** (non-proxied L4). |
| **Cloud Armor** | Edge WAF, DDoS defense, bot & rate limiting | Attaches to External Application LB; **Adaptive Protection** (ML-driven L7 DDoS), OWASP Top 10 preconfigured rules, geo-blocking, **Log Analytics** SQL telemetry. |
| **Private Service Connect (PSC)** | Private, zero-trust consumption of Google/partner/internal services | Exposes/consumes services via an internal VPC IP without VPC peering or transitive routing issues. **Preferred** over legacy VPC peering for managed services. |
| **Cloud NAT** | Outbound internet egress for private VMs/GKE/Cloud Run without public IPs | Regional managed NAT; monitor `nat_allocation_failed` / port exhaustion in Cloud Monitoring. |
| **Cloud DNS** | Managed authoritative public & private DNS | Supports DNSSEC, **Private DNS Zones**, **DNS Peering**, **Inbound/Outbound Forwarding** for hybrid AD/on-prem resolution, and Geo/Weighted routing. |
| **Cloud Interconnect & HA VPN** | Hybrid connectivity to on-prem or other clouds | **HA VPN** (99.99% SLA with 2 tunnels/interfaces, up to 3 Gbps/tunnel); **Dedicated Interconnect** (10/100 Gbps); **Partner Interconnect** (50 Mbps–50 Gbps); **Cross-Cloud Interconnect** (AWS/Azure). |
| **Identity-Aware Proxy (IAP)** | Zero-trust access to internal web apps & SSH/RDP without a VPN | Verifies user identity + device posture (BeyondCorp) before traffic hits Load Balancer or VM (`gcloud compute ssh --tunnel-through-iap`). |

---

## 3. Storage & Databases

### Object, Block & File Storage
| Service | Best For | Tiers & Key Features |
| :--- | :--- | :--- |
| **Cloud Storage (GCS)** | Unstructured objects, data lakes, backups, static assets | **Standard**, **Nearline** (30d min), **Coldline** (90d min), **Archive** (365d min), **Autoclass** (auto-tiering). Enforce **Uniform Bucket-Level Access**, **Public Access Prevention**, **Soft Delete**, and **Object Versioning/Retention Locks**. |
| **Hyperdisk & Persistent Disk** | Block storage for GCE & GKE | **Hyperdisk** (Balanced, Extreme, Throughput, ML — independent IOPS/throughput scaling for C3/C4/N4/C4A); **Persistent Disk** (`pd-balanced`, `pd-ssd`, `pd-extreme`). |
| **Filestore** | Managed NFS shared file systems (GKE RWX, legacy apps, HPC) | **Basic**, **Zonal**, **Enterprise** (regional HA, snapshots, backups). |

### Operational Databases
| Service | Engine / Model | Best For | HA / Scaling Notes |
| :--- | :--- | :--- | :--- |
| **Cloud SQL** | Managed MySQL, PostgreSQL, SQL Server | Standard OLTP apps, lift-and-shift RDBMS | **Enterprise Plus** offers 99.99% SLA, <10s planned/unplanned failover, Data Cache. Use **Private IP (PSA/PSC)** + **Cloud SQL Auth Proxy** or IAM DB Auth. |
| **AlloyDB for PostgreSQL** | Google-built PostgreSQL-compatible | High-throughput enterprise Postgres, HTAP (columnar engine), **pgvector / AI RAG** | 99.99% SLA with <60s failover, 4x faster OLTP / 100x faster analytical queries than standard PG. **AlloyDB Omni** runs on-prem/other clouds. |
| **Cloud Spanner** | Globally distributed relational + Graph + Vector | Global active-active ACID, 99.999% SLA, horizontal write scaling, financial ledgers | **Spanner Editions** (Standard, Enterprise, Enterprise Plus); supports PostgreSQL & GoogleSQL dialects, **Spanner Graph**, and **Vector Search**. |
| **Firestore** | Serverless NoSQL document DB | Mobile/web apps, real-time sync, user profiles, session state | **Native mode** (real-time listeners, offline sync) vs **Datastore mode** (server-side scale). Also **Firestore Enterprise** (MongoDB-compatible API) [verify]. |
| **Bigtable** | Petabyte-scale wide-column NoSQL | IoT telemetry, time-series, ad-tech, low-latency ML feature serving | Sub-10ms latency, linear node scaling, multi-cluster replication. |
| **Memorystore** | Managed **Valkey / Redis Cluster** & Memcached | Sub-millisecond caching, session stores, leaderboards, rate limiting | **Memorystore for Valkey** / **Redis Cluster** supports horizontal sharding & zero-downtime scaling. |

---

## 4. Data Analytics, Streaming & Integration

| Service | Best For | Key Features & Cost/Ops Notes |
| :--- | :--- | :--- |
| **BigQuery** | Serverless petabyte-scale data warehouse & lakehouse | **On-demand** (per TiB scanned) vs **Editions** (Standard, Enterprise, Enterprise Plus — autoscaling slots). Includes **BigQuery ML**, **BI Engine**, **BigLake** (Iceberg/Parquet over GCS/S3/Azure), and **BigQuery Omni**. Always set **partitioning, clustering, and `maximum_bytes_billed`**. |
| **Pub/Sub** | Global, serverless, at-least-once event ingestion & messaging | Decouples microservices, streams to Dataflow/BigQuery/Cloud Run; supports **Schema Validation**, **Dead-Letter Topics**, **BigQuery/GCS Subscriptions** (no Dataflow needed for simple ingestion!). |
| **Managed Service for Apache Kafka** | Workloads requiring native Kafka APIs, consumer groups, or Kafka Connect | Fully managed Kafka clusters inside your VPC. |
| **Dataflow** | Managed Apache Beam unified batch & streaming ETL | **Streaming Engine**, **Auto VM Selection**, **FlexRS** (discounted batch); use for complex windowing, enrichment, and stateful stream transforms. |
| **Dataproc** | Managed Apache Spark, Hadoop, Flink, Presto/Trino | **Dataproc Serverless** (zero cluster management for PySpark/Spark SQL) vs **Dataproc on GCE** (Spot/Secondary workers). |
| **Cloud Composer** | Managed Apache Airflow workflow orchestration | Complex DAGs across BigQuery, Dataproc, external APIs. Use **Cloud Workflows** instead for lightweight serverless API/service orchestration. |
| **Eventarc** | Serverless event routing (90+ GCP sources + custom/Pub/Sub) | Delivers CloudEvents directly to **Cloud Run**, **Cloud Run functions**, **GKE**, or **Workflows**. |
| **Cloud Tasks & Cloud Scheduler** | Rate-limited async HTTP task queues & managed cron | **Cloud Tasks** buffers spikes and throttles downstream DB/API calls; **Cloud Scheduler** triggers HTTP/Pub/Sub jobs on cron schedules. |
| **Apigee / API Gateway** | API management, monetization, rate limiting, OAuth/JWT enforcement | **Apigee** for full enterprise API lifecycle/analytics; **API Gateway** for lightweight serverless frontends. |

---

## 5. AI, Machine Learning & Agentic Platforms

| Service | Best For | Key Notes |
| :--- | :--- | :--- |
| **Vertex AI / Gemini Enterprise Agent Platform** | Unified enterprise AI & multi-agent platform | Includes **Gemini models**, **Model Garden** (first-party, open-weights, partner models), **Agent Development Kit (ADK)**, **Agent Engine** (managed runtime), **Vertex AI Search / RAG Engine**, **Feature Store**, **Pipelines**, and **Workbench**. |
| **Managed MCP & Data Agents** | Connecting AI agents securely to enterprise data | Native Model Context Protocol (MCP) integrations across GKE, BigQuery, Dataflow, and operational databases (AlloyDB/Spanner). |
| **Pre-trained Domain APIs** | Turnkey OCR, speech, translation, and video/vision | **Document AI**, **Cloud Vision**, **Speech-to-Text / Text-to-Speech**, **Cloud Translation**. |
| **Cloud TPUs & GPU VMs** | Large-scale foundation model training & high-throughput inference | TPUs (v5p/Trillium/v6e+) and NVIDIA A3/A4/G2 instances via GKE, Vertex AI, or GCE. |

---

## 6. Security, Identity & Governance

| Service | Purpose | Best Practices |
| :--- | :--- | :--- |
| **Cloud IAM & PAM** | Role-Based Access Control (Org/Folder/Project/Resource) | Use **Groups** (via Cloud Identity/Google Workspace), **Predefined/Custom roles**, **IAM Conditions**, **Deny Policies**, and **Privileged Access Manager (PAM)** for time-bound JIT admin access. Never grant `roles/owner` to automation. |
| **Workload Identity Federation (WIF)** | Keyless auth from GitHub Actions, GitLab, AWS, Azure, or OIDC | Replaces static Service Account JSON keys completely. |
| **Workforce Identity Federation** | Federated human login from Okta, Entra ID, Ping, etc. | Maps external IdP groups directly to GCP IAM without syncing Google accounts. |
| **Organization Policy Service** | Preventive guardrails inherited down Org → Folders → Projects | Enforce `iam.disableServiceAccountKeyCreation`, `compute.vmExternalIpAccess`, `storage.uniformBucketLevelAccess`, `constraints/gcp.resourceLocations`. |
| **Secret Manager** | Encrypted storage & versioning for API keys, DB credentials, certs | Enable automatic rotation where supported; grant `roles/secretmanager.secretAccessor` per-secret (not project-wide). |
| **Cloud KMS & Cloud HSM** | Encryption key management (CMEK / CSEK / EKM) | Use **Cloud KMS** for Customer-Managed Encryption Keys across GCS, BigQuery, Cloud SQL, AlloyDB, and GKE etcd. |
| **VPC Service Controls (VPC SC)** | Context-aware data exfiltration perimeter | Wraps sensitive projects (BigQuery, GCS, Vertex AI, AlloyDB) so stolen credentials cannot exfiltrate data outside authorized networks/identities. |
| **Security Command Center (SCC) & Google SecOps** | Posture management (CSPM), threat detection, SIEM/SOAR | **SCC** (Standard/Premium/Enterprise) detects misconfigurations & container/VM threats; **Google SecOps (Chronicle)** ingests petabyte-scale security telemetry. |
| **Binary Authorization** | Deploy-time cryptographic attestation for GKE & Cloud Run | Ensures only signed, vulnerability-scanned images from **Artifact Registry** can deploy to production. |

---

## 7. DevOps, IaC, Observability & FinOps

| Service | Purpose | Best Practices |
| :--- | :--- | :--- |
| **Infrastructure Manager** | Google-managed Terraform execution & state service | Native `gcloud infra-manager` previews & applies without maintaining external CI runners or GCS state plumbing. |
| **Terraform / Cloud Foundation Fabric** | Multi-cloud / GCP declarative IaC (`hashicorp/google`) | Use **Cloud Foundation Fabric (CFF) / Fabric FAST** blueprints for enterprise landing zones and project factories. |
| **Artifact Registry** | Universal private registry (Docker/OCI, Helm, npm, PyPI, Maven, APT/RPM) | Replaces retired GCR. Enable **Artifact Analysis** for automatic OS/language CVE scanning and **Cleanup Policies** to prune old images. |
| **Cloud Build & Cloud Deploy** | Serverless CI/CD & progressive delivery | **Cloud Build** builds/tests/scans; **Cloud Deploy** manages promotion pipelines (dev → staging → canary → prod) to **Cloud Run** and **GKE**. |
| **Cloud Logging & Log Analytics** | Centralized log ingestion, routing & SQL analysis | Route Org-level Audit/Admin/VPC Flow logs via **Aggregated Log Sinks** to a dedicated Logging project with **Log Analytics** enabled. |
| **Cloud Monitoring** | Metrics, dashboards, SLOs, Uptime Checks & Managed Prometheus | Alert on golden signals (latency, errors, saturation, traffic) and Cloud NAT/DB/GKE health. |
| **Cloud Trace & Cloud Profiler** | Distributed request tracing & continuous CPU/memory profiling | Instrument apps with **OpenTelemetry** for vendor-neutral traces and metrics. |
| **Cloud Billing, CUDs & Recommender** | FinOps cost visibility & automated optimization | Export **Detailed Billing** to BigQuery; set **Budget Alerts** (50%/80%/100%); use **Recommender** for idle VM/disk cleanup and **CUDs** (1-yr/3-yr) for steady workloads. |
