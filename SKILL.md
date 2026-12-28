---
name: find-an-issue
description: Find open source issues that are really free to work on, by filtering out ones with a pull request, an assignee or someone who already claimed them, and by checking what the project says about AI-written code. Use this whenever someone wants to contribute to open source, make a first pull request, find a "good first issue" or "help wanted" task, or asks what they could work on in a given project.
---

# Find an issue

A label like "good first issue" says little. Popular projects have dozens that were taken long ago, and some projects turn away AI-assisted work. Finding that out after doing the work wastes everyone's time, so check first.

## 1. Pick projects

Start with what the person uses, knows or builds with. Someone who uses a tool can tell whether a fix is right. Ask for two or three if you don't know. Prefer projects with commits in the last month.

## 2. Filter the issues

```
python scripts/free_issues.py owner/repo [owner/repo ...]
```

It lists open issues with a beginner label that have no assignee, no open or merged pull request, and no comment claiming them. It also prints lines about AI from the project's own rules.

GitHub allows 60 requests an hour without signing in, which covers about two projects. If `GITHUB_TOKEN` is set, the script uses it for a higher limit. Don't ask anyone to paste a token into the chat.

Useful options: `--label "help wanted"` (repeatable), `--limit 30`, `--days 365`.

## 3. Read before recommending

The script can't judge an issue. For each one you might suggest:

- Read the whole thread. Maintainers often say there that the approach is wrong or they no longer want it.
- Read the contributing guide in full, not only the lines the script found. No mention of AI doesn't mean yes.
- Check that the person can reproduce it on their own system. A Linux-only bug is a poor pick for someone on Windows.

Leave out projects that don't want AI-assisted work, and don't look for a way around the rule. Where a project wants it disclosed, disclose it. Where it wants people to write their own descriptions and replies, the person writes them.

## 4. Suggest a few

Give at most five, best first: what is wrong, why it suits them, how big it looks, and anything unclear. If nothing fits, say so. An honest "nothing good today" is better than a weak pick.

## 5. Do one properly

One focused change at a time. Reproduce the problem first, follow the project's style, add a test, and run its full checks. The person should be able to explain every line. Show them the exact text of any comment or pull request before it is posted.

Don't send many small pull requests just to collect contributions. Maintainers notice, and it counts against the person.
