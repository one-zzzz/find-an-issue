# find-an-issue

[![Tests](https://github.com/one-zzzz/find-an-issue/actions/workflows/tests.yml/badge.svg)](https://github.com/one-zzzz/find-an-issue/actions/workflows/tests.yml)

A skill for [Claude](https://claude.com). Find open source issues that nobody has taken yet.

> "Find me a first issue in a Rust project"

Most "good first issue" labels are out of date: someone already has a pull request open, or said they are on it. This skill checks each one, and reads what the project says about AI-written code before you start.

## Example

```
$ python scripts/free_issues.py lsd-rs/lsd --days 3650 --limit 12
lsd-rs/lsd: 16,422 stars, Rust, last push 2026-12-21
  Rules: no contributing guide found
  FREE https://github.com/lsd-rs/lsd/issues/574
    Feature request: Color override setting for file/directory indicator column (2021-11-01, 2 comments)
  FREE https://github.com/lsd-rs/lsd/issues/334
    "cannot access '.'" error on Windows (2020-03-08, 14 comments)
  FREE https://github.com/lsd-rs/lsd/issues/304
    Add as Copr repo (2019-11-20, 3 comments)
  3 free of 9 checked
```

## What it leaves out

- Issues with an open or merged pull request
- Issues assigned to someone
- Issues where a comment says "I'd like to work on this"

It only reads from GitHub. Without signing in, GitHub allows 60 requests an hour, which is about two projects. Set `GITHUB_TOKEN` for more.

## Install

**Claude Code, as a plugin:**

```
/plugin marketplace add one-zzzz/claude-skills
/plugin install find-an-issue@one-zzzz-skills
```

**Claude Code, by hand:**

```
git clone https://github.com/one-zzzz/find-an-issue ~/.claude/skills/find-an-issue
```

**Claude app:** download this repository as a zip and upload it where you manage your skills.

It needs Python 3.10 or newer and an internet connection, and no other packages.

## Tests

```
python -m unittest discover tests
```

## License

[MIT](LICENSE)
