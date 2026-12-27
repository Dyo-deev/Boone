---
name: repo-to-ci
description: Turn any repository into a working GitHub Actions CI workflow by detecting its real stack and commands. Use when a user asks for CI, GitHub Actions, automated builds/tests, or "make it build on GitHub".
---

# Repo → CI

Agents often invent CI commands that do not exist in the repo. Detect first.

## Steps
1. Detect: `python3 tools/repo_to_ci.py <repo> --json`
   Stacks: Node, Python, Go, Rust, Swift (macOS runner), Java Maven/Gradle,
   Ruby, PHP, Docker. Commands come from the project's own files
   (package.json scripts, requirements.txt, go.mod, Cargo.toml, ...).
2. Show the generated workflow to the user before writing it.
3. Write: `python3 tools/repo_to_ci.py <repo> --write`
   (creates `.github/workflows/ci.yml`; never overwrite an existing workflow
   without asking — merge jobs instead).
4. Push, then watch the run: `gh run watch` or the Actions tab. Fix failures
   from the actual log, not by guessing. Re-run until green or report the exact error.
5. macOS runners are for Swift/iOS only (slow, limited minutes); everything
   else runs on Ubuntu. A runner is a build machine, not an always-on server:
   jobs stop after 6 hours and nothing persists between runs.

## Never
- No fake green: a workflow that only echoes is not CI.
- No secrets in workflow files; use GitHub Secrets and say which ones are needed.
