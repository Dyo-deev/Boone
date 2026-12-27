# Boone projects — agent skills for the gaps

Dec 2026 GitHub trending is agent skills and multi-agent fleets, but they assume
a desktop, a Mac, and English LTR. Boone builds for everyone else: phone-first,
no-Mac, Kurdish/Arabic RTL. Each project is a real tool + tests + an agent
skill any coding agent (Claude Code, OpenCode, Codex) can use.

| Project | Gap | Tool | Skill |
|---|---|---|---|
| [Boone Mac Build](MAC-BUILD.md) | iOS builds need a Mac | GitHub Action + CLI | `skills/boone-mac-build` |
| IPA Sign & Install | IPA guides assume Mac/Xcode | `tools/ipa_inspect.py` — inspect any IPA before signing | `skills/ipa-sign-install` |
| Repo → CI | Agents invent CI commands | `tools/repo_to_ci.py` — detect stack, generate real workflow | `skills/repo-to-ci` |
| RTL Agent | Kurdish/Arabic RTL ignored by agent tooling | `tools/rtl_lint.py` — bidi/RTL lint | `skills/rtl-agent` |

## Try them
```bash
python3 tools/ipa_inspect.py MyApp.ipa          # signed? bundle id? min iOS?
python3 tools/repo_to_ci.py . --write           # working CI for this repo
python3 tools/rtl_lint.py docs/                 # RTL/bidi problems
```

Copy any `skills/<name>/` folder into your agent's skills directory
(e.g. `.claude/skills/`) and the agent knows how to do the job properly.
