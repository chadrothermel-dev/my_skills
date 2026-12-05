# Docker Swarm & Kubernetes Containerization Reference

## Contents
- [1. Docker Swarm Architecture & Quorum Rules](#1-docker-swarm-architecture--quorum-rules)
- [2. Docker Swarm Production Stack Template](#2-docker-swarm-production-stack-template)
- [3. Docker Swarm Day-2 Operations, Rollbacks & Raft DR](#3-docker-swarm-day-2-operations-rollbacks--raft-dr)
- [4. Translating Docker / Compose to Production Kubernetes](#4-translating-docker--compose-to-production-kubernetes)
- [5. Hardened Kubernetes Workload Template (PSS Restricted)](#5-hardened-kubernetes-workload-template-pss-restricted)
- [6. Container-Level Kubernetes Troubleshooting](#6-container-level-kubernetes-troubleshooting)

---

## 1. Docker Swarm Architecture & Quorum Rules

| Manager Count | Quorum Required | Fault Tolerance (Lost Managers) | Recommendation |
| :--- | :--- | :--- | :--- |
| **1** | 1 | 0 | Dev/lab only; single point of failure. |
| **3** | 2 | 1 | Standard production small/medium Swarm. |
| **5** | 3 | 2 | High-availability production Swarm. |
| **2 or 4 (Even)** | 2 or 3 | 0 or 1 | **Never use even manager counts**—adds Raft overhead with no extra fault tolerance and split-brain risk. |

- **Firewall ports required between Swarm nodes:** TCP `2377` (cluster management), TCP/UDP `7946` (node discovery), UDP `4789` (VXLAN overlay), IP protocol `50` (ESP) when using encrypted overlays (`--opt encrypted`).
- **Control-plane isolation:** On larger Swarms, drain manager nodes (`docker node update --availability drain <mgr>`) so application workloads run strictly on worker nodes.
- **Persistent storage caveat:** Swarm does not include built-in distributed block storage. For stateful services, either pin to a labeled node (`node.labels.storage == fast`) with host/local backups, mount shared NFS/SMB/CephFS volumes, or run stateful databases outside Swarm (managed DB or dedicated VMs).

---

## 2. Docker Swarm Production Stack Template

Deploy with `docker stack deploy --with-registry-auth --prune -c stack.yaml <stack-name>`:

```yaml
services:
  api:
    image: ghcr.io/<org>/<app>:sha-abc1234
    networks:
      - frontend
      - backend
    ports:
      - target: 8080
        published: 8080
        protocol: tcp
        mode: ingress
    secrets:
      - source: db_password_v1
        target: db_password
        uid: "10001"
        gid: "10001"
        mode: 0400
    configs:
      - source: app_config_v1
        target: /etc/app/config.yaml
    healthcheck:
      test: ["CMD", "/server", "--healthcheck"]
      interval: 15s
      timeout: 3s
      retries: 3
      start_period: 10s
    deploy:
      mode: replicated
      replicas: 3
      endpoint_mode: vip
      placement:
        constraints:
          - node.role == worker
        preferences:
          - spread: node.labels.az
      resources:
        limits:
          cpus: "1.0"
          memory: 512M
        reservations:
          cpus: "0.25"
          memory: 128M
      update_config:
        parallelism: 1
        delay: 10s
        order: start-first          # Zero-downtime: start new healthy task before stopping old
        failure_action: rollback    # Automatic rollback if new task fails healthcheck
        monitor: 30s
      rollback_config:
        parallelism: 1
        delay: 5s
        order: stop-first
      restart_policy:
        condition: on-failure
        delay: 5s
        max_attempts: 3

networks:
  frontend:
    driver: overlay
    driver_opts:
      encrypted: "true"
  backend:
    driver: overlay
    internal: true
    driver_opts:
      encrypted: "true"

secrets:
  db_password_v1:
    external: true

configs:
  app_config_v1:
    external: true
```

*Secret/Config rotation pattern:* Swarm secrets and configs are immutable. Create a new versioned object (`db_password_v2`), update the stack file to point `source: db_password_v2` (keeping `target: db_password`), run `docker stack deploy`, verify rollout, then remove `db_password_v1`.

---

## 3. Docker Swarm Day-2 Operations, Rollbacks & Raft DR

```bash
# Inspect cluster nodes, service state, and failed tasks (no-trunc shows full error!)
docker node ls
docker stack services <stack>
docker service ps --no-trunc <stack>_api
docker service logs --tail 100 --timestamps <stack>_api

# Manual rollback of a service to previous spec
docker service rollback <stack>_api

# Graceful node maintenance (drains tasks to other nodes before patching/reboot)
docker node update --availability drain <node>
# ... perform OS maintenance ...
docker node update --availability active <node>

# Raft autolock (encrypts Raft logs & TLS keys at rest; requires unlock key after daemon restart)
docker swarm init --autolock
# Or on an existing Swarm:
docker swarm update --autolock=true
```

### Swarm Raft Backup & Restore
1. **Backup (from a manager):** Stop Docker on one manager (so quorum stays up on the remaining 2 of 3), archive `/var/lib/docker/swarm`, and restart Docker. Store the archive + autolock unlock key securely offline.
2. **Restore (disaster recovery):** **DESTRUCTIVE to existing local Swarm state.** Stop Docker on the recovery manager, replace `/var/lib/docker/swarm` from backup, start Docker, and run `docker swarm init --force-new-cluster --advertise-addr <IP>`. Verify services (`docker service ls`), then re-join replacement managers and workers.

---

## 4. Translating Docker / Compose to Production Kubernetes

When moving a containerized app from Docker Compose or Swarm to Kubernetes, map concepts explicitly—avoid blindly trusting auto-converters without hardening the output:

| Docker / Compose Concept | Kubernetes Equivalent | Key Pitfall to Fix |
| :--- | :--- | :--- |
| `services.<app>` (stateless) | `Deployment` + `Service` (`ClusterIP`) | Add `PodDisruptionBudget` (`minAvailable: 1`) and `topologySpreadConstraints`. |
| `services.<db>` (stateful) | `StatefulSet` + `volumeClaimTemplates` + Headless `Service` | Prefer a managed database or dedicated Operator (e.g., CloudNativePG) over hand-rolled DB manifests. |
| `ports: "80:8080"` | `Service` + **Gateway API** (`Gateway` + `HTTPRoute`) | Do not use retired community `ingress-nginx` for new clusters. |
| `HEALTHCHECK` | `startupProbe` + `readinessProbe` + `livenessProbe` | Never put a slow startup check in `livenessProbe` alone or K8s will kill-loop the pod. |
| `env_file` / `secrets` | `ConfigMap` + `Secret` (or External Secrets Operator) | Never commit raw `Secret` YAML to Git; use ESO / Sealed Secrets / CSI Secrets Store. |
| `deploy.resources` | `resources.requests` & `resources.limits` | Always set `requests` for scheduling; avoid overly tight CPU `limits` that cause CFS throttling on latency-sensitive apps (keep memory `requests == limits` for Guaranteed QoS on critical services). |
| `restart: always` | Controlled by `Deployment` / `StatefulSet` | Ensure PID 1 handles `SIGTERM` and add a `preStop` sleep (`5s`) so endpoints drain from kube-proxy/CNI before the app stops accepting connections. |

---

## 5. Hardened Kubernetes Workload Template (PSS Restricted)

Meets Kubernetes **Pod Security Standards (`restricted`)** out of the box:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: app-api
  namespace: <namespace>
spec:
  replicas: 3
  revisionHistoryLimit: 5
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0
      maxSurge: 1
  selector:
    matchLabels:
      app.kubernetes.io/name: app-api
  template:
    metadata:
      labels:
        app.kubernetes.io/name: app-api
    spec:
      automountServiceAccountToken: false
      terminationGracePeriodSeconds: 30
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        runAsGroup: 10001
        fsGroup: 10001
        seccompProfile:
          type: RuntimeDefault
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: topology.kubernetes.io/zone
          whenUnsatisfiable: ScheduleAnyway
          labelSelector:
            matchLabels:
              app.kubernetes.io/name: app-api
      containers:
        - name: api
          image: ghcr.io/<org>/<app>:sha-abc1234
          imagePullPolicy: IfNotPresent
          ports:
            - name: http
              containerPort: 8080
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
          resources:
            requests:
              cpu: "100m"
              memory: "128Mi"
            limits:
              memory: "256Mi"
          startupProbe:
            httpGet: { path: /healthz, port: http }
            failureThreshold: 30
            periodSeconds: 2
          readinessProbe:
            httpGet: { path: /readyz, port: http }
            periodSeconds: 5
            timeoutSeconds: 2
          livenessProbe:
            httpGet: { path: /healthz, port: http }
            periodSeconds: 15
            timeoutSeconds: 2
          lifecycle:
            preStop:
              exec:
                command: ["/bin/sh", "-c", "sleep 5"] # Omit or use native graceful drain on distroless
          volumeMounts:
            - name: tmp
              mountPath: /tmp
      volumes:
        - name: tmp
          emptyDir: {}
```

---

## 6. Container-Level Kubernetes Troubleshooting

| Symptom | First Diagnostic Commands | Common Container Root Causes |
| :--- | :--- | :--- |
| **`ImagePullBackOff`** | `kubectl describe pod <pod> -n <ns>` | Bad tag/typo, missing `imagePullSecrets`, Docker Hub rate limit, or architecture mismatch (`exec format error` if pulled wrong arch). |
| **`CrashLoopBackOff`** | `kubectl logs <pod> -n <ns> --previous` | Missing env/secret, bad `ENTRYPOINT`, permission denied under `runAsNonRoot` or `readOnlyRootFilesystem`. |
| **`OOMKilled` (Exit 137)** | `kubectl describe pod <pod> -n <ns>` | Container exceeded `resources.limits.memory`; tune app heap/GOMEMLIMIT or raise memory limit. |
| **`CreateContainerConfigError`** | `kubectl describe pod <pod> -n <ns>` | Referenced `Secret` or `ConfigMap` missing or key name mismatch. |
| **Debug distroless pod** | `kubectl debug -it <pod> -n <ns> --image=nicolaka/netshoot --target=<container>` | Uses ephemeral debug containers without modifying the Deployment. |

*For cluster-level Kubernetes architecture (control plane HA, etcd restore, Cilium/Calico CNI, CSI storage, ArgoCD/Flux, Kyverno), pair this skill with `/kubernetes-platform`.*
