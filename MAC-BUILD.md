# 🍎 Boone Mac Build — phone-first iOS build agent

**Build iOS apps on a real GitHub Mac — from an iPhone, a Windows PC, or Linux. No Mac required.**

## The gap

Coding agents and agent skills are everywhere, but almost all of them assume
you own a Mac for iOS work. Phone-first and non-Mac developers are locked out
of compiling their own apps. Boone Mac Build closes that gap: it is an
**agent skill + GitHub Action + CLI** that teaches any coding agent
(Claude Code, OpenCode, Codex) to build unsigned IPAs on GitHub macOS
runners, watch CI, fix failures from the build log, and deliver the IPA —
while signing stays with you.

Boone Mac Build is a GitHub Action, a reusable workflow, and a CLI that together
turn any Xcode project into an unsigned `.ipa` on GitHub's macOS runners.
You sign the IPA with your own certificate afterwards.

[![Mac Build](https://github.com/Dyo-deev/Boone/actions/workflows/mac-build.yml/badge.svg)](https://github.com/Dyo-deev/Boone/actions/workflows/mac-build.yml)
[![Mac Build CI](https://github.com/Dyo-deev/Boone/actions/workflows/mac-build-ci.yml/badge.svg)](https://github.com/Dyo-deev/Boone/actions/workflows/mac-build-ci.yml)

## Why

Xcode only runs on macOS. If you develop from a phone or a non-Mac computer,
you still need a Mac to compile. GitHub provides macOS runners with Xcode
preinstalled — Boone Mac Build makes them one step away, with the boring parts
(project/scheme detection, unsigned build flags, IPA packaging, caching,
diagnostics) handled for you.

## Quick start (30 seconds)

Add `.github/workflows/mac.yml` to your repo:

```yaml
name: Mac IPA Build
on: [workflow_dispatch, push]
jobs:
  build:
    runs-on: macos-latest
    steps:
      - uses: actions/checkout@v4
      - uses: Dyo-deev/Boone/.github/actions/mac-ipa-build@main
```

That's it. The action auto-detects your `.xcworkspace`/`.xcodeproj` and scheme,
builds unsigned, packages `app.ipa`, and uploads it as a workflow artifact.
Download it from the run's **Artifacts** section and sign it with your certificate.

## Full options

```yaml
      - uses: Dyo-deev/Boone/.github/actions/mac-ipa-build@main
        id: build
        with:
          project: MyApp.xcworkspace     # optional, auto-detected
          scheme: MyApp                  # optional, auto-detected
          configuration: Release         # default
          output-name: MyApp.ipa         # default app.ipa
          working-directory: ios         # default .
          cache: "true"                  # DerivedData + SwiftPM cache
          upload-artifact: "true"        # upload IPA as artifact
          extra-args: ""                 # extra xcodebuild arguments
```

Outputs: `ipa-path`, `project`, `scheme`.

## Reusable workflow

Prefer a whole job? Call the reusable workflow from your repo:

```yaml
jobs:
  ipa:
    uses: Dyo-deev/Boone/.github/workflows/reusable-mac-ipa-build.yml@main
    with:
      scheme: MyApp
      output-name: MyApp.ipa
```

## Use it from your coding agent

Install the skill (see [skills/README.md](skills/README.md)) and ask your
agent: *"Build my iOS app into an IPA."* It will detect, validate, generate
the workflow, push, watch CI, and iterate on failures by itself.

## CLI

Validate a project and generate the workflow for you — runs anywhere Python 3 does:

```bash
python3 tools/boone_mac_build.py detect   --root .        # find projects + schemes
python3 tools/boone_mac_build.py validate --root .        # signing/deployment warnings
python3 tools/boone_mac_build.py generate --root . --write .github/workflows/mac.yml
python3 tools/boone_mac_build.py doctor                   # environment report
```

## How it works

1. **Detect** — finds the workspace/project (workspaces win, `Pods/` and
   `DerivedData/` are ignored) and reads schemes via `xcodebuild -list -json`.
2. **Cache** — DerivedData and SwiftPM packages, keyed on `Package.resolved`
   and `project.pbxproj`.
3. **Build** — `xcodebuild -sdk iphoneos -destination generic/platform=iOS`
   with `CODE_SIGNING_ALLOWED=NO`, so no certificates or provisioning profiles
   are needed in CI.
4. **Package** — copies the `.app` into `Payload/` and zips it as an `.ipa`,
   verifying the contents.
5. **Report** — a step summary with project/scheme/Xcode version; on failure
   the full build log is uploaded as the `boone-mac-build-log` artifact.

## Examples in this repo

- [`examples/HelloIPA`](examples/HelloIPA) — a complete SwiftUI app whose
  `.xcodeproj` was generated programmatically; CI builds it into a real IPA
  with this action on every change and verifies the IPA contents.
- [`examples/HelloMac`](examples/HelloMac) — a Swift Package built and tested
  on the Mac runner.

## Signing the IPA

The IPA is **unsigned** by design — your certificate never enters CI.
Sign it on your device/computer with your own certificate and provisioning
profile (e.g. your usual sideloading tool), then install.

## Troubleshooting

| Symptom | Fix |
|---|---|
| "No scheme found" | In Xcode: Product → Scheme → Manage Schemes → tick **Shared**, commit `xcshareddata/xcschemes/`. Or pass `scheme:`. |
| "No .app produced" | The scheme must build an iOS **app** target, not only a framework/test target. |
| CocoaPods project | Commit `Pods/` or add a `pod install` step before this action; point `project:` at the `.xcworkspace`. |
| Build fails only in CI | Download the `boone-mac-build-log` artifact from the failed run. |
| Slow builds | Keep `cache: "true"` (default); first run populates the cache. |

## Limits

- GitHub macOS runners are ephemeral: great for builds, not a persistent Mac.
- Unsigned output only; signing is intentionally left to you.
- Runner Xcode version follows `macos-latest`; pin `runs-on: macos-14` etc. if you need a specific one.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Tests: `python3 -m unittest tests.test_mac_build`.

MIT licensed — see [LICENSE](LICENSE). Built by **Boone** with Dyo-deev:
request from iPhone, build on Mac, IPA back. 💎
