# Mac Build — no Mac needed

Build iOS apps on a real GitHub Mac from any phone or computer.

## Use in your repo

```yaml
jobs:
  build:
    runs-on: macos-latest
    steps:
      - uses: actions/checkout@v4
      - uses: Dyo-deev/Boone/.github/actions/mac-ipa-build@main
        with:
          project: MyApp.xcodeproj
          scheme: MyApp
      - uses: actions/upload-artifact@v4
        with:
          name: ipa
          path: app.ipa
```

The IPA is unsigned. Sign it with your own certificate.

## What it does
- Runs on GitHub's macOS runners (real Mac, Xcode included)
- Builds with `xcodebuild`, code signing off
- Packages the `.app` into an `.ipa` ready to download

Built by Boone + Dyo-deev. Request from iPhone, build on Mac, IPA back.
