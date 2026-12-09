"""Turn a claude.ai data export into markdown files + a triage inventory.

Usage:
    python3 scripts/claude_export_inventory.py imports/raw
    python3 scripts/claude_export_inventory.py imports/raw/conversations/conversations.json
    python3 scripts/claude_export_inventory.py imports/conversations.json     # old layout still works

Input : a conversations.json (or a folder that contains one) from the claude.ai export.
Output: <imports>/inventory.md          summary + triage table
        <imports>/claude/<date>-<slug>.md   one file per conversation

<imports> is the nearest parent folder named "imports" (git-ignored). Pass --out to
choose another place. The script refuses to guess a different location, so raw
conversation text can never land in a tracked folder by accident.

Export format handled (2026 format):
  * every message has `content` blocks (text, thinking, tool_use, tool_result,
    document, image, ...). The top-level `text` of an assistant message also contains
    the hidden "thinking", so the visible answer is built from the `text` blocks only.
    Old exports with no blocks fall back to `text`.
  * messages form a tree (`parent_message_uuid`; retries/edits create branches). Only the
    branch that ends in the most recent message is exported; the number of discarded
    alternative branches is recorded.
  * thinking / tool calls / tool results are left out of the markdown (they are bulky and
    still available in the raw export). Tool names are summarised per message.
  * attachments and files are listed by name only; their content stays in the raw export.
"""
import argparse
import collections
import json
import pathlib
import re
import sys
import unicodedata
from datetime import datetime, timedelta, timezone

JAKARTA = timezone(timedelta(hours=7))  # Asia/Jakarta has no DST
NIL_PARENT = "00000000-0000-4000-8000-000000000000"

STOPWORDS = set("""
a about after all also an and any are as at be been but by can could did do does for from get got had has have how i
if in into is it its just like make me my new not of on one or our out over please so some than that the their them
then there these they this to up use used using want was we what when where which who why will with would you your
ada adalah agar akan anda apa atau bagaimana bagi bahwa banyak beberapa belum bisa buat buatkan dalam dan dari dengan
di dia ini itu jadi jika juga kami kamu kan karena ke kita lagi lain mau membuat bantu minta mohon nya oleh pada para
perlu pun saja saya sebagai sebuah secara sedang semua serta sudah supaya tapi tentang untuk yang
claude chat conversation untitled
""".split())


def parse_ts(s):
    """ISO timestamp -> aware datetime in Jakarta time, or None."""
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(JAKARTA)
    except (ValueError, AttributeError):
        return None


def day_of(s):
    dt = parse_ts(s)
    return dt.strftime("%Y-%m-%d") if dt else (s or "")[:10] or "unknown"


def find_conversations(arg):
    p = pathlib.Path(arg)
    if p.is_file():
        return p
    hits = sorted(p.rglob("conversations.json"))
    if not hits:
        sys.exit(f"No conversations.json found under {p}")
    return hits[0]


def find_out_root(src, explicit):
    if explicit:
        return pathlib.Path(explicit)
    for parent in [src.resolve()] + list(src.resolve().parents):
        if parent.name == "imports":
            return parent
    sys.exit("conversations.json is not inside an 'imports/' folder; pass --out <dir> (must be git-ignored).")


def visible_text(m):
    """Text the reader actually saw: text blocks only (not thinking / tool output)."""
    blocks = m.get("content") or []
    if blocks:
        parts = [b.get("text", "") for b in blocks if b.get("type") == "text" and b.get("text")]
        return "\n\n".join(p.strip("\n") for p in parts)
    return m.get("text") or ""


def active_branch(msgs):
    """Messages on the branch that ends at the newest leaf, oldest first, plus #discarded."""
    by_id = {m["uuid"]: m for m in msgs}
    has_child = {m.get("parent_message_uuid") for m in msgs}
    leaves = [m for m in msgs if m["uuid"] not in has_child]
    if not leaves:
        return msgs, 0
    leaf = max(leaves, key=lambda m: m.get("created_at") or "")
    chain, seen, cur = [], set(), leaf
    while cur is not None and cur["uuid"] not in seen:
        seen.add(cur["uuid"])
        chain.append(cur)
        cur = by_id.get(cur.get("parent_message_uuid"))
    chain.reverse()
    return chain, len(msgs) - len(chain)


