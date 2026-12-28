"""List a project's beginner issues that nobody has taken, and its rules about AI.

Usage: python free_issues.py OWNER/REPO [...] [--label NAME]... [--limit 20] [--days 730]

Uses GITHUB_TOKEN when it is set. Only reads.
"""
import argparse
import base64
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

LABELS = ("good first issue", "good-first-issue", "help wanted")
RULES = ("CONTRIBUTING.md", ".github/CONTRIBUTING.md", "docs/CONTRIBUTING.md", "AI_POLICY.md", ".github/AI_POLICY.md",
         ".github/PULL_REQUEST_TEMPLATE.md", ".github/pull_request_template.md")
ABOUT_AI = re.compile(r"\bAI\b|\bLLMs?\b|\bcopilot\b|\bchatgpt\b|\bclaude\b|generative|vibe.?cod", re.I)
CLAIM = re.compile(
    r"\b(?:i can|i could|i'll|i will|i'd like to|would like to|i want to|would love to|let me|can i|may i|could i)\b[^.\n]{0,40}"
    r"\b(?:work|take|try|tackle|fix|implement|pick|handle|look into|give)\b|\bworking on (?:this|it|a)\b|\bassign (?:this|it|me)\b|"
    r"^\s*[./]?(?:take|assign|claim)\s*$", re.I | re.M)


class Stop(Exception):
    pass


def get(path):
    """Return the parsed answer, or None when it doesn't exist."""
    ask = urllib.request.Request("https://api.github.com/" + path,
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "find-an-issue"})
    if os.environ.get("GITHUB_TOKEN"):
        ask.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    try:
        with urllib.request.urlopen(ask, timeout=30) as answer:
            return json.load(answer)
    except urllib.error.HTTPError as problem:
        if problem.code == 404:
            return None
        if problem.code in (403, 429):
            reset = problem.headers.get("X-RateLimit-Reset")
            wait = f" Try again in {max(1, round((int(reset) - time.time()) / 60))} minutes." if reset else ""
            raise Stop("GitHub's request limit is used up." + wait)
        raise Stop(f"GitHub answered {problem.code}")
    except urllib.error.URLError as problem:
        raise Stop(f"Can't reach GitHub: {problem.reason}")


def taken(repo, events):
    """Why an issue isn't free, or None."""
    for event in events:
        if event.get("event") == "cross-referenced":
            other = (event.get("source") or {}).get("issue") or {}
            pull = other.get("pull_request")
            if pull and (other.get("repository") or {}).get("full_name", "").lower() == repo.lower():
                if other.get("state") == "open":
                    return "has an open pull request"
                if pull.get("merged_at"):
                    return "has a merged pull request"
        elif event.get("event") == "commented" and CLAIM.search(event.get("body") or ""):
            return "someone claimed it"
    return None


def ai_rules(repo):
    files, seen = {}, set()
    for name in RULES:
        found = get(f"repos/{repo}/contents/{name}")
        if isinstance(found, dict) and found.get("content") and found.get("sha") not in seen:
            seen.add(found["sha"])
            text = base64.b64decode(found["content"]).decode("utf-8", "replace")
            files[found["path"]] = [line.strip()[:200] for line in text.splitlines() if ABOUT_AI.search(line)]
    return files


def look(repo, labels, limit, days):
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        raise Stop(f"'{repo}' should look like owner/name")
    info = get(f"repos/{repo}")
    if info is None:
        raise Stop(f"No project called {repo}")
    print(f"\n{info['full_name']}: {info['stargazers_count']:,} stars, {info['language']}, last push {info['pushed_at'][:10]}"
          + (" (ARCHIVED, no longer takes changes)" if info["archived"] else ""))
    if info["archived"]:
        return
    rules = ai_rules(repo)
    if not rules:
        print("  Rules: no contributing guide found")
    for name, lines in rules.items():
        print(f"  Rules in {name}: " + ("doesn't mention AI" if not lines else "about AI:"))
        for line in lines[:12]:
            print(f"    > {line}")
    issues = {}
    oldest = time.strftime("%Y-%m-%d", time.gmtime(time.time() - days * 86400))
    for label in labels:
        wanted = urllib.parse.urlencode({"state": "open", "assignee": "none", "labels": label, "per_page": 50})
        for issue in get(f"repos/{repo}/issues?{wanted}") or []:
            if "pull_request" not in issue and issue["created_at"] >= oldest:
                issues[issue["number"]] = issue
    newest = sorted(issues.values(), key=lambda i: i["created_at"], reverse=True)
    free = 0
    for issue in newest[:limit]:
        if taken(repo, get(f"repos/{repo}/issues/{issue['number']}/timeline?per_page=100") or []):
            continue
        free += 1
        print(f"  FREE {issue['html_url']}\n    {issue['title']} ({issue['created_at'][:10]}, {issue['comments']} comments)")
    print(f"  {free} free of {min(limit, len(newest))} checked" + (f", {len(newest) - limit} more not checked" if len(newest) > limit else ""))


def main(argv=None):
    ask = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ask.add_argument("repos", nargs="+")
    ask.add_argument("--label", action="append")
    ask.add_argument("--limit", type=int, default=20)
    ask.add_argument("--days", type=int, default=730)
    args = ask.parse_args(argv)
    try:
        for repo in args.repos:
            look(repo, args.label or LABELS, args.limit, args.days)
    except Stop as problem:
        print(f"Stopped: {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
