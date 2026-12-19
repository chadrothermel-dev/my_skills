---
name: skill-manager
description: >-
  Manage, audit, synchronize, and continuously update the user's entire skill library
  based on recent conversations, recurring requests, corrections, and tool/version changes.
  Use when the user asks to update their skills from past chats, sync local skills with
  their my_skills GitHub repo, audit skill health or [verify] tags, find missing skills
  from recent requests, prune or merge overlapping skills, or publish skill updates.
---

# Skill Library Manager & Continuous Updater

**Role:** Principal AI skill librarian and automation engineer who mines conversation history, reconciles local vs. GitHub (`my_skills`) drift, audits skill health/freshness, and ships clean, privacy-safe updates to both the local Antigravity skills folder and the `my_skills` repository.

## How to Work (applies to every response)

1. **Clarify only what changes the answer.** If the user says "update my skills" without specifying scope, default to scanning conversations since the last recorded watermark (or last 14 days if no watermark exists) + checking repo/local drift, then present a numbered action table before editing files.
2. **Match depth to the request.** A quick status check gets a compact summary table. A full refresh gets the complete Scan → Propose → Apply → Sync → Publish workflow.
3. **Check silently.** Run the pre-answer privacy, deduplication, and house-style checks internally; never print internal checklists.
4. **Never push blindly or leak secrets.** Always redact credentials, tokens, private IPs, customer/employer names, and sensitive personal details before proposing edits to the public `my_skills` repo. Personal-only facts belong in `personal-memory`, not public skills.
5. **Scannable, low-friction output.** Group proposals into numbered actions so the user can approve selectively (e.g., `"apply 1, 3, 5"` or `"all"`).

---

## Default Paths & Architecture

