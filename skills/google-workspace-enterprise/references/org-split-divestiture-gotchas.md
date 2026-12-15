# Google Workspace Organizational Split & Divestiture Gotchas (Zero-Disruption Playbook)

## Table of Contents
1. [Split Archetypes & Method Selection](#1-split-archetypes--method-selection)
2. [Domain Release, Primary Domain Swap & "Ghost" Reference Traps](#2-domain-release-primary-domain-swap--ghost-reference-traps)
3. [Zero-Bounce Mail Routing & Cutover Architecture](#3-zero-bounce-mail-routing--cutover-architecture)
4. [Identity, Gaia ID (`sub`), SSO, 2SV & Third-Party SaaS Breakage](#4-identity-gaia-id-sub-sso-2sv--third-party-saas-breakage)
5. [Google Drive, Shared Drives, `IMPORTRANGE`, Sites, Apps Script & AppSheet](#5-google-drive-shared-drives-importrange-sites-apps-script--appsheet)
6. [Google Calendar, Meet Links, Resources & Free/Busy Coexistence](#6-google-calendar-meet-links-resources--freebusy-coexistence)
7. [Google Chat & Spaces Limitations](#7-google-chat--spaces-limitations)
8. [Google Vault, Legal Holds & The Archived User Purge Trap](#8-google-vault-legal-holds--the-archived-user-purge-trap)
9. [Google Cloud Platform (GCP), Firebase & External Google Properties](#9-google-cloud-platform-gcp-firebase--external-google-properties)
10. [Google Voice, ChromeOS, Chrome Profiles & Mobile MDM Lockouts](#10-google-voice-chromeos-chrome-profiles--mobile-mdm-lockouts)
11. [Google Groups, Collaborative Inboxes & ACL Dependencies](#11-google-groups-collaborative-inboxes--acl-dependencies)
12. [Master T-60 to T+30 Zero-Disruption Runbook](#12-master-t-60-to-t30-zero-disruption-runbook)

---

## 1. Split Archetypes & Method Selection

Every Google Workspace split falls into one of two architectural archetypes — and **choosing the wrong method creates avoidable disruption**:

| Archetype | Description | Recommended Method |
| :--- | :--- | :--- |
| **A. Clean Secondary Domain Divestiture** | An entire subsidiary already operates on a dedicated secondary domain (`sub.com`) and all users/groups on `sub.com` are leaving together | **Google Workspace Domain Transfer (Divestiture)** via Google Cloud Consulting / Certified Partner — moves users, Drive File IDs, URLs, and Gaia IDs **in-place** if prerequisites are met. Otherwise, **Third-Party Migration** (CloudM, BitTitan, Cloudiway, Movebot). |
| **B. Shared-Domain Carve-Out / Partial Split** | Departing users share the parent domain (`parent.com`) and will rebrand to `newco.com`, OR only a subset of users on a domain are leaving | **Third-Party Tenant-to-Tenant Migration** (CloudM, Cloudiway, BitTitan, Movebot) + coexistence routing. Native Domain Transfer **cannot** split a single domain's users across two tenants. |

### Google Workspace Domain Transfer (Divestiture) — Strict Blockers Checklist
Even when Archetype A applies, native Domain Transfer is **hard-blocked** until every item below is remediated:
- **User scale limits:** Source ≤ 75,000 users; destination ≤ 500,000 users post-transfer **[verify]**.
- **Client-Side Encryption (CSE):** Must be disabled/decrypted before transfer.
- **Google Voice:** Active Voice subscriptions/numbers block primary/placeholder domain swaps and transfers; must be unassigned/canceled/ported per Google divestiture procedures.
- **Android Enterprise / Advanced Mobile Management & Zero-Touch:** Incompatible with direct domain transfer; must downgrade to Basic Mobile Management or remove EMM bindings and clear zero-touch registrations beforehand.
- **Cameyo by Google:** Active subscriptions block primary domain changes; must be dismantled with Google Support first.
- **Excluded Services (Never Transfer Automatically):** **Google Vault** (must export/recreate matters & holds via Vault API at least 1 week prior) and **GCP Organizations/Projects** (must be migrated separately via GCP Resource Manager).

---

## 2. Domain Release, Primary Domain Swap & "Ghost" Reference Traps

In a tenant-to-tenant migration where `divest.com` moves from Tenant A (Source) to Tenant B (Target), **Google enforces a strict global uniqueness lock**: `divest.com` cannot be added or verified in Tenant B until it is **100% deleted from Tenant A**.

### Gotcha 2.1: You Cannot Delete a Primary Domain
If `divest.com` is Tenant A's **Primary Domain**, the Delete button does not exist.
- **Fix:** Add and verify a temporary placeholder domain (e.g., `parent-hold.com`), swap `parent-hold.com` to **Primary Domain** (which demotes `divest.com` to Secondary), then rename/migrate all references off `divest.com` before deleting it.
- **Check:** Primary domain swap can be blocked by certain reseller billing states, Google Voice, or Cameyo — test/verify eligibility **at least 30 days before cutover**.

### Gotcha 2.2: "Ghost" References That Silently Block Domain Deletion
Google will refuse to delete `divest.com` from Tenant A if **even one hidden object** still references `@divest.com`. The Admin Console UI does **not** list all blockers clearly. Every single one of these blocks deletion:
1. **Active, suspended, AND archived (AU) users** with `@divest.com` as primary email.
2. **User email aliases** (`user@parent.com` having an alias `user@divest.com`) — *the #1 cause of cutover-night panic!*
3. **Google Groups** with `@divest.com` as primary address **OR group alias**.
4. **Calendar Resources** (conference rooms, equipment) created under `divest.com`.
5. **Google Sites** with custom URL mappings pointing to `*.divest.com`.
6. **Gmail Routing / Content Compliance / Default Routing / Address Maps** referencing `divest.com`.
7. **Domain Aliases** attached to `divest.com` (must remove the domain alias first).
8. **Cloud Identity-only users / GCP service accounts / consumer conflict accounts** still bound to the domain.
9. **ChromeOS / mobile device records** or active **Marketplace / Workspace add-on** bindings.

- **Fix:** Run the complete **GAM7 Ghost-Reference Sweep** (see [references/gam7-operations-cookbook.md](gam7-operations-cookbook.md)) at **T-14 days**, **T-3 days**, and **T-1 hour** before domain deletion. Rename every departing user in Tenant A to a shadow domain (`user@hold.parent.com`) and purge all `@divest.com` aliases before clicking Delete.

### Gotcha 2.3: Domain Deletion Propagation Delay
After deleting `divest.com` from Tenant A, Google's global domain registry can take anywhere from **5 minutes to 24 hours** (occasionally up to 48h in edge cases) to release the lock so Tenant B can claim and verify it.
- **Mitigation:** Perform domain release during a weekend maintenance window AND use an **MX queuing gateway / smart host** (Section 3) so **zero emails bounce** even if Google takes 6 hours to release the domain.

---

## 3. Zero-Bounce Mail Routing & Cutover Architecture

### Gotcha 3.1: The Inter-Tenant Bounce Window (`550 5.1.1`)
During the gap between deleting `divest.com` from Tenant A and finishing domain addition + user renaming on Tenant B, any external mail hitting Google's MX servers for `@divest.com` **hard-bounces immediately** (`550 5.1.1 User unknown`) because neither tenant recognizes the domain.

### How to Achieve Zero Bounces (Two Proven Patterns)

#### Pattern A: Intermediate Mail Gateway / MX Queuing (Gold Standard — Zero Bounces)
1. **T-72 hours:** Lower DNS TTL on `divest.com` MX, TXT (SPF/DKIM/DMARC), and CNAME records to **300 seconds (5 minutes)**.
2. **Pre-cutover:** Route `divest.com` MX through a cloud email gateway that supports **spooling / deferred queuing** (e.g., Proofpoint, Mimecast, Cloudflare Email Routing/Worker, Barracuda, or a temporary Postfix/SendGrid/Azure/GCP SMTP relay configured to return `451 4.3.0 Temporary deferral` or hold in queue).
3. **Cutover Hour:**
   - Enable **spooling/hold queue** on the gateway (mail queues safely in memory/disk — **zero `550` hard bounces**).
   - Sweep ghost references & delete `divest.com` from Tenant A.
   - Add & verify `divest.com` on Tenant B; flip users from `user@temp.target.com` to `user@divest.com`.
   - Generate and publish **2048-bit DKIM** on Tenant B (use a **new DKIM selector**, e.g., `google2026._domainkey.divest.com`, so it does not collide with Tenant A's `google._domainkey.divest.com`!).
   - Release the gateway queue pointing to Tenant B's Google MX records, then swing MX back directly to Google (if not keeping the gateway).

#### Pattern B: Shadow-Domain Coexistence + Split Delivery (For Phased / Shared-Domain Splits)
1. **Pre-cutover:** Provision departing users on Tenant B under a shadow domain (`user@newco-mig.com`) and configure **Inbound Routing / Split Delivery** on Tenant A:
   - Mail to departing users still on Tenant A's primary domain (`user@parent.com`) is forwarded via **Recipient Address Map** or **Gmail Routing Rule** to `user@newco-mig.com` (or `user@newco.com`).
   - Add Tenant B's sending IPs/includes to SPF (`include:_spf.google.com` already covers Google, but DKIM alignment requires Tenant B to sign with the sending domain's DKIM key!).
2. **Prevent Mail Loops:** Never configure bidirectional forwarding without scoping by **OU/Group** or **unrecognized recipients only**; otherwise `parent.com` ↔ `newco.com` loops until `Hop count exceeded`.
3. **Outbound "Send Mail As" Gotcha:** Users sending from `user@newco.com` as `user@parent.com` during coexistence will **fail DMARC alignment** unless `parent.com` DKIM signs the message or an outbound relay handles signing.

### Gotcha 3.2: Google Groups Post-Transfer External Bounce
Right after moving users/domains, Google Groups on Tenant B that have **"Who can post = Organization only"** may temporarily bounce messages from newly renamed users until group directory caches converge (typically 15–60 minutes). Temporarily verify group posting permissions and monitor Mail Log Search during cutover.

---

## 4. Identity, Gaia ID (`sub`), SSO, 2SV & Third-Party SaaS Breakage

### Gotcha 4.1: "Sign in with Google" Breaks Because Gaia ID (`sub`) Changes
- **The Trap:** Every Google account has an immutable internal numeric ID (**Gaia ID**), exposed as the OIDC **`sub`** claim. In a tenant-to-tenant migration, recreating `jane@divest.com` in Tenant B generates a **brand-new Gaia ID**.
- **The Impact:** Any third-party SaaS app (Slack, Atlassian/Jira, GitHub, Figma, Notion, Zoom, Linear, AWS SSO, Datadog, custom internal apps) that keys user accounts on Google's OIDC `sub` claim will either **throw a login error**, **create a duplicate empty account**, or **lock the user out** — even though their email address is identical!
- **The Fix:**
  1. At **T-30 days**, run a **GAM7 OAuth Token Audit** (`gam all users print tokens`) to discover **every single app** users log into with "Sign in with Google."
  2. Classify critical SaaS apps:
     - **Apps supporting SAML/OIDC via corporate IdP (Okta/Entra ID):** Migrate them off "Sign in with Google" to your corporate IdP *before* the split.
     - **Apps keyed on Google `sub`:** Contact vendor support ahead of time for `sub` re-mapping, OR instruct users to set a **local fallback password** before cutover so they can unlink old Google SSO and relink after cutover.
  3. Note: **Native Google Domain Transfer** preserves Gaia IDs — this is one of its biggest advantages over copy-based migrations.

### Gotcha 4.2: Third-Party IdP (Okta / Entra ID) Federation During Split
- **One Domain, Two Tenants:** If using Okta or Entra ID, remember you cannot verify the same custom domain in two Microsoft Entra ID tenants simultaneously either; coordinate Workspace SSO Profiles with your IdP split plan.
- **Use Modern SSO Profiles:** Assign departing users to a dedicated **SSO Profile** (by OU or Access Group) rather than touching the org-wide setting, so retained users are never disrupted.
- **SCIM / GCDS Collision:** Pause **GCDS** or **IdP SCIM provisioning** for the departing OU *before* renaming/moving users, or the sync engine will immediately **re-create or suspend** accounts mid-cutover!

### Gotcha 4.3: 2-Step Verification (2SV) & Passkeys Do NOT Migrate
- Users' enrolled **Google Authenticator codes, Passkeys, FIDO2 security keys, and backup codes** do NOT transfer in a tenant-to-tenant copy migration.
- **Fix:** Place migrating users in a temporary `/Cutover-Onboarding` OU on Tenant B with a **7-day 2SV enrollment grace period** (keep `/Admins-Privileged` at 0-day enforcement), send step-by-step Day-1 enrollment instructions, and tighten enforcement on T+7.

### Gotcha 4.4: Unmanaged / Consumer Account Conflicts
If `divest.com` is deleted from Tenant A and a user tries to sign into a Google service before Tenant B claims the domain, or if legacy consumer accounts existed with `@divest.com`, you will hit **conflicting accounts**. Run the **Transfer Tool for Unmanaged Users** (`Users > Transfer tool for unmanaged users`) immediately after verifying `divest.com` on Tenant B.

---

## 5. Google Drive, Shared Drives, `IMPORTRANGE`, Sites, Apps Script & AppSheet

| Asset / Feature | What Breaks in a Tenant-to-Tenant Copy | Remediation / Mitigation |
| :--- | :--- | :--- |
| **Drive File IDs & URLs** | Every copied file gets a **new File ID**. Bookmarks, Slack/Jira/Notion links, and internal doc links point to the old tenant (and die when Tenant A revokes access). | Use **Domain Transfer** if preserving File IDs is mandatory. Otherwise, communicate URL changes early, keep Tenant A read-only for 30 days, and use migration tools that rewrite internal Drive hyperlinks where supported. |
| **Google Sheets `IMPORTRANGE`** | Hardcoded Spreadsheet IDs/URLs return `#REF!`, and cross-tenant sheet authorization must be re-clicked manually. | Inventory critical financial/ops Sheets pre-split; prepare a post-cutover formula-update checklist (Apps Script can scan & batch-replace old Sheet IDs using the migration tool's old-ID → new-ID mapping CSV!). |
| **External & Cross-Tenant Sharing** | Files previously shared "Internal to ParentCo" instantly become **external** once users move to Tenant B. If Tenant A or B blocks external sharing, users lose access on Day 1. | Temporarily add Tenant A ↔ Tenant B to each other's **Allowlisted Domains** for Drive sharing during the TSA (Transition Services Agreement) window; audit and sever at TSA close. |
| **Orphaned / Departing-Owner Files** | Files owned by a departing user that belong to ParentCo disappear from ParentCo when that user is deleted (and vice versa). | **Before migration:** Move all shared departmental files into **Shared Drives**, and transfer My Drive ownership of retained corporate files to a retained manager/service account. |
| **Shared Drives Limits & Rate Limits** | Google Drive API enforces **750 GB/day per user** upload limit and **400,000 items max per Shared Drive** **[verify]**. | Use migration tools with **multiple service-account/user impersonation threads** (CloudM/Cloudiway/Movebot); audit Shared Drives approaching 300k+ items and split them beforehand. |
| **Revision History & Native Fidelity** | Converting Docs/Sheets/Slides to Office format and back destroys comments, suggestions, and revision history. | Ensure your migration tool uses native Drive API copy/export fidelity settings and explicitly document whether comment/version history is preserved. |
| **Google Sites (New Sites)** | Cannot be transferred cross-tenant via Drive API ownership change; custom domain mappings break. | Share each Site with a Tenant B admin/editor → **Make a copy** in Tenant B → republish → update custom URL mapping after domain cutover. |
| **Google Apps Script** | Standalone scripts do not auto-migrate; time-driven triggers **never migrate**; bound scripts linked to Tenant A GCP projects lose OAuth consent and properties. | Inventory scripts via Drive API (`mimeType='application/vnd.google-apps.script'`); export via `clasp` or copy manually; re-bind GCP project numbers and recreate triggers in Tenant B. |
| **Google Forms** | Form responder URLs change; linked destination Sheets break. | Re-link destination Sheets in Tenant B and distribute new Form URLs (or set a redirect/notice on the old Form during TSA). |
| **AppSheet** | Apps are bound to the owner's account and old Sheet IDs. | Transfer AppSheet app definition to Tenant B owner and repoint every data table to the migrated Sheet IDs. |

---

## 6. Google Calendar, Meet Links, Resources & Free/Busy Coexistence

### Gotcha 6.1: "Zombie Meetings" & Broken Recurring Series
When an organizer migrates from Tenant A to Tenant B, the migrated calendar event in Tenant B is a **new event object**. Attendees remaining in Tenant A still hold the old event linked to the old organizer. If the organizer edits or cancels the series in Tenant B, Tenant A attendees **never receive the update** (creating phantom/duplicate meetings).
- **Fix:** Use a migration tool with **Calendar Rewrite / Organizer Re-mapping** (CloudM, Cloudiway), OR instruct organizers to **cancel and recreate** high-visibility recurring meetings that span beyond cutover day.

### Gotcha 6.2: Embedded Google Meet Links Break
Meet URLs embedded in migrated calendar events remain bound to **Tenant A's Meet host controls and organization policy**. Once Tenant A suspends the organizer or restricts external joins, attendees hit the **"Ask to join" lobby with no host able to admit them**, and recording/transcription breaks.
- **Fix:** Regenerate Meet links on future recurring events post-migration (some migration tools like CloudM offer automated Meet link regeneration — confirm this feature before purchase).

### Gotcha 6.3: Calendar Resources (Conference Rooms)
Room resource email addresses (`c_188...@resource.calendar.google.com`) are tenant-specific and **do not transfer**. Migrated events referencing Tenant A's room IDs will show booked on users' calendars while the room in Tenant B appears empty (causing double-bookings!).
- **Fix:** Pre-create all conference rooms in Tenant B, build an **Old-Resource-Email → New-Resource-Email mapping table** in your migration tool, and verify room bookings post-cutover.

### Gotcha 6.4: Free/Busy Coexistence During Phased Splits
Two separate Google Workspace tenants **cannot natively see each other's Free/Busy availability** unless you either:
- Configure **external calendar sharing** (`Share only free/busy information` with the partner domain allowlisted) — works for users who manually look up the other domain's email, OR
- Deploy a **coexistence tool** (e.g., Cloudiway Coexistence / Quest) if seamless GAL + Free/Busy lookup across both tenants is required during a multi-month TSA.

---

## 7. Google Chat & Spaces Limitations

- **No Native Cross-Tenant Split:** Google Workspace does not provide a native one-click split for Chat DMs or Spaces across tenants.
- **Google Chat API Import Mode (90-Day Limit):** Migration tools (CloudM, Cloudiway, BitTitan, or custom Chat API scripts) recreate Spaces in **Import Mode** to preserve historical timestamps and message senders. **Hard constraint:** A Space in Import Mode **must be finalized within 90 days** or Google automatically deletes the space and all imported messages **[verify]**.
- **What Does NOT Migrate Cleanly:**
  - Active **external/cross-org Spaces** cannot simply be re-homed.
  - **1:1 Direct Messages (DMs)** have limited fidelity across tools (often migrated as historical archives or read-only Spaces rather than live DM threads).
  - **Webhooks, Chat Bots, Apps, and Pinned/Task items** inside Spaces must be manually re-added in Tenant B.
- **Zero-Disruption Mitigation:** Communicate clearly 14 days in advance that live Chat Spaces will freeze at cutover; pre-create critical team Spaces in Tenant B so users have Day-1 channels ready.

---

## 8. Google Vault, Legal Holds & The Archived User Purge Trap

> [!CAUTION]
> **#1 Compliance Disaster in Workspace Splits:** Deleting a user account OR removing their Workspace license in Tenant A **permanently and irreversibly purges their Google Vault data** (even if they were under an active Legal Hold or Retention Rule!).

### Mandatory Vault Rules During Any Split
1. **Vault Never Migrates Automatically:** Neither third-party tools nor Google's native Domain Transfer move Vault retention rules, matters, legal holds, or deleted-item archives automatically.
2. **Preserve Source Tenant Vault Data:**
   - Assign **Archived User (AU)** licenses to every departing user in Tenant A who is subject to statutory retention or active Legal Holds.
   - Move those accounts to `/Offboarding-Archived` and keep them archived in Tenant A for the duration of the retention period (or until Legal signs off on an exported PST/MBOX/Drive archive).
   - **Critical Domain Release Interaction:** If `divest.com` is leaving Tenant A, you **MUST rename** those Archived Users to `user@hold.parent.com` (and remove `@divest.com` aliases) so they do **not** block deletion of `divest.com`, while still preserving their underlying Vault data!
3. **Export & Recreate Matters/Holds:**
   - For **Domain Transfer**, export all open Vault matters and holds via the **Vault API** (or GAM7) at least **7 days prior**, strip non-transferring custodians, and recreate them in Tenant B immediately post-transfer.
   - Configure Tenant B's **Default Retention Rules** *before* Day-1 user login so Day-1 mail/Drive/Chat is protected immediately.

---

## 9. Google Cloud Platform (GCP), Firebase & External Google Properties

**A Google Workspace tenant is also an identity plane for Google's entire cloud and marketing ecosystem.** Failing to decouple these before closing Tenant A accounts can permanently orphan production cloud infrastructure or revenue-generating marketing accounts.

### Gotcha 9.1: GCP Organization & Projects Do NOT Move With Workspace
- A **GCP Organization** is bound 1:1 to a Workspace / Cloud Identity customer ID.
- Moving `divest.com` to Tenant B **does not move GCP projects, VPCs, Cloud Billing accounts, or IAM policies**.
- **Fix:**
  1. Inventory all GCP projects (`gcloud projects list`), folders, billing accounts, Shared VPCs, and VPC Service Controls under Tenant A's Organization.
  2. Stand up Tenant B's GCP Organization and Billing Account first.
  3. Reconcile **Organization Policies** (constraints on Tenant B must not break incoming workloads), grant temporary cross-org IAM (`roles/resourcemanager.projectMover`), and execute `gcloud beta projects move <PROJECT_ID> --organization=<TARGET_ORG_ID>` (note: Shared VPC host/service projects and VPC-SC perimeters must be detached/adjusted prior to move).
  4. Audit **IAM bindings** referencing `@divest.com` users/groups — if Gaia IDs changed, IAM bindings keyed on email may need re-binding or group recreation in Tenant B.

### Gotcha 9.2: External Google Properties (The "Orphaned Marketing/Dev Account" Trap)
Before suspending or deleting **any** departing user in Tenant A, inventory and transfer ownership/admin roles on:
- **YouTube Channels & Brand Accounts:**
  - Ensure **Brand Accounts** are enabled (`Apps > Additional Google services > Brand Accounts`).
  - Move personal channels to Brand Accounts if needed, invite the Tenant B account as **Owner**, wait Google's **mandatory 7-day security cooling period**, then promote to **Primary Owner** before removing the Tenant A account!
- **Google Analytics (GA4):** Use native **Move Property** (requires Admin on both source and destination accounts); re-verify linked Google Ads and BigQuery exports.
- **Looker Studio:** Share reports & data sources to Tenant B user → **Make a Copy** → reconnect BigQuery/Sheets data sources (cross-org ownership transfer is blocked by default).
- **Google Ads / Merchant Center / Google Business Profile:** Add Tenant B admin user and verify acceptance before removing Tenant A user.
- **Google Play Console / Chrome Web Store Developer Accounts / Firebase:** Add Tenant B owner and verify billing/signing keys before revoking Tenant A access.
- **Google Search Console:** Add Tenant B user as Verified Owner (DNS TXT verification survives domain transfer, but user-level owners must be re-added).

---

## 10. Google Voice, ChromeOS, Chrome Profiles & Mobile MDM Lockouts

### Gotcha 10.1: Google Voice Numbers
- Google Voice numbers **cannot** be simply reassigned across Workspace tenants.
- **Fix:** Plan a formal **carrier port-out / port-in** (or Google Support transfer where eligible) **30–45 days in advance**; unassign/cancel Voice licenses in Tenant A if doing a Domain Transfer. Expect carrier port lead times (typically 5–15 business days) and coordinate port activation with cutover weekend.

### Gotcha 10.2: ChromeOS Devices (Chromebooks / Chromeboxes)
- Enterprise-enrolled ChromeOS devices are cryptographically locked to Tenant A's customer ID (Forced Re-enrollment).
- **Fix:** Deprovision devices in Tenant A (select the appropriate deprovision reason — e.g., *Different model / Retiring / Moving org* — and disable Forced Re-enrollment for the departing OU if supported), **Powerwash (factory reset)** each device, and re-enroll in Tenant B. (For zero-touch devices, coordinate with your reseller to reassign the zero-touch customer ID to Tenant B!)

### Gotcha 10.3: Chrome Browser Profiles (Windows / macOS)
- Users signed into Chrome with their Tenant A profile (managed by CBCM) will encounter profile conflicts or policy errors after cutover.
- **Fix:** Push new **CBCM enrollment tokens** via Intune/Jamf/GPO for Tenant B; guide users to sign into a fresh Chrome profile for Tenant B (bookmarks/passwords sync if allowed, or export bookmarks HTML pre-cutover).

### Gotcha 10.4: Android Enterprise & iOS MDM
- Company-owned Android devices (Fully Managed / Work Profile) and iOS devices managed by Google Endpoint Management are bound to Tenant A.
- **Fix:** Wipe/remove the Work Profile (or unenroll device) cleanly on cutover weekend and re-enroll in Tenant B (or migrate both orgs to a neutral MDM like Intune/Jamf before the split). Communicate that **mobile mail/Calendar/Drive apps will require removing the old account and re-adding the new account** on Day 1.

---

## 11. Google Groups, Collaborative Inboxes & ACL Dependencies

- **Hidden ACL Dependencies:** Google Groups are frequently used to grant **Drive/Shared Drive access**, **GCP IAM roles**, **Calendar permissions**, and **Third-Party SSO app assignments**. Recreating a Group in Tenant B gives it a new internal ID — verify all downstream ACLs.
- **Collaborative Inboxes:** Ticket assignments, tags, and resolution statuses inside Google Groups Collaborative Inboxes **do not migrate** cleanly; export history or transition active queues (e.g., `support@`, `ap@`) to a dedicated ticketing system or plan a clean cutover date.
- **Group Membership & External Posting:** Export all groups, members, roles (`OWNER`/`MANAGER`/`MEMBER`), and settings (`whoCanPostMessage`, `allowExternalMembers`) via GAM7 before cutover so Tenant B recreates exact parity.

---

## 12. Master T-60 to T+30 Zero-Disruption Runbook

### T-60 to T-30 Days: Discovery, Legal & Architecture Lock
- [ ] Decide **Domain Transfer Divestiture** vs. **Third-Party Tenant-to-Tenant Migration**; verify all hard blockers (CSE, Voice, EMM, Cameyo, user counts).
- [ ] Stand up Tenant B with **2 cloud-only break-glass Super Admins**, Enterprise licensing, baseline OUs, security policies, and **Vault Default Retention Rules**.
- [ ] Run full **GAM7 Discovery Audit** on Tenant A (users, aliases, groups, Shared Drives, OAuth tokens, Sites, Apps Scripts, Calendar resources, ChromeOS/mobile devices).
- [ ] Inventory **GCP Projects, GA4, Looker Studio, Google Ads, Play Console, Search Console, YouTube Brand Accounts**, and **Google Voice** numbers.
- [ ] Confirm **Archived User (AU)** license count in Tenant A for Legal Holds / statutory retention; export Vault matters/holds if needed.
- [ ] Provision shadow domain (`temp.target.com`) in Tenant B and configure **SSO Profiles** + **2SV onboarding OU**.
- [ ] Begin **YouTube Brand Account** owner invitations (7-day lock) and **Google Voice** port orders (15–30 day lead time).

### T-30 to T-7 Days: Pre-Stage Data & Pilot Validation
- [ ] Move shared departmental My Drive files into **Shared Drives**; resolve orphaned/cross-org file ownership.
- [ ] Configure Tenant A ↔ Tenant B **Drive Allowlisted Domains** for the TSA coexistence window.
- [ ] Run **Pilot Migration** (5–10 power users across IT, Finance, Execs) — validate Mail, Drive, Shared Drives, Calendar/Meet, `IMPORTRANGE`, SSO, 2SV, and critical OAuth SaaS apps.
- [ ] Start **Pre-Stage Bulk Data Migration** (historical Mail + Drive/Shared Drives) to Tenant B under shadow addresses (respecting 750 GB/day per-user Drive API limits).
- [ ] Notify users of: Day-1 login/2SV enrollment steps, mobile profile re-add, Chat Space freeze, and third-party "Sign in with Google" fallback passwords.
- [ ] **T-72 Hours:** Lower DNS TTL on `divest.com` (MX, SPF, DKIM, DMARC, TXT) to **300 seconds**.
- [ ] Pause **GCDS / SCIM** sync for departing OUs; verify intermediate **MX spooling/queuing gateway** (if moving domain).

### Cutover Weekend (T-0): Zero-Bounce Execution
1. **Freeze & Final Delta:** Freeze Chat/Sites changes; run final incremental Mail/Calendar/Drive delta sync.
2. **Enable MX Spooling (if moving `divest.com`):** Hold inbound mail in gateway queue (zero `550` bounces).
3. **Vault Safety Check:** Confirm all departing users under legal hold/retention in Tenant A have **Archived User (AU)** licenses assigned.
4. **Ghost-Reference Sweep & Rename (Tenant A):** Rename departing users (including AU accounts!) and groups off `@divest.com` to `@hold.parent.com`; purge all `@divest.com` user/group aliases, resources, and routing rules using GAM7.
5. **Domain Handoff:** Delete `divest.com` from Tenant A → add & verify `divest.com` on Tenant B → rename Tenant B users/groups from `@temp.target.com` to `@divest.com`.
6. **Mail Auth & Release:** Publish Tenant B's **2048-bit DKIM** (new selector) + verify SPF/DMARC → release gateway mail queue to Tenant B MX → test inbound/outbound mail and headers (`SPF=pass`, `DKIM=pass`, `DMARC=pass`).
7. **Post-Cutover Delta & Validation:** Run final delta sync for any straggler mail; verify Calendar resources, Meet links, and critical Groups.

### T+1 to T+30 Days: Hypercare & TSA Closeout
- [ ] **T+1–T+3:** Dedicated hypercare desk for 2SV enrollment, Chrome profile switch, mobile re-enrollment, `IMPORTRANGE` re-auth, and OAuth SaaS logins.
- [ ] **T+7:** Move users from `/Cutover-Onboarding` OU to production OUs (enforce strict 2SV/CAA); finalize Chat Import Mode Spaces (well before the 90-day limit).
- [ ] **T+14:** Verify all external properties (GA4, Ads, YouTube, GCP Projects, Voice) are operating cleanly on Tenant B.
- [ ] **T+30 / TSA End:** Remove temporary Tenant A ↔ Tenant B Drive allowlisting and Split/Dual Delivery routing rules; raise DNS TTLs back to 3600s; confirm Tenant A Archived Users remain licensed per Legal's retention schedule.
