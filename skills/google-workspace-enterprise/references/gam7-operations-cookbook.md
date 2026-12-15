# GAM7 Operations & Pre-Split Audit Cookbook

> **Tooling Standard:** **GAM7** (`gam`) is the unified, current successor to both legacy GAM and `GAMADV-XTD3`. Always run read-only `print` commands first, inspect the CSV output, test mutations on a single pilot user/OU, and retain pre-change CSV exports for rollback.

## Table of Contents
1. [Pre-Split Discovery & Ghost-Reference Sweep](#1-pre-split-discovery--ghost-reference-sweep)
2. [Security, 2SV & OAuth ("Sign in with Google") Audits](#2-security-2sv--oauth-sign-in-with-google-audits)
3. [Domain Release Preparation (Safe Renames & Alias Cleanup)](#3-domain-release-preparation-safe-renames--alias-cleanup)
4. [Drive, Shared Drives & Ownership Transfers](#4-drive-shared-drives--ownership-transfers)
5. [Groups & Calendar Resources Export](#5-groups--calendar-resources-export)
6. [Safe Batch Execution & Rollback Patterns](#6-safe-batch-execution--rollback-patterns)

---

## 1. Pre-Split Discovery & Ghost-Reference Sweep

Run these read-only audits against **Tenant A** at T-14, T-3, and T-1 hour before deleting a departing domain (`<DIVEST_DOMAIN>`):

```bash
# 1. Inventory all domains and domain aliases
gam print domains > domains.csv
gam print domain-aliases > domain_aliases.csv

# 2. Find EVERY user (active, suspended, archived) with primary email on the departing domain
gam print users query "email:*@<DIVEST_DOMAIN>" fields primaryEmail,orgUnitPath,suspended,archived,isAdmin > divest_users.csv

# 3. Find EVERY user alias referencing the departing domain (even on RETAINED users!)
gam print user-aliases domain <DIVEST_DOMAIN> > divest_user_aliases.csv

# 4. Find EVERY group and group alias referencing the departing domain
gam print groups domain <DIVEST_DOMAIN> > divest_groups.csv
gam print group-aliases domain <DIVEST_DOMAIN> > divest_group_aliases.csv

# 5. Combined alias sweep across the entire tenant
gam print all-aliases > all_aliases_backup.csv

# 6. Inventory Calendar resources (rooms/equipment)
gam print resources > calendar_resources.csv

# 7. Inventory ChromeOS and mobile devices in departing OU
gam print cros ou "/<DEPARTING_OU>" fields deviceId,serialNumber,status,orgUnitPath,annotatedUser > divest_cros.csv
gam print mobile query "email:*@<DIVEST_DOMAIN>" > divest_mobile.csv
```

> **Verification Gate:** Before clicking **Delete Domain** in Admin Console, `divest_users.csv`, `divest_user_aliases.csv`, `divest_groups.csv`, and `divest_group_aliases.csv` must all return **0 rows** (and verify in Admin Console that no Gmail Routing rules, Address Maps, or Google Sites custom URLs reference `<DIVEST_DOMAIN>`).

---

## 2. Security, 2SV & OAuth ("Sign in with Google") Audits

```bash
# Audit Super Admins and delegated admin roles
gam print admins > admins_audit.csv
gam print adminroles > admin_roles.csv

# Audit 2-Step Verification enrollment and enforcement across all users
gam print users fields primaryEmail,orgUnitPath,isEnrolledIn2Sv,isEnforcedIn2Sv,lastLoginTime > 2sv_audit.csv

# Quick list of users with 2SV disabled (pushes straight to Google Sheet)
gam print users todrive 2sv off

# CRITICAL FOR SPLITS: Discover every third-party SaaS app using "Sign in with Google" (OAuth tokens)
# Identifies apps that will break when Gaia ID (sub) changes in Tenant B
gam ou_and_children "/<DEPARTING_OU>" print tokens > divest_oauth_tokens.csv

# Audit App-Specific Passwords (ASPs) still in use
gam ou_and_children "/<DEPARTING_OU>" print asps > divest_asps.csv

# Audit external auto-forwarding rules in Gmail (security & split continuity)
gam ou_and_children "/<DEPARTING_OU>" print forwardingaddresses > divest_forwarding.csv
gam ou_and_children "/<DEPARTING_OU>" print autoforward > divest_autoforward.csv
```

---

## 3. Domain Release Preparation (Safe Renames & Alias Cleanup)

> [!WARNING]
> **Vault Safety Gate:** Before running any user rename or license change, confirm that departing users under legal hold/retention have **Archived User (AU)** licenses assigned. Renaming an Archived User off `@<DIVEST_DOMAIN>` to `@<HOLD_DOMAIN>` preserves their Vault data while unblocking domain deletion.

```bash
# Rename users from @<DIVEST_DOMAIN> to @<HOLD_DOMAIN> using a prepared CSV (columns: oldEmail,newEmail)
# NOTE: Renaming a user in Workspace automatically adds the old email as an alias — you MUST delete that alias next!
gam csv rename_users.csv gam update user "~oldEmail" primaryemail "~newEmail"

# Immediately purge the auto-created @<DIVEST_DOMAIN> aliases from renamed users AND retained users
# CSV columns: userEmail,aliasEmail (generated from divest_user_aliases.csv)
gam csv remove_user_aliases.csv gam delete alias "~aliasEmail"

# Rename groups off @<DIVEST_DOMAIN> to @<HOLD_DOMAIN> (CSV columns: oldGroup,newGroup)
gam csv rename_groups.csv gam update group "~oldGroup" email "~newGroup"

# Purge @<DIVEST_DOMAIN> group aliases
gam csv remove_group_aliases.csv gam delete alias "~aliasEmail"
```

---

## 4. Drive, Shared Drives & Ownership Transfers

```bash
# Inventory all Shared Drives and their organizers/managers
gam print teamdrives > shared_drives.csv
gam print teamdriveacls > shared_drive_acls.csv

# Find Google Sites and Apps Script files owned by departing users (require manual/special migration)
gam ou_and_children "/<DEPARTING_OU>" print filelist query "mimeType='application/vnd.google-apps.site'" fields id,name,owners,webViewLink > divest_sites.csv
gam ou_and_children "/<DEPARTING_OU>" print filelist query "mimeType='application/vnd.google-apps.script'" fields id,name,owners > divest_apps_scripts.csv

# Find files shared externally or owned by departing users inside retained folders
gam user <DEPARTING_USER@DOMAIN> print filelist fields id,name,mimeType,owners,permissions > user_drive_audit.csv

# Transfer My Drive ownership of a departing user's corporate files to a retained manager (same tenant)
gam create datatransfer <DEPARTING_USER@DOMAIN> gdrive <RETAINED_MANAGER@DOMAIN> privacy_level shared,private

# Check data transfer job status
gam print datatransfers
```

---

## 5. Groups & Calendar Resources Export

```bash
# Export full group settings (including Collaborative Inbox & external posting settings) for Tenant B parity
gam print groups settings > groups_full_settings.csv

# Export all group memberships (direct members and roles)
gam print group-members > group_memberships.csv

# Find groups containing external members
gam print group-members external > external_group_members.csv

# Export user's group memberships (reverse lookup for a single user)
gam print user-groups <USER@DOMAIN>
```

---

## 6. Safe Batch Execution & Rollback Patterns

1. **Test on 1 Pilot Row First:** Slice the first row of any CSV (`head -n 2 file.csv > pilot.csv` or PowerShell `Get-Content file.csv -TotalCount 2 | Set-Content pilot.csv`) and execute GAM7 against `pilot.csv` before running the full batch.
2. **Capture Logs:** Redirect both stdout and stderr to a timestamped log file (`gam csv batch.csv ... > batch_2026-12-15.log 2>&1`) so any failed rows can be retried cleanly.
3. **Keep Rollback CSVs:** For every rename CSV (`oldEmail,newEmail`), reversing the columns gives you an immediate rollback command if cutover aborts before domain deletion.
4. **Throttle Awareness:** For tenants with >5,000 users, use GAM7's built-in multiprocessing carefully (`num_threads` in `gam.cfg`) to avoid hitting Google Admin SDK API per-minute quota limits **[verify current Admin SDK quotas in GCP Console]**.
