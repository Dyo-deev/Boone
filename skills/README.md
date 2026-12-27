# Agent skills

Boone Mac Build ships as an **agent skill** so any coding agent can build
iOS apps for a developer who has no Mac.

| Agent | Install |
|---|---|
| Claude Code | Copy `skills/boone-mac-build/` to `.claude/skills/` in your repo (already done in this repo) |
| OpenCode | Copy to `.opencode/skills/boone-mac-build/` |
| Codex | Copy to `~/.codex/skills/boone-mac-build/` and reference it from `AGENTS.md` |
| Any agent | Point it at `skills/boone-mac-build/SKILL.md` |

The skill teaches the agent the full loop: detect → validate → generate
workflow → push → watch CI → fix failures from the build log → deliver the
unsigned IPA from Artifacts, with signing left to the user.
