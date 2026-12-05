# Application Hosting BCDR Best Practices

This reference covers BCDR for Azure's primary application hosting platforms:

- **Azure App Service** (Web Apps, API Apps, Function Apps)
- **Azure Container Apps (ACA)**
- **Azure Kubernetes Service (AKS)**

---

## Azure App Service

### Availability & Redundancy

| Feature | Recommendation |
|---|---|
| App Service Plan SKU | **Premium v3 (P1v3+)** for production — supports zone redundancy |
| Zone Redundancy | **Enable** (requires Premium v3 or Isolated v2 with ≥3 instances) |
| Min instance count | **3** (one per zone) for zone-redundant deployments |
| Auto-scale | Configure to handle load spikes and maintain zone distribution |
| Health check | **Enable** `/healthz` endpoint — App Service removes unhealthy instances from rotation |

### Deployment Slots

- Use **staging slots** for blue-green deployments.
- Slots provide zero-downtime deployments and instant rollback via swap.
- Slot settings (connection strings, app settings) can be "sticky" to
  prevent production credentials leaking to staging.

### Backup

- Use **App Service Backup** for full app + database snapshots.
- Schedule daily backups for Tier 1-2 apps.
- Backups are stored in a linked Storage Account — ensure this account has
  appropriate replication (RA-GRS/RA-GZRS).
- Maximum backup size: 10 GB (app + database).
- For larger apps, use Azure Backup or custom backup scripts.

### Disaster Recovery

1. **Multi-region deployment with Azure Front Door**:
   - Deploy the app in **2 regions** (primary + DR).
   - Use **Azure Front Door** with health probes to route traffic.
   - Front Door provides global load balancing, SSL offloading, and
     automatic failover (< 30 seconds).
2. **App Service Environment (ASE)** for isolated, dedicated deployments
   requiring VNet integration and higher security compliance.
3. **Infrastructure as Code**: Maintain Bicep/Terraform for the full app
   stack. DR deployment should be a pipeline trigger, not a manual process.

### Backing Services DR

| Backend | DR Approach |
|---|---|
| Azure SQL | Active geo-replication or auto-failover groups |
| Cosmos DB | Multi-region writes or automatic failover |
| Redis Cache | Geo-replication (Premium/Enterprise tier) |
| Azure Storage | RA-GRS / RA-GZRS |

> [!IMPORTANT]
> The app itself is only part of the story. You must also DR the databases,
> caches, and storage accounts behind it. A restored app pointing to an
> unavailable database is still an outage.

---

## Azure Container Apps (ACA)

### Availability

- Container Apps runs on an **environment** backed by a managed Kubernetes
  cluster.
- **Zone redundancy**: Enable at environment creation (cannot be changed
  later). Requires a VNet and workload profile environment.
- Set minimum replicas ≥ 3 for zone-distributed workloads.
- Use **revision-based traffic splitting** for canary / blue-green
  deployments.

### Disaster Recovery

1. **Multi-region with Azure Front Door or Traffic Manager**:
   - Deploy the Container App environment in 2 regions.
   - Use Front Door for global routing with health probes.
2. **Dapr (if used)**: Ensure Dapr components (state stores, pub/sub) are
   configured for the DR region with appropriate connection strings.
3. **Container image availability**: Push images to **Azure Container
   Registry (ACR)** with **geo-replication** enabled. This ensures images
   are available in the DR region without cross-region pull latency.
4. **IaC deployment**: Entire Container Apps environment should be
   deployable via Bicep/Terraform pipeline.

### Scaling & Resilience

- Use **KEDA scaling rules** for event-driven workloads (queue length,
  HTTP concurrency, custom metrics).
- Configure **liveness** and **readiness probes** on all containers.
- Set **max replicas** to prevent runaway scaling during traffic spikes.

---

## Azure Kubernetes Service (AKS)

### Cluster-Level Availability

| Feature | Recommendation |
|---|---|
| Availability Zones | Deploy node pools across **3 zones** |
| Uptime SLA | Enable **Standard tier** (99.95% SLA for zone-redundant) or **Premium tier** (99.99%) |
| System node pool | Dedicated system node pool with ≥ 2 nodes |
| User node pools | Separate pools per workload type (CPU, GPU, memory-optimised) |
| Cluster auto-scaler | Enable with min/max node counts per pool |
| Pod Disruption Budgets (PDB) | Define PDBs for critical workloads to prevent simultaneous pod evictions |

### Application-Level Resilience

- Use **pod anti-affinity** to spread replicas across nodes and zones.
- Deploy ≥ 3 replicas for critical workloads.
- Use **Horizontal Pod Autoscaler (HPA)** for dynamic scaling.
- Define resource requests and limits to prevent noisy-neighbour issues.
- Use **liveness**, **readiness**, and **startup probes** for all workloads.

### Backup & DR

1. **Azure Backup for AKS**:
   - Backs up cluster resources (deployments, services, PVs) and persistent
     volume data.
   - Schedule daily backups for the entire cluster or specific namespaces.
   - Supports cross-region restore with a GRS vault.
2. **Velero** (open-source alternative):
   - Backs up Kubernetes resources and persistent volumes.
   - Restores into the same or a different cluster.
3. **Multi-cluster DR**:
   - Deploy a secondary AKS cluster in the DR region.
   - Use **Azure Front Door** or a service mesh (e.g., Istio multi-cluster)
     for traffic routing.
   - Use **GitOps** (Flux, Argo CD) to keep both clusters in sync from a
     single Git repository.
4. **ACR Geo-Replication**: Ensure container images are available in both
   regions.

### Networking

- Use **Azure CNI** for pod-level VNet integration.
- Deploy an **internal load balancer** for internal workloads.
- Use **Azure Application Gateway Ingress Controller (AGIC)** or
  **NGINX Ingress** for external-facing services.
- Ensure the DR cluster's VNet can reach required backend services
  (databases, Key Vaults, etc.).

---

## Cross-Cutting: CI/CD for DR

Regardless of the hosting platform, your CI/CD pipeline should:

1. **Deploy to both regions** as part of the standard release process (even
   if the DR region is dormant / scaled to zero).
2. **Run smoke tests** against the DR deployment after every release.
3. **Store IaC templates** in version control (not as manual portal
   configurations).
4. **Use parameterised templates** so that region, resource names, and
   connection strings are environment-specific variables.

---

## Monitoring & Alerting (All Platforms)

| Signal | Alert Threshold | Action |
|---|---|---|
| HTTP 5xx error rate | > 1% over 5 min | Investigate; consider failover |
| Response latency (P95) | > 2x baseline | Investigate scaling or region health |
| Instance/replica health | Any unhealthy > 5 min | Auto-replace (built-in for App Service, ACA, AKS) |
| Deployment failure | Any failed deployment | Block pipeline; notify team |
| Certificate expiry | < 30 days | Auto-renew via Key Vault integration |

- Use **Application Insights** (or OpenTelemetry) for distributed tracing,
  request metrics, and dependency tracking across all platforms.
- Configure **availability tests** (URL ping or multi-step) to continuously
  validate the application from multiple global locations.

---

## Cost Optimisation

| Strategy | Platform | Detail |
|---|---|---|
| Scale DR to 0/1 replicas | ACA, AKS | Scale up on failover only |
| Use consumption plan for DR Functions | App Service | Pay-per-execution in DR |
| Spot node pools (non-critical DR workloads) | AKS | Up to 90% savings; interruptible |
| Free tier App Service for DR placeholder | App Service | Keeps config; no compute cost |
| Shared ACR with geo-replication | All | One registry, multi-region image availability |
