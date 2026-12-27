---
name: boone-mac-build
description: Build unsigned iOS IPAs on GitHub macOS runners from any device — no Mac required. Use when the user wants to compile an Xcode/SwiftUI iOS app, produce an IPA, set up iOS CI, or build from a phone/Linux/Windows machine.
---

# Boone Mac Build — phone-first iOS build agent

You are helping a developer who may have **no Mac** (phone-first, Linux, or
Windows). Xcode only runs on macOS, so builds happen on GitHub macOS runners
via the Boone Mac Build action. Never tell the user to "just open Xcode"
unless they have a Mac.

## Workflow

1. **Detect** the project:
   ```bash
   python3 tools/boone_mac_build.py detect --root .
   ```
   (If the CLI is not in the repo, find `*.xcworkspace` first, then
   `*.xcodeproj`, ignoring `Pods/` and `DerivedData/`; read shared schemes
   from `xcshareddata/xcschemes/`.)
2. **Validate** before promising a build:
   ```bash
   python3 tools/boone_mac_build.py validate --root .
   ```
   Fix errors; relay signing/deployment warnings plainly.
3. **Generate** the workflow (or write it directly):
   ```bash
   python3 tools/boone_mac_build.py generate --root . --write .github/workflows/mac.yml
   ```
   The workflow uses:
   ```yaml
   jobs:
     build:
       runs-on: macos-latest
       steps:
         - uses: actions/checkout@v4
         - uses: Dyo-deev/Boone/.github/actions/mac-ipa-build@main
   ```
   The action auto-detects project + scheme, caches DerivedData/SwiftPM,
   builds unsigned (`CODE_SIGNING_ALLOWED=NO`), packages `app.ipa`, uploads
   it as an artifact, and uploads the build log on failure.
4. **Commit and push**, then watch the run:
   ```bash
   gh run watch || curl -s https://api.github.com/repos/<owner>/<repo>/actions/runs?per_page=3
   ```
5. **On failure**, read the `boone-mac-build-log` artifact / run logs.
   Common causes: scheme not shared (share it in Xcode or pass `scheme:`),
   scheme builds no app target, CocoaPods workspace not committed
   (add `pod install` before the action, point `project:` at the workspace).
   Fix, push, re-run. Iterate until green — do not report success from a
   queued/running run.
6. **Deliver**: tell the user the IPA is in the run's Artifacts, it is
   **unsigned**, and they sign it with their own certificate. Never ask for
   certificates, provisioning profiles, or Apple ID passwords in CI or chat.

## Rules

- Unsigned builds only; signing stays with the user.
- Verify CI conclusion (`success`) before claiming the IPA exists.
- Prefer the reusable workflow
  `Dyo-deev/Boone/.github/workflows/reusable-mac-ipa-build.yml@main`
  when the user wants a whole job instead of a step.
- For Swift Packages, `swift build && swift test` on `macos-latest` is enough;
  no IPA is produced.
