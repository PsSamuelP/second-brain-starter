# Using this second brain with ChatGPT

This starter was built with Claude Code, but the notes are plain text files, so ChatGPT can use them too. Pick one way.

> I checked OpenAI's help pages when writing this, but ChatGPT changes often. Button names may differ. If something does not match, see the official Codex docs at https://developers.openai.com/codex.

## Which way?
| | Way 1: Codex (automatic) | Way 2: ChatGPT Project (by hand) |
|---|---|---|
| Who does the filing? | The AI saves and organises notes in your repo | You copy and paste notes into GitHub |
| Effort | Some setup, then easy | Easy setup, daily copy-paste |
| Risk | Check that your ChatGPT plan includes Codex | You may stop after a few weeks |

ChatGPT's normal GitHub connection is **read-only** (OpenAI's help page says so), so plain chat cannot save notes into your repo. Codex is the OpenAI tool that can.

## First: make your own copy
1. Open the starter on GitHub and click **Use this template → Create a new repository**.
2. Name it `second-brain` and choose **Private**.

## Way 1: Codex
1. In ChatGPT, open **Codex** and connect your GitHub account. When it asks which repositories to allow, choose only your `second-brain` repo.
2. Start a task on that repo and send this first message:
   > Read AGENTS.md. Help me finish setting up this second brain. Ask me one question at a time to fill every [bracket] in AGENTS.md, about-me.md and glossary.md. Then create one folder in 30-work/ per area of my life using templates/workstream-overview.md and delete 30-work/_example-area.
3. Codex usually finishes by offering a **pull request** (a "please add this" request). Open it on GitHub and click **Merge**. Nothing is saved to your main notes until you click Merge.
4. Every day: start a task, say what you learned ("dump this: ..."), then merge.

## Way 2: ChatGPT Project (by hand)
1. In ChatGPT, create a **Project** called "Second Brain".
2. Open `AGENTS.md` on GitHub, copy everything, and paste it into the Project's **instructions**. Fill in the [brackets] with ChatGPT's help.
3. Upload `about-me.md` and `glossary.md` to the Project.
4. Chat as usual. At the end of a useful chat, send:
   > Turn what we discussed into a note using this format: title, Idea, Observation, Interpretation, Application, Connections, Questions. Keep it short.
5. On GitHub: **Add file → Create new file**, name it `10-notes/<short-title>.md`, paste the note, click **Commit changes**.

## Bring your old ChatGPT history in
**Easiest:** ask ChatGPT: "Summarize everything you know about me, my work, my projects and the decisions we made. Be detailed." Save the answer as `00-inbox/chatgpt-summary.md` (GitHub: **Add file → Create new file**). Then ask your AI: "Read my chatgpt-summary file and turn it into organised notes following the dump rules."

**Full history:** ChatGPT → profile menu → **Settings → Data controls → Export data**. OpenAI emails a zip with `conversations.json` (business and enterprise workspaces cannot export this way). If you run Codex on your own computer, put the file in an `imports/` folder and ask it to run `python3 scripts/chatgpt_export_inventory.py imports/conversations.json`. That makes one readable file per chat plus a list to pick from. The `imports/` folder is never uploaded to GitHub, on purpose: raw chats often hold private things.

## Stay safe
- Keep the repo **Private**.
- No passwords, card numbers or ID numbers in any note.
- Read a summary before you save it: remove other people's private details.
