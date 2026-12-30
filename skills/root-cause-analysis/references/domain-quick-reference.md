# Domain-Specific RCA Quick Reference

Read only the section matching the system under investigation. Every entry focuses on **read-only discriminating checks** that rule branches in or out. Verify version-specific flags before running on older/newer releases.

---

## 1. Windows / Active Directory / Entra ID

| Common Symptom | Candidate Causes to Keep Open | Fast Read-Only Check |
| :--- | :--- | :--- |
| AD replication failure | DNS SRV/A mismatch, clock skew >5m, RPC/firewall port blocked, tombstoned DC, cert/LDAPS issue | `repadmin /showrepl`; `repadmin /replsummary`; `w32tm /monitor`; Event IDs `2042`, `1988`, `1311`, `1865` |
| Random Kerberos / auth failures | Time skew, duplicate SPN, DNS pointing to wrong DC/VIP, NTLM fallback blocked, KRBTGT/password mismatch | `klist`; `setspn -X`; `nltest /sc_verify:<domain>`; Security Event IDs `4768`, `4771`, `4625` |
| GPO not applying | Link/enforced/security-filtering, WMI filter, loopback mode, slow link, SYSVOL/DFSR replication lag | `gpresult /r /scope:computer`; `gpresult /h <path>.html`; `dcdiag /test:sysvolcheck` |
| Entra ID sign-in / CA failure | Overlapping Conditional Access policies, token lifetime/CAE, risk policy, stale MFA/device compliance, clock skew | Entra *Sign-in logs* → **Conditional Access** & **Failure reason** tabs; *What If* tool |
| Service crash / hang | App crash, .NET exception, memory/handle leak, AV/EDR hook, disk full, pending reboot/patch | `Get-WinEvent -FilterHashtable @{LogName='Application','System';Level=1,2;StartTime=(Get-Date).AddHours(-2)}` |

---

## 2. Linux

| Common Symptom | Candidate Causes to Keep Open | Fast Read-Only Check |
| :--- | :--- | :--- |
| Process killed unexpectedly | OOM killer (host or cgroup), watchdog, SIGTERM from systemd/orchestrator, segfault | `dmesg -T \| grep -iE 'oom\|killed\|segfault'`; `journalctl -u <unit> --since "2 hours ago"` |
| `Too many open files` / hangs | FD leak (`CLOSE_WAIT`, unclosed files), low `ulimit -n`, systemd `LimitNOFILE` | `ss -s`; `ss -tan state close-wait,time-wait \| wc -l`; `ls /proc/<PID>/fd \| wc -l`; `cat /proc/<PID>/limits` |
| High load, low CPU | Uninterruptible I/O wait (`D` state), disk/NFS latency, swap thrash, lock contention | `vmstat 1 5`; `iostat -xz 1 3`; `ps -eo pid,stat,wchan:20,comm \| awk '$2 ~ /D/'` |
| Permission denied despite `rwx` | SELinux/AppArmor denial, immutable flag (`chattr +i`), root_squash on NFS, mount `noexec`/`ro` | `ausearch -m avc -ts recent`; `getenforce`; `aa-status`; `mount \| column -t`; `lsattr <file>` |
| Sudden failure after config/patch | Unit override drift, kernel/lib upgrade mismatch, full `/var` or `/tmp` or exhausted inodes | `df -h; df -i`; `systemctl cat <unit>`; `rpm -qa --last \| head` or `grep 'Commandline:' /var/log/apt/history.log` |

---

## 3. Networking & Firewalls

| Common Symptom | Candidate Causes to Keep Open | Fast Read-Only Check |
| :--- | :--- | :--- |
| Intermittent packet loss | CRC/duplex/cable error, microburst queue drops, routing loop/ECMP asymmetry, policing/rate limit | `mtr -rwzc 50 <dest>`; interface error/drop counters (`show int` / `ip -s link`) |
| Small packets work, large fail / TLS hangs | Path MTU blackhole, missing MSS clamping, VPN/VXLAN/GRE overhead, ICMP fragmentation-needed blocked | `ping -M do -s 1472 <dest>` (Linux) / `ping -f -l 1472 <dest>` (Win); compare `1350` vs `1472` |
| Sporadic outbound timeouts | SNAT/NAT pool exhaustion, firewall session table full, asymmetric routing (missing state) | Firewall session/NAT pool stats; check `TIME_WAIT`/dropped-SYN counters |
| `502` / reset mid-stream | Proxy/LB idle timeout < backend keep-alive, upstream crash/reset, health-check flap | `curl -svo /dev/null -w "dns:%{time_namelookup} tcp:%{time_connect} tls:%{time_appconnect} ttfb:%{time_starttransfer} code:%{http_code}\n" <url>` |
| DNS / TLS mismatch | Split-horizon DNS, stale TTL/cache, expired/incomplete cert chain, wrong SNI | `dig +trace <host>`; `dig @<server> <host>`; `openssl s_client -connect <host>:443 -servername <host> </dev/null` |

---

## 4. VMware / Storage / Hardware

