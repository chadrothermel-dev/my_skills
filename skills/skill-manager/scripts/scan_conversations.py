"""Scan local Antigravity conversation transcripts for skill-management signals.

Reads local transcript.jsonl files under the Antigravity brain directory, extracts
user requests, loaded skills, and multi-turn follow-ups, redacts obvious secret
patterns, and prints a compact Markdown or JSON summary for the skill-manager skill.

Usage:
    python scan_conversations.py --days 14
    python scan_conversations.py --since-state
    python scan_conversations.py --all --limit 50 --json
    python scan_conversations.py --mark-scanned
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

DEFAULT_BRAIN = Path.home() / ".gemini" / "antigravity" / "brain"
DEFAULT_STATE = Path.home() / ".gemini" / "config" / "memory" / "skill-manager-state.json"

SECRET_PATTERNS = [
    re.compile(r"\b(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
    re.compile(r"\b(sk-[A-Za-z0-9\-_]{20,}|AIza[0-9A-Za-z\-_]{25,}|AKIA[0-9A-Z]{16})\b"),
    re.compile(r"(?i)(bearer\s+)[A-Za-z0-9\-._~+/]+=*"),
    re.compile(r"(?i)(password|passwd|secret|api[_-]?key|token)\s*[:=]\s*['\"]?[^\s'\"]{6,}['\"]?"),
]

USER_REQ_RE = re.compile(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", re.DOTALL)
SKILL_PATH_RE = re.compile(r'"Path"\s*:\s*"[^"]*skills(?:\\\\|/)([a-z0-9][a-z0-9\-_]*)(?:\\\\|/)SKILL\.md"', re.IGNORECASE)


def redact(text: str) -> str:
    cleaned = text
    for pat in SECRET_PATTERNS:
        cleaned = pat.sub("[REDACTED]", cleaned)
    return cleaned


def clean_request(raw: str, max_chars: int = 280) -> str:
    m = USER_REQ_RE.search(raw)
    text = m.group(1) if m else raw
    text = re.sub(r"\s+", " ", text).strip()
    text = redact(text)
    if len(text) > max_chars:
        text = text[: max_chars - 1].rstrip() + "…"
    return text


def parse_iso(ts: str | None) -> datetime | None:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None


def load_state(state_path: Path) -> dict:
    if state_path.is_file():
        try:
            return json.loads(state_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
    return {}


def save_state(state_path: Path, state: dict) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def scan_transcript(path: Path) -> dict | None:
    conv_id = path.parent.parent.parent.name
    mtime = datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc)
    user_requests: list[str] = []
    skills_loaded: set[str] = set()
    first_ts: datetime | None = None
    last_ts: datetime | None = None

    try:
        with path.open("r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                for skill_name in SKILL_PATH_RE.findall(line):
                    skills_loaded.add(skill_name.lower())
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                ts = parse_iso(rec.get("created_at"))
                if ts:
                    if first_ts is None or ts < first_ts:
                        first_ts = ts
                    if last_ts is None or ts > last_ts:
                        last_ts = ts
                if rec.get("type") == "USER_INPUT" and rec.get("source") == "USER_EXPLICIT":
                    content = rec.get("content", "")
                    if isinstance(content, str) and content.strip():
                        user_requests.append(clean_request(content))
    except OSError:
        return None

    if not user_requests:
        return None

    return {
        "conversation_id": conv_id,
        "updated_utc": (last_ts or mtime).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "turn_count": len(user_requests),
        "skills_loaded": sorted(skills_loaded),
        "first_request": user_requests[0],
        "follow_ups": user_requests[1:6],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan local Antigravity transcripts for skill signals.")
    parser.add_argument("--brain", type=Path, default=DEFAULT_BRAIN, help="Antigravity brain directory")
    parser.add_argument("--state", type=Path, default=DEFAULT_STATE, help="Watermark state JSON path")
    parser.add_argument("--days", type=int, default=14, help="Scan conversations modified in last N days")
    parser.add_argument("--since-state", action="store_true", help="Scan since last_scan_utc in state file")
    parser.add_argument("--all", action="store_true", help="Scan all available transcripts")
    parser.add_argument("--limit", type=int, default=35, help="Maximum conversations to return (newest first)")
    parser.add_argument("--json", action="store_true", help="Output JSON instead of Markdown")
    parser.add_argument("--mark-scanned", action="store_true", help="Update last_scan_utc in state file to now")
    args = parser.parse_args()

    state = load_state(args.state)
    now = datetime.now(timezone.utc)

    if args.mark_scanned:
        state["last_scan_utc"] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
        save_state(args.state, state)
        print(f"Updated watermark: {state['last_scan_utc']} -> {args.state}")
        return 0

    cutoff: datetime | None = None
    if not args.all:
        if args.since_state and state.get("last_scan_utc"):
            cutoff = parse_iso(state["last_scan_utc"])
        if cutoff is None:
            cutoff = now - timedelta(days=args.days)

    if not args.brain.is_dir():
        print(f"ERROR: Brain directory not found: {args.brain}", file=sys.stderr)
        return 1

    transcripts: list[tuple[float, Path]] = []
    for entry in args.brain.iterdir():
        if not entry.is_dir():
            continue
        tfile = entry / ".system_generated" / "logs" / "transcript.jsonl"
        if not tfile.is_file():
            continue
        stat = tfile.stat()
        if stat.st_size == 0:
            continue
        mtime = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc)
        if cutoff and mtime < cutoff:
            continue
        transcripts.append((stat.st_mtime, tfile))

    transcripts.sort(key=lambda item: item[0], reverse=True)

    results: list[dict] = []
    skill_usage: Counter[str] = Counter()
    for _, tfile in transcripts:
        if len(results) >= args.limit:
            break
        parsed = scan_transcript(tfile)
        if parsed:
            results.append(parsed)
            for s in parsed["skills_loaded"]:
                skill_usage[s] += 1

    payload = {
        "scanned_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "cutoff_utc": cutoff.strftime("%Y-%m-%dT%H:%M:%SZ") if cutoff else None,
        "conversation_count": len(results),
        "skill_usage_counts": dict(skill_usage.most_common()),
        "conversations": results,
    }

    if args.json:
        print(json.dumps(payload, indent=2))
        return 0

    print(f"# Conversation Scan ({len(results)} conversations)")
    if cutoff:
        print(f"Window: since `{payload['cutoff_utc']}`")
    else:
        print("Window: all transcripts")
    print()

    if skill_usage:
        print("## Skills Loaded in Window")
        for name, count in skill_usage.most_common():
            print(f"- `{name}`: {count}")
        print()

    print("## Recent Conversations")
    for idx, conv in enumerate(results, 1):
        skills_str = ", ".join(f"`{s}`" for s in conv["skills_loaded"]) or "_none_"
        print(f"{idx}. **{conv['updated_utc']}** (`{conv['conversation_id'][:8]}`, {conv['turn_count']} user turns) — Skills: {skills_str}")
        print(f"   - Request: {conv['first_request']}")
        for fu in conv["follow_ups"]:
            print(f"   - Follow-up: {fu}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
