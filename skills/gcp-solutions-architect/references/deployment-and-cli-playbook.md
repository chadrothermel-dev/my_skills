# GCP Deployment, `gcloud` CLI & Day-2 Operations Playbook

*Reference for `gcp-solutions-architect`. Replace `<PLACEHOLDER>` values with your environment's IDs. Always run dry-runs/previews before applying destructive or org-wide changes.*

---

## 1. `gcloud` CLI Essentials & Safe Operating Patterns

### Named Configurations (Avoid Deploying to the Wrong Project)
```bash
# Create isolated profiles for dev, prod, or client environments
gcloud config configurations create prod-platform
gcloud config set project <PROD_PROJECT_ID>
gcloud config set compute/region us-east1
gcloud config set compute/zone us-east1-b

# Switch between environments cleanly
gcloud config configurations list
gcloud config configurations activate prod-platform
```

### Impersonate Service Accounts (Instead of Downloading Keys)
```bash
# Run commands as a target SA using your own short-lived credentials
gcloud storage buckets list \
  --impersonate-service-account="<TERRAFORM_SA>@<PROJECT_ID>.iam.gserviceaccount.com"
```

### Inspect, Filter & Format Output
```bash
# Find all IAM bindings for a specific principal
gcloud projects get-iam-policy <PROJECT_ID> \
  --flatten="bindings[].members" \
  --filter="bindings.members:<USER_OR_SA>" \
  --format="table(bindings.role)"

# List enabled APIs
gcloud services list --enabled --project=<PROJECT_ID> --format="value(config.name)"
```

---

## 2. Landing Zone & Project Factory Bootstrap

### Recommended Resource Hierarchy
```text
Organization (example.com)
├── fldr-bootstrap      # Terraform/Infra Manager state, WIF, Org-level SAs
├── fldr-common         # Shared VPC Host, Centralized Logging/SCC, Artifact Registry
├── fldr-prod           # Prod Service Projects (attached to Shared VPC)
├── fldr-nonprod        # Staging / QA Service Projects
└── fldr-sandbox        # Isolated experiments (strict budget alerts)
```

### Essential Organization Policies (Apply at Org or Folder)
- `constraints/iam.disableServiceAccountKeyCreation` → `true` (blocks static JSON keys)
- `constraints/compute.vmExternalIpAccess` → `denyAll` (or allowlist only bastion/NAT/LB)
- `constraints/storage.uniformBucketLevelAccess` → `true`
- `constraints/storage.publicAccessPrevention` → `true`
- `constraints/sql.restrictPublicIp` → `true`
- `constraints/gcp.resourceLocations` → restrict to approved regions (e.g., `in:us-locations`)

### Centralized Organization Log Sink (Audit + VPC Flow Logs)
```bash
# Create a centralized Log Bucket in your logging project first, then sink Org logs:
gcloud logging sinks create org-central-audit-sink \
  "logging.googleapis.com/projects/<LOGGING_PROJECT_ID>/locations/us-east1/buckets/org-audit-logs" \
  --organization=<ORG_ID> \
  --include-children \
  --log-filter='logName:("cloudaudit.googleapis.com" OR "compute.googleapis.com/vpc_flows")'
```

---

## 3. Infrastructure as Code: Terraform & Infrastructure Manager

### Option A: Google Cloud Infrastructure Manager (Managed Terraform)
```bash
# 1. Preview changes (dry-run) before applying
gcloud infra-manager previews create <PREVIEW_ID> \
  --location=us-east1 \
  --service-account="projects/<PROJECT_ID>/serviceAccounts/<INFRA_MGR_SA>@<PROJECT_ID>.iam.gserviceaccount.com" \
  --git-source-repo="https://github.com/<ORG>/<REPO>" \
  --git-source-directory="infra/envs/prod" \
  --git-source-ref="main"

# 2. Inspect preview results, then apply
gcloud infra-manager deployments apply projects/<PROJECT_ID>/locations/us-east1/deployments/<DEPLOYMENT_ID> \
  --service-account="projects/<PROJECT_ID>/serviceAccounts/<INFRA_MGR_SA>@<PROJECT_ID>.iam.gserviceaccount.com" \
  --git-source-repo="https://github.com/<ORG>/<REPO>" \
  --git-source-directory="infra/envs/prod" \
  --git-source-ref="main"
```

### Option B: Standard Terraform Reference Pattern (Private Cloud Run + Direct VPC Egress + Secret Manager)
```hcl
terraform {
  required_version = ">= 1.6"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }
  backend "gcs" {
    bucket = "<TF_STATE_BUCKET>"
    prefix = "envs/prod/app"
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# Dedicated least-privilege runtime Service Account
resource "google_service_account" "app_runtime" {
  account_id   = "${var.app_name}-runtime"
  display_name = "${var.app_name} Cloud Run Runtime SA"
}

resource "google_secret_manager_secret_iam_member" "db_pass_access" {
  secret_id = google_secret_manager_secret.db_password.secret_id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.app_runtime.email}"
}

resource "google_cloud_run_v2_service" "app" {
  name     = var.app_name
  location = var.region
  ingress  = "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"

  template {
    service_account = google_service_account.app_runtime.email

    vpc_access {
      network_interfaces {
        network    = var.shared_vpc_network_id
        subnetwork = var.shared_vpc_subnet_id
      }
      egress = "PRIVATE_RANGES_ONLY"
    }

    containers {
      image = "${var.region}-docker.pkg.dev/${var.artifact_project_id}/${var.repo_name}/${var.app_name}:${var.image_tag}"

      env {
        name = "DB_PASSWORD"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.db_password.secret_id
            version = "latest"
          }
        }
      }

      resources {
        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
      }
    }

    scaling {
      min_instance_count = 1
      max_instance_count = 20
    }
  }
}
```

