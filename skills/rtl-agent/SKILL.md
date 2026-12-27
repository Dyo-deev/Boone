---
name: rtl-agent
description: Build correct Kurdish (Sorani), Arabic, Persian, Urdu and Hebrew RTL interfaces and documents with a coding agent. Use for any RTL language UI, translation, or mixed-direction text.
---

# RTL agent (Kurdish / Arabic first)

RTL is underserved in agent tooling: agents ship LTR layouts with Arabic text
pasted in, broken punctuation, and bidi bugs. Do it properly.

## Rules
1. Set direction at the root: `<html dir="rtl" lang="ckb">` (Sorani Kurdish),
   `lang="ar"` Arabic, `fa` Persian, `ur` Urdu, `he` Hebrew.
2. Use CSS logical properties (`margin-inline-start`, `padding-inline-end`,
   `text-align: start`) — never hard-code left/right for RTL layouts.
3. Numbers, code, URLs and Latin names inside RTL text need bidi isolation
   (`<bdi>` or `unicode-bidi: isolate`); phone numbers and prices break otherwise.
4. Sorani Kurdish uses Arabic script with its own letters (ە ڕ ڵ ێ ۆ گ چ پ ژ ڤ);
   do not substitute Arabic/Persian spellings. Kurdish Latin (Kurmanji) is LTR.
5. Fonts must cover the script (e.g. Noto Naskh Arabic / Noto Sans Arabic);
   test with real text, not lorem ipsum.
6. Markdown on GitHub: wrap RTL blocks in `<div dir="rtl" lang="ckb">...</div>`.
7. Lint before shipping: `python3 tools/rtl_lint.py <path>` — catches bidi
   control characters (Trojan Source), presentation forms, missing dir/lang.

## Never
- Never insert bidi control characters to "fix" rendering.
- Never machine-translate UI strings without telling the user they are unreviewed.