| Common Symptom | Candidate Causes to Keep Open | Fast Read-Only Check |
| :--- | :--- | :--- |
| VM "stun" / sudden freezes | Snapshot consolidation/delete, storage latency (`DAVG/cmd`), CPU ready (`%RDY`), ballooning/swap | `esxtop` (`v` CPU `%RDY`, `d` disk `DAVG/KAVG/GAVG`, `m` memory); vCenter Events/Tasks |
| Storage latency spike | Saturated LUN/array queue depth, noisy neighbor, degraded RAID/rebuild, MPIO path failure, MTU mismatch on iSCSI/NFS | `esxcli storage core path list`; check array port/latency graphs; verify `vmkping -d -s 8972 <target>` (MTU 9000) |
| Unexpected host reboot / PSOD | ECC memory errors, firmware/BIOS/NIC driver bug, PSU/thermal fault, storage PDL/APD | iDRAC/iLO/XCC hardware logs (SEL); `/var/log/vmkernel.log`; core dump/PSOD stack |
| Cluster HA failover or isolation | Management network partition, datastore heartbeat loss, admission control, DRS rule conflict | vCenter HA events; `esxcli network ip connection list`; verify mgmt vmk ping across hosts |

---

## 5. Cloud (Azure / AWS / GCP)

| Common Symptom | Candidate Causes to Keep Open | Fast Read-Only Check |
| :--- | :--- | :--- |
| `429` / throttling | API/service quota hit, retry storm, noisy tenant/subscription sharing quota | Inspect `Retry-After` / rate-limit headers; Azure Monitor/Activity Log, AWS CloudWatch/CloudTrail, GCP Cloud Monitoring |
| Outbound connection failures | SNAT port exhaustion (Azure LB/App Service), NAT Gateway cap, missing route/UDR, NSG/SG/NACL deny | Azure *Diagnose and solve problems* → SNAT; AWS VPC Flow Logs + NAT `ErrorPortAllocation`; GCP VPC Flow Logs |
| Private Endpoint / PSC / PrivateLink fails | Private DNS zone missing/unlinked, wrong VNet/VPC resolution (returning public IP), NSG/policy blocking subnet | `Resolve-DnsName` / `dig` from workload subnet (must resolve to private IP); effective routes/NSG check |
| Sudden `403` / AccessDenied | IAM/RBAC drift, SCP/Azure Policy deny, expired secret/managed-identity token, resource-policy mismatch | Azure Activity Log / Policy compliance; AWS CloudTrail `AccessDenied` + IAM Policy Simulator; GCP Policy Troubleshooter |
| Regional degradation | Provider platform incident vs. workload fault | Check Azure Service Health, AWS Health Dashboard, GCP Service Health *before* changing config |

---

## 6. Kubernetes & Containers

| Common Symptom | Candidate Causes to Keep Open | Fast Read-Only Check |
| :--- | :--- | :--- |
| `CrashLoopBackOff` / exit codes | `137` (OOMKilled / SIGKILL), `143` (SIGTERM/probe fail), `1` (app config/env error), `126/127` (entrypoint/perm) | `kubectl describe pod <pod>`; `kubectl logs <pod> --previous` |
| `Pending` / won't schedule | Insufficient CPU/RAM requests, node taints/tolerations, affinity/anti-affinity, unbound PVC, quota | `kubectl describe pod <pod>` (Events section); `kubectl get nodes -o wide`; `kubectl get pvc` |
| `ImagePullBackOff` | Wrong tag, registry auth (`imagePullSecret`), DNS/egress blocked, registry rate limit | `kubectl describe pod <pod>` (Events); check secret existence & node egress to registry |
| In-cluster DNS / service timeout | CoreDNS overloaded/down, NetworkPolicy blocking egress/UDP 53, `ndots:5` amplification, broken Endpoints | `kubectl get endpoints <svc>`; `kubectl get netpol -A`; `kubectl logs -n kube-system -l k8s-app=kube-dns` |
| Node `NotReady` | Kubelet/containerd crash, disk/inode pressure, memory pressure, CNI plugin down, cert expiry | `kubectl describe node <node>` (Conditions); `journalctl -u kubelet -u containerd --since "1 hour ago"` |

---

## 7. Databases (SQL Server / PostgreSQL / MySQL)

| Common Symptom | Candidate Causes to Keep Open | Fast Read-Only Check |
| :--- | :--- | :--- |
| Sudden query slowdown | Parameter sniffing, stale stats/vacuum, missing index, plan regression, blocking/locks | Compare execution plan (before vs. after); SQL Server Query Store / `sp_WhoIsActive`; Postgres `pg_stat_activity` + `EXPLAIN (ANALYZE, BUFFERS)` |
| Connection pool exhaustion | App leak (unclosed connections), long-running tx holding sessions, `max_connections` too low, lock pileup | Active vs. idle-in-transaction counts (`pg_stat_activity`; SQL Server `sys.dm_exec_sessions`; MySQL `SHOW PROCESSLIST`) |
| Deadlocks / blocking chains | Lock ordering mismatch, wide transactions, missing index causing table scan locks, lock escalation | SQL Server Deadlock XML / blocked process report; Postgres `pg_locks` + log_lock_waits; MySQL `SHOW ENGINE INNODB STATUS` |
| Latency spikes on writes | Tempdb/WAL/transaction log disk full or slow, checkpoint storm, sync replication lag, autogrowth pause | Check log disk latency/free space, replica lag, wait stats (`sys.dm_os_wait_stats` / `wait_event`) |
| High CPU on DB | Missing index (scans), implicit conversion, scalar UDFs, runaway retry storm, stats auto-update storm | Top queries by CPU/duration/logical reads before changing indexes or sizing |
