# Google Workspace Enterprise Security & Configuration Baseline

## Table of Contents
1. [Identity, Admin Roles & Break-Glass Architecture](#1-identity-admin-roles--break-glass-architecture)
2. [Organizational Units (OUs) & Access Groups Design](#2-organizational-units-ous--access-groups-design)
3. [Authentication, 2SV & SSO Profiles](#3-authentication-2sv--sso-profiles)
4. [Context-Aware Access (CAA)](#4-context-aware-access-caa)
5. [Mail Security & Transport Hardening](#5-mail-security--transport-hardening)
6. [Drive, Shared Drives, DLP & Client-Side Encryption (CSE)](#6-drive-shared-drives-dlp--client-side-encryption-cse)
7. [Third-Party OAuth & Marketplace App Governance](#7-third-party-oauth--marketplace-app-governance)
8. [Google Vault, Data Regions & Compliance](#8-google-vault-data-regions--compliance)
9. [Chrome Enterprise & Endpoint Management](#9-chrome-enterprise--endpoint-management)
10. [Alert Center, Logging & Security Investigation Tool (SIT)](#10-alert-center-logging--security-investigation-tool-sit)

---

## 1. Identity, Admin Roles & Break-Glass Architecture

| Control | Enterprise Standard / Best Practice | Why It Matters |
| :--- | :--- | :--- |
| **Super Admin count** | **2 to 4** dedicated accounts total | Minimizes blast radius; avoids single point of failure |
| **Break-glass accounts** | 2 cloud-only accounts on Cloud Identity Free (no Gmail/Drive license), excluded from 3rd-party SSO, protected by **2 physical FIDO2 keys each** stored in separate secure locations | Guarantees recovery during an Entra ID/Okta outage or ransomware event |
| **Separate admin identities** | Never grant Super Admin to a daily-driver email account; use dedicated `adm-<name>@<domain>` accounts | Prevents phishing/browser compromise from escalating to tenant takeover |
| **Delegated roles** | Use scoped built-in/custom roles (Help Desk, Groups Admin, Vault Admin, User Management Admin scoped to regional OUs) | Enforces least privilege across IT teams |
| **Super Admin recovery** | Disable self-service password recovery for Super Admins; alert immediately on any Super Admin login, role grant, or SSO/routing change | Prevents silent persistence or takeover |

---

## 2. Organizational Units (OUs) & Access Groups Design

- **OUs (Hierarchical, 1 per user):** Keep the tree shallow (2–3 levels max). Recommended top-level OUs:
  - `/Corporate` (sub-OUs by region or subsidiary if legal/data-region boundaries differ)
  - `/Executives-HighRisk` (strictest 2SV/CAA/Drive sharing)
  - `/Contractors-External` (restricted Drive sharing, no external forwarding, tighter session timeouts)
  - `/Service-Accounts` (explicitly governed automation accounts; never mixed with human users)
  - `/Admins-Privileged` (phishing-resistant 2SV mandatory, short session duration, strict CAA)
  - `/Break-Glass` (excluded from 3rd-party SSO and CAA blocks; monitored 24/7)
  - `/Offboarding-Archived` (suspended/archived users holding AU licenses for Vault retention)
- **Access Groups (Flat, many per user):** Use Google Groups for additive exceptions (e.g., `grp-allow-external-drive-sharing`, `grp-allow-youtube-brand-accounts`, `grp-pilot-caa`, `grp-sso-okta-cutover`).
- **Rule of Thumb:** If a setting is a *baseline default* for a population, put it on an OU. If it is an *exception* or *cross-cutting privilege*, assign it via an Access Group.

---

## 3. Authentication, 2SV & SSO Profiles

- **2-Step Verification (2SV):**
  - Enforce 2SV globally with a short new-user enrollment grace period (e.g., 7 days; 0 days for admins).
  - Require **Security Keys / Passkeys (FIDO2)** (`Only security key` or phishing-resistant methods) for `/Admins-Privileged` and `/Executives-HighRisk`.
  - Disable SMS and voice call codes (`Any except verification codes via text, phone call`) to block SIM-swapping.
  - Disable "Allow user to trust device" for privileged OUs; set Google Workspace web session control (e.g., 8–12 hours for admins, 7–14 days for standard users).
- **SSO Profiles (Replaces Legacy Org-Wide SSO):**
  - Configure modern **SSO Profiles** (`Security > Authentication > SSO with third-party IdP`) rather than the deprecated legacy org-wide profile.
  - Supports both **SAML 2.0** and **OIDC** per OU or Group.
  - Always set `/Break-Glass` to `None (Google sign-in)` so Super Admins bypass third-party IdP outages.
  - Note on Super Admin SSO behavior: In modern SSO profiles, verify how Super Admin sign-in redirection is configured for your IdP (by default, Super Admins sign in directly to Google unless explicitly assigned to an SSO profile; test before enforcing).
- **Password Policy (if Google is IdP):** Minimum 12–16 characters, enforce strong password check, disable forced periodic rotation unless mandated by a specific compliance framework (aligns with NIST SP 800-63B).
- **Retired Protocols:** Less Secure Apps (LSAs) and Google Sync (Exchange ActiveSync) were retired **March 14, 2025**. Enforce OAuth 2.0 across all mail/calendar clients.

---

## 4. Context-Aware Access (CAA)

Available in **Enterprise Standard** and **Enterprise Plus**. Evaluates user identity + device posture (Endpoint Verification / Chrome Enterprise / CrowdStrike / BeyondCorp) + IP/geo before granting access to Workspace apps and SAML apps.

### Recommended Baseline Access Levels
1. `AL-CorpManaged-Encrypted`: Device is company-owned (or Endpoint Verified), disk encrypted, screen lock enabled, minimum OS version met.
2. `AL-Trusted-Geo`: Restricts access to approved countries/regions (blocks high-risk geos).
3. `AL-Admin-Strict`: Company-owned + encrypted + minimum OS + corporate/VPN IP range (for Admin Console and GCP).

### Safe Rollout Pattern
1. Deploy **Endpoint Verification** (via Chrome Enterprise policy) to all corporate browsers first and verify device inventory in `Devices > Overview`.
2. Assign CAA policies in **Monitor mode** first; review the CAA log events for 1–2 weeks to catch false positives (mobile apps, travel, VPN split-tunneling).
3. Enforce on a pilot group, then roll out by OU. **Always exclude `/Break-Glass`** from blocking CAA rules.

---

## 5. Mail Security & Transport Hardening

### DNS Authentication Stack (Required for Every Sending Domain)
1. **SPF:** `v=spf1 include:_spf.google.com ~all` (transition to `-all` once all authorized senders—CRM, HRIS, marketing—are verified; stay strictly under the **10 DNS lookup limit**).
2. **DKIM:** Generate **2048-bit** keys in `Apps > Google Workspace > Gmail > Authenticate email`, publish the TXT record, wait for propagation, then click **Start authentication**. Rotate keys annually.
3. **DMARC:** Start with `v=DMARC1; p=none; rua=mailto:dmarc-agg@<domain>; fo=1;` → move to `p=quarantine; pct=25` → `pct=100` → `p=reject`.
4. **MTA-STS & TLS-RPT:** Publish `_mta-sts.<domain>` TXT record, host `https://mta-sts.<domain>/.well-known/mta-sts.txt` (mode `testing` → `enforce`, `mx: *.google.com`, `mx: *.googlemail.com`, `mx: aspmx.l.google.com`), and publish `_smtp._tls.<domain>` for TLS-RPT.
5. **BIMI (Optional):** Requires DMARC `p=quarantine` (100%) or `p=reject`, SVG Tiny PS logo, and VMC/CMC certificate.

### Gmail Admin Console Hardening
- **Safety (`Gmail > Safety`):** Enable all attachment, link, and spoofing/authentication protections (protect against encrypted attachments, anomalous attachment types, scripts, unauthenticated senders, domain spoofing, employee name spoofing, inbound emails spoofing your domain, and groups spoofing).
- **Auto-forwarding:** Disable automatic forwarding to external domains (`Gmail > End User Access > Automatic forwarding`) to prevent silent data exfiltration; allow only via an audited exception group.
- **POP/IMAP:** Disable POP globally; disable IMAP unless required for specific OAuth-capable clients.
- **SMTP Relay:** Restrict to explicit static egress IPs, require TLS, and disable open relay.
- **Comprehensive Mail Storage:** Enable for all domains if using Vault or third-party archiving so sent/received mail via relays and aliases is captured.

---

## 6. Drive, Shared Drives, DLP & Client-Side Encryption (CSE)

### Drive & Shared Drives Governance
- **Default Sharing:** Set `Sharing outside of <Org>` to **Allowlisted domains** or **On with warning** (never "Anyone with the link" as the default link-sharing behavior; set default link access to **Target audience** or **Restricted**).
- **Shared Drives:** Restrict who can create Shared Drives to an IT/business-owner group (or automated provisioning workflow) to prevent sprawl; enforce naming standards and require at least **2 Managers** per Shared Drive to prevent orphaned drives.
- **Offline Access & Desktop Sync:** Allow Drive for Desktop only on corporate-managed devices (enforce via CAA/Device Trust).

### Data Loss Prevention (DLP)
- Configure DLP rules (`Security > Access and data control > Data protection`) for **Gmail**, **Google Drive**, and **Google Chat** (Enterprise Standard & Plus).
- Start rules in **Audit only** mode, tune false positives, then progress to **Warn** and **Block external sharing / Quarantine**.
- **Drive Labels:** Define a 4-tier classification taxonomy (`Public`, `Internal`, `Confidential`, `Restricted`). On **Enterprise Plus**, enable **AI Classification** to auto-label Drive files and bind DLP block rules to `Confidential`/`Restricted` labels.

### Client-Side Encryption (CSE — Enterprise Plus Only)
- Encrypts Gmail, Drive, Calendar, and Meet in the browser using customer-controlled keys (simplified Cloud HSM setup or external KACLS like Thales, Virtru, FlowCrypt, Fortanix).
- **Critical Trade-Offs:** CSE breaks server-side search/indexing for encrypted content, limits certain third-party integrations, and **blocks Google Workspace Domain Transfer** (must be decrypted/disabled before a backend domain transfer). Enable only for OUs/data classes that truly require regulatory sovereignty (ITAR, strict HIPAA, M&A deal rooms).

---

## 7. Third-Party OAuth & Marketplace App Governance

- **API Controls (`Security > Access and data control > API controls`):**
  - Check **Block access to unconfigured third-party apps** (zero-trust default).
  - Restrict internal/unverified apps.
  - Require explicit admin review for apps requesting restricted scopes (Gmail, Drive, Calendar, Admin SDK).
- **Google Workspace Marketplace:** Set to **Allow users to install and run only selected apps from Marketplace** (allowlist model).
- **Periodic Audit:** Run quarterly GAM7 OAuth token audits to revoke stale or shadow-IT grants.

---

## 8. Google Vault, Data Regions & Compliance

- **Default Retention Rules:** Set explicit default retention rules for Gmail, Drive, Groups, Chat, Meet, and Voice aligned with legal/corporate policy (remember: **indefinite retention** increases legal discovery cost; **custom retention** purges data when expired unless covered by a Hold).
- **Custom Retention & Legal Holds:** Holds **always supersede** retention rules and user deletions.
- **The Archived User (AU) Rule:** Never delete a user or strip their Workspace license while they are under a legal hold or retention period — assign an **Archived User (AU)** license first (or keep them in `/Offboarding-Archived` with an AU license).
- **Data Regions:** Configure in `Data > Compliance > Data regions` (single region on Enterprise Standard; per-OU/Group on Enterprise Plus). Note that Data Regions cover primary data at rest for specified core services — verify exact service coverage in Google Workspace Admin Help **[verify]**.

---

## 9. Chrome Enterprise & Endpoint Management

- **Chrome Browser Cloud Management (CBCM):** Enroll all corporate Windows/macOS/Linux Chrome browsers via enrollment token (`Devices > Chrome > Managed browsers`). Enforce:
  - Extension allowlist (block unapproved extensions, especially those requesting `<all_urls>` or clipboard/cookie access).
  - Safe Browsing (Enhanced Protection), automatic updates, and Enterprise Reporting Connector (forward Chrome security events to SIEM/Chronicle/Sentinel/Elastic).
  - Sign-in restriction (`RestrictSigninToPattern`) to block personal Gmail profiles on corporate devices where policy requires.
- **Endpoint Management:**
  - Use **Advanced Mobile Management** for corporate-owned iOS/Android devices (enforces screen lock, encryption, OS minimums, remote wipe, work profile separation).
  - Use **Basic Mobile Management** only for low-risk BYOD where CAA blocks sensitive data.
  - Note: Advanced Mobile Management / Android Enterprise EMM is a **blocker** for Google Workspace Domain Transfer and must be planned ahead of any divestiture.

---

## 10. Alert Center, Logging & Security Investigation Tool (SIT)

- **Alert Center (`Security > Alert center`):** Route critical alerts to your SOC/SIEM (via Alert Center API / Chronicle / Sentinel / Elastic) and a dedicated security distribution list:
  - Super Admin password/2SV/role changes
  - Suspicious login / Gov-backed attack / Leaked password
  - Domain/SSO/Mail routing/DKIM changes
  - Bulk Drive downloads or external sharing spikes
  - Gmail phishing/malware spikes
- **BigQuery Export:** Enable **Google Workspace Audit Log export to BigQuery** (Enterprise Standard & Plus) for long-term retention beyond the 6-month Admin Console log limit [verify] and SIEM ingestion.
- **Security Investigation Tool (SIT):** On Enterprise Plus, pre-build saved queries and **Activity Rules** to auto-revoke suspicious OAuth tokens, quarantine post-delivery phishing across all mailboxes, and strip public sharing from `Restricted` Drive files.
