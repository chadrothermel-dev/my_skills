# Container Registry Discovery & Image Vetting Reference

## Contents
- [1. Search Order & Registry Catalog](#1-search-order--registry-catalog)
- [2. Live Search Commands (CLI & API)](#2-live-search-commands-cli--api)
- [3. Inspecting Tags, Architectures & Digests Without Pulling](#3-inspecting-tags-architectures--digests-without-pulling)
- [4. Image Vetting Rubric](#4-image-vetting-rubric)
- [5. Standard Comparison Output Template](#5-standard-comparison-output-template)

---

## 1. Search Order & Registry Catalog

Always check **Tier 1 (Docker Official Images)** first. Move down the ladder only when Tier 1 has no image for the workload, lacks a needed variant/extension (e.g., `pgvector`, ARM64), or the upstream vendor publishes exclusively on another registry.

| Tier | Registry | Prefix / URL | Best Known For | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Docker Hub — Official Images** | `docker.io/library/<name>` (short: `<name>`) | Core runtimes, DBs, proxies (`postgres`, `nginx`, `redis`, `python`, `node`, `golang`, `alpine`, `debian`) | Curated by Docker & upstream maintainers; check rate limits for unauthenticated pulls. |
| **2** | **Docker Hub — Verified Publishers & DSOS** | `docker.io/<org>/<name>` | Official vendor images on Hub (`grafana/grafana`, `hashicorp/vault`, `postgres/…`, `traefik`) | Verify the `OFFICIAL` / `VERIFIED PUBLISHER` / `SPONSORED OSS` badge—never trust lookalike org names. |
| **3** | **GitHub Container Registry (GHCR)** | `ghcr.io/<owner>/<image>` | Modern open-source apps, GitHub-hosted projects, CI artifacts | Tied directly to the upstream GitHub repo/org; no Docker Hub pull rate limits for public images. |
| **3** | **Quay.io (Red Hat)** | `quay.io/<org>/<image>` | Prometheus, CoreOS/etcd, Keycloak, Fedora/UBI, Kubernetes operators | Built-in Clair vulnerability reports on public repos. |
| **3** | **Microsoft Artifact Registry (MCR)** | `mcr.microsoft.com/<repo>` | `.NET`, `mssql/server`, PowerShell, Azure CLI, Playwright, Dev Containers | Official Microsoft distribution; no pull rate limits. |
| **3** | **Kubernetes & Distroless** | `registry.k8s.io/*`, `gcr.io/distroless/*` | Kubernetes system components; minimal shell-less runtime bases (`static-debian12`, `cc-debian12`, `python3-debian12`) | Distroless has no shell or package manager—greatly reduces CVE surface. |
| **3** | **AWS ECR Public** | `public.ecr.aws/<alias>/<image>` | AWS tools + official mirrors of popular Docker Hub images (`public.ecr.aws/docker/library/*`) | Useful mirror to avoid Docker Hub anonymous rate limits. |
| **3** | **Chainguard (Wolfi)** | `cgr.dev/chainguard/<image>` | Hardened, minimal, near-zero-CVE base & app images | Free developer tier typically exposes `:latest` / `:latest-dev`; pinned version tags often require a paid tier **[verify]**. |
| **4** | **LinuxServer.io** | `lscr.io/linuxserver/<app>` | Self-hosted/homelab apps (`jellyfin`, `plex`, `sonarr`, `wireguard`, `swag`) | Standardized `PUID`/`PGID`/`TZ` env vars and frequent security rebuilds. |
| **4** | **Bitnami** | `docker.io/bitnami/<app>` | Non-root packaged apps and Helm chart images | Verify current Bitnami catalog/licensing terms before adopting new images **[verify]**. |

---

## 2. Live Search Commands (CLI & API)

When shell or web tools are available, run live queries rather than guessing image names or tags.

### Step 1 — Docker Official Images First
```bash
# CLI: filter strictly to Docker Official Images
docker search --filter "is-official=true" --limit 15 "<term>"

# Docker Hub API v2: check if an official library repo exists and view recent tags
curl -s "https://hub.docker.com/v2/repositories/library/<name>/" | jq '{name, description, star_count, pull_count, last_updated}'
curl -s "https://hub.docker.com/v2/repositories/library/<name>/tags?page_size=20&ordering=last_updated" \
  | jq -r '.results[] | [.name, .last_updated, (.images | map(.architecture) | unique | join(","))] | @tsv'
```

### Step 2 — Docker Hub Broad Search (Verified Publishers & Community)
```bash
# Search all of Docker Hub sorted by stars/relevance
docker search --limit 20 "<term>"

# Docker Hub API v2 search
curl -s "https://hub.docker.com/v2/search/repositories/?query=<term>&page_size=15" \
  | jq -r '.results[] | [.repo_name, (if .is_official then "OFFICIAL" else "community" end), .star_count, .short_description] | @tsv'
```

### Step 3 — External Registries (GHCR, Quay, MCR, ECR Public, LinuxServer)
When Docker Official Images don't cover the request (or you want to compare upstream alternatives):
- **Web search queries** (preferred when registry search APIs require auth or lack global search):
  - `site:hub.docker.com/_/<term>` (Docker Official Images)
  - `site:github.com/orgs/<org>/packages` or `"ghcr.io/" "<term>" container`
  - `site:quay.io "<term>"`
  - `site:mcr.microsoft.com "<term>"`
  - `site:gallery.ecr.aws "<term>"`
  - `site:fleet.linuxserver.io "<term>"`
- **Quay.io public search API:**
  ```bash
  curl -s "https://quay.io/api/v1/find/repositories?query=<term>" \
    | jq -r '.results[:10][] | ["quay.io/" + .namespace.name + "/" + .name, .popularity, .description] | @tsv'
  ```

---

## 3. Inspecting Tags, Architectures & Digests Without Pulling

Use registry inspection tools so you can verify architectures (`amd64`/`arm64`), creation dates, and digests before pulling large images:

```bash
# Docker Buildx (built into modern Docker CLI)
docker buildx imagetools inspect <image>:<tag>

# Google crane (fast, zero-daemon)
crane ls <registry>/<repo> | tail -n 20
crane manifest <registry>/<repo>:<tag> | jq '.manifests[] | {platform: .platform, digest: .digest}'
crane digest <registry>/<repo>:<tag>

# Skopeo (inspect config, labels, env, architecture)
skopeo inspect docker://<registry>/<repo>:<tag> | jq '{Name, Digest, Created, Architecture, Os, Env}'

# Trivy vulnerability check against a remote image
trivy image --severity HIGH,CRITICAL <registry>/<repo>:<tag>
```

---

## 4. Image Vetting Rubric

Evaluate every candidate image across these 6 criteria:

1. **Provenance:** Is it a Docker Official Image, Verified Publisher, or published directly by the upstream project's official org?
2. **Maintenance:** Last push within the last 30–90 days (or actively patched for base OS CVEs)?
3. **Multi-Arch Support:** Does the manifest list include `linux/amd64` and `linux/arm64` (important for Apple Silicon devs and AWS Graviton / Azure Cobalt ARM nodes)?
4. **Security Posture:** Runs as non-root (or supports `USER`/`--user`), minimal base image (`slim`, `alpine`, `distroless`), low/zero critical fixable CVEs, publishes SBOM/provenance attestations.
5. **Pinning:** Recommend an explicit version tag (e.g., `postgres:17.2-alpine`) and show how to pin by digest (`postgres:17.2-alpine@sha256:<digest>`) for immutable production rollouts.
6. **Operational Fit:** Documented environment variables, persistent volume mount points, exposed ports, and healthcheck command.

---

## 5. Standard Comparison Output Template

When presenting image search results to the user, use this scannable table followed by a clear #1 recommendation and quick-start run/compose snippet:

| Rank | Image & Recommended Tag | Registry / Trust Tier | Architectures | Footprint / Base | Why Choose / Caveats |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1 (Recommended)** | `<image>:<pinned-tag>` | Docker Official Image (Tier 1) | `amd64`, `arm64` | Alpine / Slim | Official upstream support; minimal surface. |
| **2** | `<registry>/<org>/<image>:<tag>` | Upstream / DVP (Tier 2–3) | `amd64`, `arm64` | Distroless / Debian | Alternative if you need X feature or zero Docker Hub limits. |
| **3** | `<alt-image>:<tag>` | Community / Specialized (Tier 4) | `amd64`, `arm64` | Ubuntu / Alpine | Only if extra bundled extensions/plugins are required. |
