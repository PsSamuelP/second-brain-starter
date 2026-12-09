#!/usr/bin/env python3
"""Turn a ChatGPT export (conversations.json, or conversations-000.json ...) into
one markdown file per chat plus imports/inventory.md.

Usage: python3 scripts/chatgpt_export_inventory.py imports/conversations.json [more.json ...]
Output: imports/chatgpt/*.md and imports/inventory.md  (imports/ is git-ignored)
Format is based on OpenAI's documented export (conversations as a tree under "mapping").
"""
import json, re, sys
from datetime import datetime, timezone
from pathlib import Path


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", (text or "chat").lower()).strip("-")[:60] or "chat"


def day(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d") if ts else "unknown"


def messages(conv):
    """Walk from the current node back to the root = the visible conversation."""
    mapping, node, chain = conv.get("mapping") or {}, conv.get("current_node"), []
    while node and node in mapping:
        chain.append(mapping[node])
        node = mapping[node].get("parent")
    for n in reversed(chain):
        m = n.get("message") or {}
        role = (m.get("author") or {}).get("role")
        parts = (m.get("content") or {}).get("parts") or []
        text = "\n".join(p for p in parts if isinstance(p, str)).strip()
        if role in ("user", "assistant") and text:
            yield ("Me" if role == "user" else "ChatGPT"), text


def main(paths):
    if not paths:
        sys.exit(__doc__)
    out = Path("imports/chatgpt")
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for path in paths:
        for conv in json.loads(Path(path).read_text(encoding="utf-8")):
            msgs = list(messages(conv))
            if not msgs:
                continue
            title, date = conv.get("title") or "Untitled", day(conv.get("create_time"))
            name = f"{date}-{slug(title)}.md"
            body = "\n\n".join(f"## {who}\n{text}" for who, text in msgs)
            words = len(body.split())
            (out / name).write_text(
                f'---\ntitle: "{title}"\ndate: {date}\nmessages: {len(msgs)}\nwords: {words}\n'
                f"source: ChatGPT export\n---\n\n# {title}\n\n{body}\n",
                encoding="utf-8",
            )
            rows.append((date, title, len(msgs), words, name))
    rows.sort()
    inv = ["# Inventory", "", "Triage: fill **Area** and **Value** (high / medium / low / skip), then show the owner before processing.", "",
           "| Date | Title | Msgs | Words | Area | Value | File |", "|---|---|---|---|---|---|---|"]
    inv += [f"| {d} | {t} | {m} | {w} | | | {f} |" for d, t, m, w, f in rows]
    Path("imports/inventory.md").write_text("\n".join(inv) + "\n", encoding="utf-8")
    print(f"{len(rows)} chats -> {out}; inventory -> imports/inventory.md")


if __name__ == "__main__":
    main(sys.argv[1:])