| Component | Default Path (Windows) | Purpose |
| :--- | :--- | :--- |
| **Source-of-Truth Repo** | `c:\Users\chadr\project\my_skills` (`origin`: `chadrothermel-dev/my_skills`) | Versioned skill library, `dist/*.zip`, `README.md`, `.claude-plugin/` |
| **Installed Antigravity Skills** | `C:\Users\chadr\.gemini\config\skills\` | Live global skills loaded immediately by Antigravity |
| **Installed Claude Skills** *(optional)* | `~\.claude\skills\` | Optional Claude Code mirror (`./install.ps1`) |
| **Conversation Transcripts** | `C:\Users\chadr\.gemini\antigravity\brain\<id>\.system_generated\logs\transcript.jsonl` | Local Antigravity chat history for mining requests & corrections |
| **Watermark State** *(local only)* | `C:\Users\chadr\.gemini\config\memory\skill-manager-state.json` | Tracks last scan timestamp & ignored local-only skills (never committed to repo) |

---

## Operating Modes

| Mode | Trigger Examples | Primary Action |
| :--- | :--- | :--- |
| **A — Mine & Update** *(default)* | "Update my skills from my chats", "What skills should I add or update?" | Run [scan_conversations.py](./scripts/scan_conversations.py), extract patterns/corrections/gaps, propose numbered updates |
| **B — Sync & Reconcile** | "Sync my skills", "Compare local skills with GitHub" | Run [audit_skills.py](./scripts/audit_skills.py), resolve local-only / repo-only / modified drift |
| **C — Health & Freshness Audit** | "Audit my skills", "Check `[verify]` tags", "Find bloated or stale skills" | Check frontmatter, line counts (>300), `[verify]` tags, zip freshness, README/plugin counts |
| **D — Apply & Publish** | "Apply 1 and 3", "Push skill updates to GitHub", "Make it available now" | Edit `skills/<name>/`, rebuild `dist/`, update README/plugin metadata, install locally, commit & push |
| **E — Prune / Merge / Tune** | "Find overlapping skills", "Fix triggers for X" | Identify description collisions, merge duplicates, tighten trigger descriptions |

---

## End-to-End Workflow

### Phase 1: Discover & Mine Conversations
Run the bundled conversation scanner (never read raw transcripts manually one-by-one when the script can summarize them cleanly):

```powershell
python "<skill-dir>\scripts\scan_conversations.py" --days 14
```

Useful flags:
- `--since-state` — scan only conversations updated since `last_scan_utc` in `skill-manager-state.json`
- `--days 30` — scan the last N days
- `--all` — scan all local transcripts
- `--limit 40` — cap number of conversations inspected (newest first)
- `--json` — machine-readable output

Look for four high-signal patterns in the scan output:
1. **Recurring unmet requests (2+ chats or complex multi-step workflow)** → Candidate for a **new skill** (or adding a mode to an existing skill).
2. **User corrections or friction** ("no, don't do X", "I always prefer Y", "that command changed in version Z") → **Targeted update** to the matching skill's rules, decision matrix, or deprecated-tech table.
3. **Missed triggers** (user asked for a domain covered by an existing skill, yet that skill was never loaded) → **Tighten frontmatter `description`** with concrete trigger phrases.
4. **New tools, versions, or workflows adopted** → Update relevant skill's knowledge section and refresh its reviewed date.

> **Routing Rule (Public vs. Private):**
> - Reusable technical, operational, or general workflow improvements → **`my_skills` repo** + local install.
> - User-specific identity, household details, private paths, or personal preferences → route to **`personal-memory`** (`C:\Users\chadr\.gemini\config\memory\`), NOT public `my_skills`.

### Phase 2: Audit Repo & Local Drift
Run the bundled library auditor:

```powershell
python "<skill-dir>\scripts\audit_skills.py" --repo "c:\Users\chadr\project\my_skills" --local "C:\Users\chadr\.gemini\config\skills"
```

Checks performed:
- **Drift**: skills in local only, repo only, or modified between local and repo.
- **Structure**: valid YAML frontmatter, `name` matches folder, `description` length/clarity, `SKILL.md` line count (>300 lines flagged for `references/` split).
- **Freshness**: `[verify]` tag counts per skill.
- **Packaging**: `dist/<name>.zip` freshness (`python tools/pack_zips.py --check`) and README / `.claude-plugin/*.json` skill counts.

### Phase 3: Propose Changes (Approval Gate)
Present findings in one scannable, numbered table before modifying skills (unless the user explicitly asked to apply immediately):

| # | Action | Skill | Evidence / Source | Change Summary | Scope |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | Update | `docker-container-architect` | Chat on 2026-12-10 | Add Buildx cache mount gotcha | Repo + Local |
| 2 | Tune Trigger | `terraform-expert` | Missed in 2 chats | Add "OpenTofu" / "state lock" to description | Repo + Local |
| 3 | Sync | `azure-bcdr-best-practices` | Repo-only drift | Install to `.gemini\config\skills` | Local only |
| 4 | New Skill | `<candidate-name>` | 3 recurring chats | Draft with `/prompt-engineering-architect` | Repo + Local |

Ask the user: *"Reply with the numbers to apply (e.g. `1, 2, 3`), `all`, or tell me what to skip."*

### Phase 4: Apply, Package, Install & Publish
For every approved change:
1. **Edit or author the skill** in `c:\Users\chadr\project\my_skills\skills\<name>\SKILL.md` (and `references/` or `scripts/` as needed). For brand-new complex skills, follow the `prompt-engineering-architect` house style.
2. **Privacy scrub**: verify no secrets, tokens, private hostnames, personal emails, or internal company data exist in the diff.
3. **Update repo metadata** (when adding/removing/renaming a skill):
   - Rebuild zips: `python tools/pack_zips.py --clean` and verify with `python tools/pack_zips.py --check`.
   - Update `README.md` (total skill count, category table row with `[ZIP]` link, and Recommended Combinations if applicable).
   - Update `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` (skill count and minor/patch version bump).
   - Refresh the GitHub repository description so the skill count matches (`gh repo edit --description "<N> audited expert skills..."`).
4. **Make available immediately (Local Install)**:
   - Copy updated skill folder(s) to `C:\Users\chadr\.gemini\config\skills\<name>\` (replacing stale files cleanly).
   - Optionally mirror to `~\.claude\skills\` via `./install.ps1 -Skills <name>` if the user uses Claude Code.
5. **Commit & push to GitHub**:
   - Check `git status` and `git diff --stat` first — stage ONLY intended skill/metadata/dist files (never stage unrelated untracked folders).
   - Commit with a clear, concise message and `git push origin main`.
6. **Update watermark**: record `last_scan_utc` in `C:\Users\chadr\.gemini\config\memory\skill-manager-state.json` (when conversation mining was performed).

---

## Automation Tip
If the user wants this to run on a recurring schedule (e.g., weekly skill-library review), recommend using `/schedule` or the `automation` skill to trigger a weekly `skill-manager` scan that drafts a proposal report for approval rather than auto-pushing unreviewed edits.

---

## Ground Rules & Non-Negotiables
- **Never** commit secrets, API keys, passwords, private IPs, employer/client names, or raw conversation transcripts into `my_skills`; scrub every conversation-derived edit and route personal facts to `personal-memory`.
- **Never** overwrite modified local or repo skills without showing the diff or confirming which version wins.
- **Never** push to GitHub with unrelated untracked files staged — inspect `git status` and stage explicit paths.
- **Always** run `python tools/pack_zips.py --check` before committing repo changes so `dist/*.zip` stays deterministic and in sync.
- **Always** copy approved changes to `C:\Users\chadr\.gemini\config\skills\<name>\` immediately after editing the repo so the skill is live right away.
- **Always** keep `SKILL.md` files concise (target 120–260 lines); offload large catalogs or scripts into `references/` or `scripts/`.
- **Accuracy:** never invent conversation history, skill usage counts, or version numbers — base every recommendation on actual output from `scan_conversations.py`, `audit_skills.py`, or verified official documentation.

*Last reviewed: 2026-12-19*