def slugify(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "untitled"


def title_of(c, chain):
    if (c.get("name") or "").strip():
        return c["name"].strip()
    first = next((visible_text(m) for m in chain if m.get("sender") == "human" and visible_text(m)), "")
    first = " ".join(first.split())
    return (first[:70] + "…") if len(first) > 70 else (first or "untitled")


def tools_summary(m):
    names = collections.Counter(b.get("name") for b in (m.get("content") or []) if b.get("type") == "tool_use")
    return ", ".join(f"{n}×{k}" if k > 1 else n for n, k in names.most_common())


def render(c, chain, title, date, words, tools, dropped):
    fm = [
        "---",
        f"title: {json.dumps(title, ensure_ascii=False)}",
        f"date: {date}",
        f"updated: {day_of(c.get('updated_at'))}",
        f"uuid: {c.get('uuid', '')}",
        f"messages: {len(chain)}",
        f"words: {words}",
        f"alt_branches_dropped: {dropped}",
        f"tools: {json.dumps(dict(tools), ensure_ascii=False)}",
        "source: claude.ai export (imports/raw)",
        "---",
        "",
        f"# {title}",
        "",
    ]
    if (c.get("summary") or "").strip():
        fm += ["> **Claude's own summary:** " + " ".join(c["summary"].split()), ""]
    body = []
    for m in chain:
        who = "Me" if m.get("sender") == "human" else "Claude"
        text = visible_text(m)
        extras = []
        for a in m.get("attachments") or []:
            extras.append(f"attachment: {a.get('file_name', '?')} ({a.get('file_type', '?')}, {a.get('file_size', '?')} B)")
        for f in m.get("files") or []:
            extras.append(f"file: {f.get('file_name', '?')}")
        n_img = sum(1 for b in (m.get("content") or []) if b.get("type") == "image")
        if n_img:
            extras.append(f"{n_img} image(s)")
        t = tools_summary(m)
        if t:
            extras.append(f"tools: {t}")
        if not text and not extras:
            continue
        body.append(f"## {who}\n")
        if text:
            body.append(text + "\n")
        if extras:
            body.append("_" + " · ".join(extras) + "_\n")
    return "\n".join(fm) + "\n" + "\n".join(body)


def top_topics(docs, n=15):
    df = collections.Counter()
    for d in docs:
        words = {w for w in re.findall(r"[a-zA-Z][a-zA-Z'-]{3,}", d.lower()) if w not in STOPWORDS}
        df.update(words)
    return [(w, k) for w, k in df.most_common(n) if k > 1]


def esc(s):
    return s.replace("|", "\\|").replace("\n", " ")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", help="conversations.json, or a folder containing it (e.g. imports/raw)")
    ap.add_argument("--out", help="output folder (default: nearest parent named 'imports')")
    args = ap.parse_args()

    src = find_conversations(args.source)
    root = find_out_root(src, args.out)
    out = root / "claude"
    out.mkdir(parents=True, exist_ok=True)
    convs = json.loads(src.read_text(encoding="utf-8"))

    rows, topic_docs, used, skipped_rows = [], [], set(), []
    skipped = total_msgs = total_words = total_dropped = 0
    per_month = collections.Counter()
    dates = []
    for c in sorted(convs, key=lambda c: c.get("created_at") or ""):
        chain, dropped = active_branch(c.get("chat_messages") or [])
        if not any(visible_text(m) for m in chain):
            skipped += 1
            skipped_rows.append(f"- {day_of(c.get('created_at'))} · {c.get('uuid', '?')} · {len(c.get('chat_messages') or [])} messages, no text in export")
            continue
        date = day_of(c.get("created_at"))
        title = title_of(c, chain)
        name = f"{date}-{slugify(title)}"
        if name in used:
            name += "-" + (c.get("uuid") or "dup")[:8]
        used.add(name)
        words = sum(len(visible_text(m).split()) for m in chain)
        tools = collections.Counter()
        for m in chain:
            tools.update(b.get("name") for b in (m.get("content") or []) if b.get("type") == "tool_use")
        (out / f"{name}.md").write_text(render(c, chain, title, date, words, tools, dropped), encoding="utf-8")
        rows.append(f"| {date} | {esc(title)} | {len(chain)} | {words} | | | {name}.md |")
        topic_docs.append(title)  # titles only: the auto-summaries are full of boilerplate words
        total_msgs += len(chain)
        total_words += words
        total_dropped += dropped
        per_month[date[:7]] += 1
        dates.append(date)

    raw_root = src.parent.parent if src.parent.name == "conversations" else src.parent
    parts = sorted(p for p in raw_root.iterdir() if p.is_dir()) if raw_root.is_dir() else []
    parts_line = ", ".join(f"{p.name} ({sum(1 for f in p.rglob('*') if f.is_file())} files)" for p in parts) or "n/a"

    lines = [
        "# Claude export inventory",
        "",
        f"- **Conversations exported:** {len(rows)} of {len(convs)} in the file (skipped {skipped} with no text at all, listed at the bottom)",
        f"- **Date range:** {min(dates)} → {max(dates)} (Asia/Jakarta)" if dates else "- **Date range:** n/a",
        f"- **Messages / words (visible text, active branch):** {total_msgs} / {total_words}",
        f"- **Alternative branches dropped (retries/edits):** {total_dropped} messages",
        "- **Per month:** " + ", ".join(f"{k}: {v}" for k, v in sorted(per_month.items())),
        "- **Top topics (keyword in # of conversations):** "
        + ", ".join(f"{w} ({k})" for w, k in top_topics(topic_docs)),
        f"- **Other export parts in raw/:** {parts_line}",
        "",
        "Triage: fill **Workstream** and **Value** (high / medium / low / skip), then show the owner before processing.",
        "",
        "| Date | Title | Msgs | Words | Workstream | Value | File |",
        "|---|---|---|---|---|---|---|",
        *rows,
        "",
        "## Skipped (nothing to read in the export)",
        "",
        *(skipped_rows or ["- none"]),
        "",
    ]
    inv = root / "inventory.md"
    inv.write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(rows)} conversations -> {out}; inventory -> {inv}")


if __name__ == "__main__":
    main()
