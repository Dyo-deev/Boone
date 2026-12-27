# Changelog

## 1.0.0 — 2026-12-27
- Boone Mac Build action: project/workspace and scheme auto-detection,
  DerivedData/SwiftPM caching, unsigned build, IPA packaging with content
  verification, step summary, failure diagnostics artifact.
- Reusable workflow `reusable-mac-ipa-build.yml`.
- CLI `tools/boone_mac_build.py`: detect / validate / generate / doctor.
- Example SwiftUI app `examples/HelloIPA` (programmatically generated
  Xcode project) built into a real IPA in CI; Swift Package example.
- CI on Ubuntu + macOS: unit tests, CLI smoke tests, YAML validation.
