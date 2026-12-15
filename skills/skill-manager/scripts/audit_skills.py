"""Audit and reconcile the my_skills repository against locally installed skills.

Checks:
  - Drift between repo skills/ and local skills folder (local-only, repo-only, modified)
  - Frontmatter integrity (name matches folder, description present)
  - SKILL.md line counts (>300 lines flagged for references/ split)
  - [verify] tag counts per skill
  - dist/<name>.zip presence and README / .claude-plugin count consistency

Usage:
    python audit_skills.py
    python audit_skills.py --repo c:\\Users\\chadr\\project\\my_skills --local C:\\Users\\chadr\\.gemini\\config\\skills
    python audit_skills.py --json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

DEFAULT_REPO = Path.home() / "project" / "my_skills"
DEFAULT_LOCAL = Path.home() / ".gemini" / "config" / "skills"

IGNORED_DIRS = {"__pycache__", ".git", "__MACOSX"}
IGNORED_FILES = {".DS_Store", "Thumbs.db"}
VERIFY_RE = re.compile(r"(?<!`)\[verify[^\]]*\](?!`)", re.IGNORECASE)
FM_RE = re.compile(r"\A---\s*\r?\n(.*?)\r?\n---", re.DOTALL)


def dir_hash(skill_dir: Path) -> str:
    h = hashlib.sha256()
    files = sorted(
        (p for p in skill_dir.rglob("*") if p.is_file()),
        key=lambda p: p.relative_to(skill_dir).as_posix(),
    )
    for f in files:
        rel = f.relative_to(skill_dir)
        if any(part in IGNORED_DIRS for part in rel.parts[:-1]) or rel.name in IGNORED_FILES:
            continue
        h.update(rel.as_posix().encode("utf-8"))
        h.update(b"\0")
        h.update(f.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


def discover(root: Path) -> dict[str, Path]:
    if not root.is_dir():
        return {}
    return {
        d.name: d
        for d in sorted(root.iterdir(), key=lambda p: p.name)
        if d.is_dir() and (d / "SKILL.md").is_file()
    }


def inspect_skill(name: str, skill_dir: Path) -> dict:
    skill_md = skill_dir / "SKILL.md"
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    fm_match = FM_RE.match(text)
    issues: list[str] = []

    fm_name = None
    has_desc = False
    if not fm_match:
        issues.append("missing YAML frontmatter")
    else:
        fm = fm_match.group(1)
        m_name = re.search(r"^name:\s*(.+)$", fm, re.M)
        if m_name:
            fm_name = m_name.group(1).strip().strip("'\"")
            if fm_name != name:
                issues.append(f"frontmatter name '{fm_name}' != folder '{name}'")
        else:
            issues.append("missing frontmatter 'name'")
        if re.search(r"^description:\s*\S+", fm, re.M):
            has_desc = True
        else:
            issues.append("missing frontmatter 'description'")

    has_refs = (skill_dir / "references").is_dir()
    if len(lines) > 300 and not has_refs:
        issues.append(f"SKILL.md is {len(lines)} lines without references/ split")

    verify_count = len(VERIFY_RE.findall(text))
    for ref_file in (skill_dir / "references").glob("*.md") if has_refs else []:
        verify_count += len(VERIFY_RE.findall(ref_file.read_text(encoding="utf-8", errors="replace")))

    return {
        "name": name,
        "lines": len(lines),
        "has_references": has_refs,
        "has_scripts": (skill_dir / "scripts").is_dir(),
        "verify_tags": verify_count,
        "has_description": has_desc,
        "issues": issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit my_skills repo vs local installed skills.")
    parser.add_argument("--repo", type=Path, default=DEFAULT_REPO, help="Path to my_skills repo")
    parser.add_argument("--local", type=Path, default=DEFAULT_LOCAL, help="Path to local installed skills")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    repo_skills = discover(args.repo / "skills")
    local_skills = discover(args.local)

    repo_only = sorted(set(repo_skills) - set(local_skills))
    local_only = sorted(set(local_skills) - set(repo_skills))
    shared = sorted(set(repo_skills) & set(local_skills))
    modified = [name for name in shared if dir_hash(repo_skills[name]) != dir_hash(local_skills[name])]

    health = [inspect_skill(name, path) for name, path in repo_skills.items()]
    with_issues = [h for h in health if h["issues"]]
    with_verify = sorted((h for h in health if h["verify_tags"] > 0), key=lambda x: -x["verify_tags"])

    dist_dir = args.repo / "dist"
    missing_zips = [name for name in repo_skills if not (dist_dir / f"{name}.zip").is_file()]
    stale_zips = []
    if dist_dir.is_dir():
        stale_zips = sorted(
            p.stem for p in dist_dir.glob("*.zip") if p.stem not in repo_skills
        )

    plugin_count_note = None
    plugin_json = args.repo / ".claude-plugin" / "plugin.json"
    if plugin_json.is_file():
        try:
            pdata = json.loads(plugin_json.read_text(encoding="utf-8"))
            m = re.search(r"(\d+)\s+audited", pdata.get("description", ""))
            if m and int(m.group(1)) != len(repo_skills):
                plugin_count_note = f"plugin.json says {m.group(1)}, repo has {len(repo_skills)}"
        except (OSError, json.JSONDecodeError):
            pass

    report = {
        "repo_path": str(args.repo),
        "local_path": str(args.local),
        "repo_count": len(repo_skills),
        "local_count": len(local_skills),
        "drift": {
            "repo_only": repo_only,
            "local_only": local_only,
            "modified": modified,
        },
        "packaging": {
            "missing_zips": missing_zips,
            "stale_zips": stale_zips,
            "plugin_count_mismatch": plugin_count_note,
        },
        "issues": with_issues,
        "verify_tags": [{"name": h["name"], "count": h["verify_tags"]} for h in with_verify],
    }

    if args.json:
        print(json.dumps(report, indent=2))
        return 0

    print(f"# Skill Library Audit")
    print(f"- Repo (`{args.repo}`): **{len(repo_skills)}** skills")
    print(f"- Local (`{args.local}`): **{len(local_skills)}** skills")
    print()

    print("## Sync Drift")
    print(f"- **Repo only ({len(repo_only)}):** {', '.join(repo_only) or 'none'}")
    print(f"- **Local only ({len(local_only)}):** {', '.join(local_only) or 'none'}")
    print(f"- **Modified ({len(modified)}):** {', '.join(modified) or 'none'}")
    print()

    print("## Packaging & Metadata")
    print(f"- **Missing zips:** {', '.join(missing_zips) or 'none'}")
    print(f"- **Stale zips:** {', '.join(stale_zips) or 'none'}")
    if plugin_count_note:
        print(f"- **Metadata mismatch:** {plugin_count_note}")
    print()

    if with_issues:
        print(f"## Structural Issues ({len(with_issues)})")
        for h in with_issues:
            print(f"- `{h['name']}`: {'; '.join(h['issues'])}")
        print()

    if with_verify:
        total_v = sum(h["verify_tags"] for h in with_verify)
        print(f"## `[verify]` Tags ({total_v} across {len(with_verify)} skills)")
        for h in with_verify[:15]:
            print(f"- `{h['name']}`: {h['verify_tags']}")
        if len(with_verify) > 15:
            print(f"- ... and {len(with_verify) - 15} more skills")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
