# Contributing

Thanks for helping Boone Mac Build grow.

1. Fork, branch, make your change.
2. Run the tests: `python3 -m unittest tests.test_mac_build -v`
3. If you touch the action or workflows, keep YAML valid — CI checks it on
   Ubuntu and macOS, and builds the example app into an IPA on a Mac runner.
4. Open a pull request describing what changed and why.

Rules: no secrets or certificates in CI, unsigned builds only, keep the
action usable with zero configuration for a standard Xcode project.
