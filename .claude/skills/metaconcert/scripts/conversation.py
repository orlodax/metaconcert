#!/usr/bin/env python3
"""Write a Claude Code conversation to a file, verbatim, as numbered turns.

U<n> is the human, A<n> the agent. Tool calls, tool results, harness messages
and earlier Metaconcert reports are left out. Prints the path and the turn
count, never the text: the session that runs this must not retype it.
"""
import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path

# A report starts with this line and is always the last thing in its message.
REPORT_MARKER = "## Metaconcert ·"

HARNESS_BLOCK = re.compile(
    r"<(system-reminder|command-name|command-message|local-command-[a-z]+|ide_[a-z_]+)\b[^>]*>.*?</\1>",
    re.S,
)
NOT_SPEECH = ("<task-notification", "<bash-", "<ci-monitor-event", "<side-sessions-event", "<artifact-content-")


def find_transcript(session):
    root = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "projects"
    hits = sorted(root.glob(f"*/{session}.jsonl"), key=lambda p: p.stat().st_mtime)
    if not hits:
        sys.exit(f"no transcript for session {session} under {root}")
    return hits[-1]


def rows(path):
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue  # the last line may still be being written


def text_of(content):
    if isinstance(content, str):
        return content
    if not isinstance(content, list) or any(b.get("type") == "tool_result" for b in content):
        return ""
    return "\n\n".join(b["text"] for b in content if b.get("type") == "text")


def human_text(row):
    if row.get("isMeta") or row.get("isCompactSummary"):
        return ""
    source = row
    if row["type"] == "attachment":
        source = row.get("attachment") or {}
        if source.get("type") != "queued_command" or source.get("commandMode") not in (None, "prompt"):
            return ""
    origin = source.get("origin")
    kind = origin.get("kind") if isinstance(origin, dict) else origin
    if kind not in (None, "human"):
        return ""
    raw = source.get("prompt") if row["type"] == "attachment" else text_of(row["message"].get("content"))
    text = HARNESS_BLOCK.sub("", text_of(raw) if isinstance(raw, list) else raw or "")
    text = re.sub(r"</?command-args>", "", text).strip()
    return "" if text.startswith(NOT_SPEECH) else text


def abandoned(entries):
    """Rows on a branch the human rewound: an older prompt sharing its parent with a newer one."""
    last_for_parent, dropped = {}, set()
    for row in entries:
        if row.get("type") == "user" and row.get("parentUuid") and human_text(row):
            older = last_for_parent.get(row["parentUuid"])
            if older:
                dropped.add(older)
            last_for_parent[row["parentUuid"]] = row["uuid"]
    for row in entries:
        if row.get("parentUuid") in dropped:
            dropped.add(row.get("uuid"))
    return dropped


def turns(entries):
    gone, result = abandoned(entries), []
    for row in entries:
        if row.get("isSidechain") or row.get("uuid") in gone:
            continue
        if row.get("type") in ("user", "attachment"):
            who, text = "U", human_text(row)
        elif row.get("type") == "assistant":
            who, text = "A", text_of(row["message"].get("content")).split(REPORT_MARKER)[0].strip()
        else:
            continue
        if not text:
            continue
        if who == "A" and result and result[-1][0] == "A":
            result[-1][1] += "\n\n" + text
        else:
            result.append([who, text])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session", default=os.environ.get("CLAUDE_CODE_SESSION_ID"), help="default: this one")
    parser.add_argument("--out", type=Path, help="default: a new private temporary folder")
    args = parser.parse_args()
    if not args.session:
        parser.error("no session id: pass --session")

    found = turns(list(rows(find_transcript(args.session))))
    if not found:
        sys.exit("the transcript holds no conversation yet")
    out = args.out or Path(tempfile.mkdtemp(prefix="metaconcert-")) / "conversation.md"
    counts, blocks = {"U": 0, "A": 0}, []
    for who, text in found:
        counts[who] += 1
        blocks.append(f"[[{who}{counts[who]}]]\n{text}\n")
    out.write_text("\n".join(blocks), encoding="utf-8")
    out.chmod(0o600)
    print(f"{out}\nU1-U{counts['U']}, A1-A{counts['A']}")


if __name__ == "__main__":
    main()