---

## 4. Keyless CI/CD with Workload Identity Federation (GitHub Actions)

Never export a Service Account JSON key for GitHub Actions. Configure WIF once:

```bash
# 1. Create Workload Identity Pool & OIDC Provider for GitHub
gcloud iam workload-identity-pools create "github-pool" \
  --project="<PROJECT_ID>" --location="global" \
  --display-name="GitHub Actions Pool"

gcloud iam workload-identity-pools providers create-oidc "github-provider" \
  --project="<PROJECT_ID>" --location="global" \
  --workload-identity-pool="github-pool" \
  --display-name="GitHub OIDC" \
  --attribute-mapping="google.subject=assertion.sub,attribute.actor=assertion.actor,attribute.repository=assertion.repository" \
  --attribute-condition="assertion.repository_owner == '<GITHUB_ORG>'" \
  --issuer-uri="https://token.actions.githubusercontent.com"

# 2. Allow a specific repo to impersonate the deploy SA
gcloud iam service-accounts add-iam-policy-binding "<DEPLOY_SA>@<PROJECT_ID>.iam.gserviceaccount.com" \
  --project="<PROJECT_ID>" \
  --role="roles/iam.workloadIdentityUser" \
  --member="principalSet://iam.googleapis.com/projects/<PROJECT_NUMBER>/locations/global/workloadIdentityPools/github-pool/attribute.repository/<GITHUB_ORG>/<REPO>"
```

---

## 5. Container Build, Artifact Registry & Cloud Deploy

```bash
# 1. Create an Artifact Registry repository (replaces retired GCR)
gcloud artifacts repositories create <REPO_NAME> \
  --repository-format=docker \
  --location=<REGION> \
  --description="Production container images"

# 2. Build & push via Cloud Build (no local Docker daemon needed)
gcloud builds submit --tag "<REGION>-docker.pkg.dev/<PROJECT_ID>/<REPO_NAME>/<IMAGE>:<TAG>" .

# 3. Create a Cloud Deploy release to promote through dev -> prod
gcloud deploy releases create "rel-<TAG>" \
  --delivery-pipeline=<PIPELINE_NAME> \
  --region=<REGION> \
  --images="<IMAGE>=<REGION>-docker.pkg.dev/<PROJECT_ID>/<REPO_NAME>/<IMAGE>:<TAG>"
```

---

## 6. Day-2 Operations, Troubleshooting & FinOps

### Networking & Connectivity Diagnostics
```bash
# Run a Network Intelligence Center Connectivity Test (source -> destination)
gcloud network-management connectivity-tests create test-app-to-db \
  --source-instance="projects/<PROJECT_ID>/zones/<ZONE>/instances/<VM_NAME>" \
  --destination-ip-address="<DB_PRIVATE_IP>" \
  --destination-port=5432 \
  --protocol=TCP

# SSH to a private VM without a public IP via IAP
gcloud compute ssh <VM_NAME> --zone=<ZONE> --project=<PROJECT_ID> --tunnel-through-iap
```

### Log Analytics (SQL in Cloud Logging)
Use **Log Analytics** (BigQuery-powered SQL in Cloud Logging) to inspect Cloud Armor blocks or VPC Flow Log drops:
```sql
-- Top blocked IPs by Cloud Armor in the last 24 hours
SELECT
  json_value(json_payload, '$.enforcedSecurityPolicy.name') AS policy_name,
  http_request.remote_ip,
  COUNT(*) AS blocked_count
FROM `<PROJECT_ID>.global._Default._Default`
WHERE log_id = 'requests'
  AND json_value(json_payload, '$.enforcedSecurityPolicy.outcome') = 'DENY'
  AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
GROUP BY 1, 2
ORDER BY blocked_count DESC
LIMIT 25;
```

### GKE & Cloud Run Quick Triage
```bash
# Cloud Run: check recent revisions, traffic split, and logs
gcloud run revisions list --service=<SERVICE_NAME> --region=<REGION>
gcloud run services logs read <SERVICE_NAME> --region=<REGION> --limit=50

# GKE: fetch credentials and inspect failing pods/events
gcloud container clusters get-credentials <CLUSTER_NAME> --region=<REGION> --project=<PROJECT_ID>
kubectl get pods -A --field-selector=status.phase!=Running
kubectl get events -A --sort-by='.lastTimestamp' | tail -n 30
```

### FinOps & Cost Hygiene
```bash
# Check Google Cloud Recommender for idle VMs / unattached disks / CUD opportunities
gcloud recommender recommendations list \
  --project=<PROJECT_ID> \
  --location=<REGION> \
  --recommender=google.compute.instance.IdleResourceRecommender
```
- **BigQuery Cost Guardrail:** Always pass `--maximum_bytes_billed` in automated queries or configure project-level custom cost controls in BigQuery.
- **Destructive Action Rollback Rule:** Before deleting a project (`gcloud projects delete`), removing IAM roles, or modifying Shared VPC firewall rules, export current state (`gcloud projects get-iam-policy`, `gcloud compute firewall-rules list --format=json > backup.json`) and verify backups/snapshots exist.
