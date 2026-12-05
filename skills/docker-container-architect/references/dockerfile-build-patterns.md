# Custom Container Builds, Dockerfiles & CI/CD Push Patterns

## Contents
- [1. Production Multi-Stage Dockerfile Templates](#1-production-multi-stage-dockerfile-templates)
- [2. Mandatory `.dockerignore` Baseline](#2-mandatory-dockerignore-baseline)
- [3. BuildKit, Multi-Arch Buildx & Bake](#3-buildkit-multi-arch-buildx--bake)
- [4. Git Push → Build, Scan, Sign & Push Pipeline (GitHub Actions)](#4-git-push--build-scan-sign--push-pipeline-github-actions)
- [5. Docker Compose v2 Production-Ready Patterns](#5-docker-compose-v2-production-ready-patterns)
- [6. Container Lifecycle & Debugging Commands](#6-container-lifecycle--debugging-commands)

---

## 1. Production Multi-Stage Dockerfile Templates

Always check the latest patch version of each base image before committing (**[verify]**).

### Node.js / TypeScript (Minimal Non-Root)
```dockerfile
# syntax=docker/dockerfile:1

FROM node:22-bookworm-slim AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm \
    npm ci

FROM deps AS build
COPY tsconfig.json ./
COPY src ./src
RUN npm run build && npm prune --omit=dev

FROM node:22-bookworm-slim AS runtime
WORKDIR /app
ENV NODE_ENV=production

RUN groupadd --gid 10001 app && useradd --uid 10001 --gid 10001 --shell /sbin/nologin app
COPY --from=build --chown=10001:10001 /app/node_modules ./node_modules
COPY --from=build --chown=10001:10001 /app/dist ./dist
COPY --from=build --chown=10001:10001 /app/package.json ./package.json

USER 10001:10001
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD node -e "fetch('http://127.0.0.1:3000/healthz').then(r => process.exit(r.ok ? 0 : 1)).catch(() => process.exit(1))"
ENTRYPOINT ["node", "dist/index.js"]
```

### Python (uv / venv, glibc-slim for Native Wheels)
```dockerfile
# syntax=docker/dockerfile:1

FROM python:3.13-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev

COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

FROM python:3.13-slim AS runtime
WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

RUN groupadd --gid 10001 app && useradd --uid 10001 --gid 10001 --shell /sbin/nologin app
COPY --from=builder --chown=10001:10001 /app/.venv /app/.venv
COPY --from=builder --chown=10001:10001 /app/src /app/src

USER 10001:10001
EXPOSE 8000
ENTRYPOINT ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Go (Static Binary + Distroless)
```dockerfile
# syntax=docker/dockerfile:1

FROM golang:1.24-bookworm AS builder
WORKDIR /src
COPY go.mod go.sum ./
RUN --mount=type=cache,target=/go/pkg/mod go mod download

COPY . .
ARG TARGETOS TARGETARCH
RUN --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH \
    go build -trimpath -ldflags="-s -w" -o /out/server ./cmd/server

FROM gcr.io/distroless/static-debian12:nonroot AS runtime
COPY --from=builder /out/server /server
USER nonroot:nonroot
EXPOSE 8080
ENTRYPOINT ["/server"]
```

### Passing Build-Time Secrets Safely (Private Package Feeds)
Never use `ARG NPM_TOKEN` (leaks in `docker history`). Use BuildKit secret mounts:
```dockerfile
RUN --mount=type=secret,id=npmrc,target=/root/.npmrc npm ci
```
```bash
docker buildx build --secret id=npmrc,src=.npmrc -t <registry>/<org>/<app>:sha-abc1234 .
```

---

## 2. Mandatory `.dockerignore` Baseline

```dockerignore
.git
.gitignore
.github
.env
.env.*
*.pem
*.key
node_modules
.venv
__pycache__
*.pyc
dist
build
coverage
.pytest_cache
.vscode
.idea
Dockerfile*
compose*.yaml
docker-compose*.yml
README.md
```

---

## 3. BuildKit, Multi-Arch Buildx & Bake

### Multi-Arch Build & Push
```bash
# Create and bootstrap a container-driver builder once (required for multi-arch + attestations)
docker buildx create --name multiarch --driver docker-container --bootstrap --use

# Build for amd64 + arm64, attach SBOM & provenance, and push directly to registry
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  --sbom=true \
  --provenance=mode=max \
  -t <registry>/<org>/<app>:v1.0.0 \
  -t <registry>/<org>/<app>:sha-$(git rev-parse --short HEAD) \
  --push .
```

### Declarative Multi-Service Builds (`docker-bake.hcl`)
```hcl
variable "REGISTRY" { default = "ghcr.io/<org>" }
variable "TAG"      { default = "dev" }

group "default" {
  targets = ["api", "worker"]
}

target "common" {
  platforms = ["linux/amd64", "linux/arm64"]
  attest = [
    { type = "sbom" },
    { type = "provenance", mode = "max" }
  ]
}

target "api" {
  inherits   = ["common"]
  context    = "./api"
  dockerfile = "Dockerfile"
  tags       = ["${REGISTRY}/api:${TAG}"]
}

target "worker" {
  inherits   = ["common"]
  context    = "./worker"
  dockerfile = "Dockerfile"
  tags       = ["${REGISTRY}/worker:${TAG}"]
}
```
Run with `docker buildx bake --push` (or `--print` to dry-run the resolved build plan).

---

## 4. Git Push → Build, Scan, Sign & Push Pipeline (GitHub Actions)

Trigger automatically on code pushes to `main` or version tags, push to GHCR (or swap login action for Docker Hub / ACR / ECR), scan with Trivy, and sign with Cosign (OIDC keyless):

```yaml
name: Build, Scan & Push Container
on:
  push:
    branches: [main]
    tags: ["v*.*.*"]
  pull_request:

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  build-and-push:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
      id-token: write # Required for Cosign OIDC signing

    steps:
      - uses: actions/checkout@v4

      - name: Set up QEMU & Buildx
        uses: docker/setup-qemu-action@v3
      - uses: docker/setup-buildx-action@v3

      - name: Log in to GHCR
        if: github.event_name != 'pull_request'
        uses: docker/login-action@v3
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: Extract metadata (tags & labels)
        id: meta
        uses: docker/metadata-action@v5
        with:
          images: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}
          tags: |
            type=sha,prefix=sha-
            type=semver,pattern={{version}}
            type=semver,pattern={{major}}.{{minor}}

      - name: Build single-arch image for Trivy scan
        uses: docker/build-push-action@v6
        with:
          context: .
          load: true
          tags: scan-target:local
          cache-from: type=gha
          cache-to: type=gha,mode=max

      - name: Scan image with Trivy
        uses: aquasecurity/trivy-action@0.28.0
        with:
          image-ref: scan-target:local
          severity: HIGH,CRITICAL
          ignore-unfixed: true
          exit-code: "1"

      - name: Build and push multi-arch image
        id: push
        if: github.event_name != 'pull_request'
        uses: docker/build-push-action@v6
        with:
          context: .
          platforms: linux/amd64,linux/arm64
          push: true
          sbom: true
          provenance: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha
          cache-to: type=gha,mode=max

      - name: Sign image digest with Cosign
        if: github.event_name != 'pull_request'
        uses: sigstore/cosign-installer@v3
      - if: github.event_name != 'pull_request'
        run: cosign sign --yes "${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}@${{ steps.push.outputs.digest }}"
```
*(Verify action major/minor versions before pinning to full commit SHAs in security-sensitive repos **[verify]**.)*

---

## 5. Docker Compose v2 Production-Ready Patterns

- Omit the obsolete top-level `version:` key.
- Use explicit user-defined networks (enables embedded DNS by service name and isolates backend DBs with `internal: true`).
- Always define `healthcheck`, `restart: unless-stopped`, `read_only: true` (with `tmpfs: [/tmp]`), `security_opt: [no-new-privileges:true]`, `cap_drop: [ALL]`, and `deploy.resources.limits`.
- Use `depends_on: { db: { condition: service_healthy } }` so apps wait for DB readiness rather than container start.
- Use `docker compose watch` for fast local inner-loop development without polluting production `compose.yaml`.

---

## 6. Container Lifecycle & Debugging Commands

```bash
# Inspect live health, exit code, OOMKilled status, and mounts
docker inspect --format '{{.State.Status}} | Exit={{.State.ExitCode}} | OOM={{.State.OOMKilled}} | Health={{if .State.Health}}{{.State.Health.Status}}{{end}}' <container>

# Resource usage & logs
docker stats --no-stream
docker logs --tail 200 --timestamps --follow <container>

# Debug a distroless/minimal container (no shell inside) using a sidecar network/PID namespace
docker run --rm -it --network container:<target> --pid container:<target> nicolaka/netshoot

# Safe disk reclamation (preview first before pruning!)
docker system df -v
# DESTRUCTIVE: removes stopped containers, unused networks, and dangling images (safe)
docker system prune
# HIGH-IMPACT DESTRUCTIVE: also deletes ALL unused images and build cache (never pass --volumes unless intentional!)
docker system prune -a
```
