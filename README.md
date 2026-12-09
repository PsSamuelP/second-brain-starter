# Second Brain Starter

A private notes folder that an AI reads and writes for you. You talk (voice or text); the AI files it, links it, reminds you, and works from it.

> **Using ChatGPT instead of Claude? Read [CHATGPT.md](CHATGPT.md) instead of the setup below.** The notes and rules are the same; only the setup differs.

## Setup (about 1 hour)
1. On GitHub, click **Use this template → Create a new repository**. Name it `second-brain` and set it to **Private**.
2. Open it in Claude Code (Claude desktop app → Code tab → pick the repo, or claude.ai/code).
3. Send this first message:
   > Help me finish setting up this second brain. Ask me one question at a time to fill every [bracket] in AGENTS.md, about-me.md and glossary.md. Then create one folder in 30-work/ per area of my life using templates/workstream-overview.md, delete 30-work/_example-area, and commit and push.
4. Test it: say one thing you learned this week. Claude should save it in `00-inbox/`, turn it into a note in `10-notes/`, and push it.

## Daily use
Just talk. No command is needed, but these work too:

| Command | What it does |
|---|---|
| `/dump` | Turn a brain dump into connected notes |
| `/ask` | Ask your own brain a question (answers cite your notes) |
| `/check` | Review a draft against what you already know |
| `/study` | Spaced-repetition quiz, or "teach me X" |
| `/import` | Bring in old Claude chats, documents or files |
| `/week-ahead` | Sunday brief for the coming week |
| `/week-close` | Friday review of the week |

## First 4 weeks
| Week | Goal | Done when |
|---|---|---|
| 1 | Setup, first dumps, import old material | 10+ notes; about-me and glossary filled; each area has `_overview.md` |
| 2 | Connect Gmail/Calendar (optional); schedule the weekly briefs | the first Sunday brief arrives on its own |
| 3 | Daily habit | dumps 4–5 days a week; first `/check` on a real draft |
| 4 | Review and tune | first `/study` quiz; your own rules added to AGENTS.md |

To run the briefs on their own, ask Claude: "Schedule /week-ahead every Sunday 8pm and /week-close every Friday 9pm."

## Tips
- Start a new session per topic or per day. Long sessions cost more.
- Add names and words voice-typing gets wrong to `glossary.md`.
- Only add more skills or helper agents when a task keeps repeating.
- On a laptop, open this folder in Obsidian to see the graph of your notes.
