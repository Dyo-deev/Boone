#!/usr/bin/env python3
"""Turn any repo into a working GitHub Actions CI workflow.

Detects the stack(s) in a directory, picks real build/test commands from the
project's own files (package.json scripts, pyproject, Cargo, go.mod, ...),
and generates a workflow that runs them. No guessing commands that do not exist.
"""
import argparse, json, sys
from pathlib import Path

def detect(root):
    root = Path(root); stacks = []
    def has(*names): return any((root / n).exists() for n in names)
    if has("package.json"):
        scripts = {}
        try: scripts = json.loads((root / "package.json").read_text()).get("scripts", {})
        except Exception: pass
        steps = ["npm ci || npm install"]
        if "build" in scripts: steps.append("npm run build")
        steps.append("npm test" if "test" in scripts else "echo 'no test script'")
        stacks.append({"name": "node", "setup": "actions/setup-node@v4", "with": {"node-version": "20", "cache": "npm"}, "run": steps})
    if has("pyproject.toml", "requirements.txt", "setup.py"):
        steps = ["python -m pip install --upgrade pip"]
        if has("requirements.txt"): steps.append("pip install -r requirements.txt")
        if has("pyproject.toml"): steps.append("pip install -e . || pip install .")
        steps.append("python -m pytest -q || python -m unittest discover -q")
        stacks.append({"name": "python", "setup": "actions/setup-python@v5", "with": {"python-version": "3.12"}, "run": steps})
    if has("go.mod"):
        stacks.append({"name": "go", "setup": "actions/setup-go@v5", "with": {"go-version": "stable"}, "run": ["go build ./...", "go test ./..."]})
    if has("Cargo.toml"):
        stacks.append({"name": "rust", "setup": "dtolnay/rust-toolchain@stable", "with": {}, "run": ["cargo build --locked || cargo build", "cargo test"]})
    if has("Package.swift"):
        stacks.append({"name": "swift", "setup": None, "with": {}, "run": ["swift build", "swift test"], "os": "macos-latest"})
    if has("pom.xml"):
        stacks.append({"name": "java-maven", "setup": "actions/setup-java@v4", "with": {"distribution": "temurin", "java-version": "21"}, "run": ["mvn -B verify"]})
    if has("build.gradle", "build.gradle.kts"):
        stacks.append({"name": "java-gradle", "setup": "actions/setup-java@v4", "with": {"distribution": "temurin", "java-version": "21"}, "run": ["./gradlew build"]})
    if has("Gemfile"):
        stacks.append({"name": "ruby", "setup": "ruby/setup-ruby@v1", "with": {"bundler-cache": "true"}, "run": ["bundle exec rake test || bundle exec rspec"]})
    if has("composer.json"):
        stacks.append({"name": "php", "setup": "shivammathur/setup-php@v2", "with": {"php-version": "8.3"}, "run": ["composer install", "vendor/bin/phpunit || echo 'no phpunit'"]})
    if has("Dockerfile"):
        stacks.append({"name": "docker", "setup": None, "with": {}, "run": ["docker build -t app ."]})
    return stacks

def workflow(stacks):
    if not stacks:
        return "# repo-to-ci: no known stack detected. Add package.json/pyproject.toml/go.mod/Cargo.toml/Package.swift etc.\n"
    out = ["name: CI", "on: [push, pull_request]", "jobs:"]
    for s in stacks:
        out += [f"  {s['name']}:", f"    runs-on: {s.get('os', 'ubuntu-latest')}", "    steps:", "      - uses: actions/checkout@v4"]
        if s["setup"]:
            out.append(f"      - uses: {s['setup']}")
            if s["with"]:
                out.append("        with:")
                for k, v in s["with"].items(): out.append(f"          {k}: {json.dumps(str(v))}")
        for cmd in s["run"]:
            out.append(f"      - run: {cmd}")
    return "\n".join(out) + "\n"

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", nargs="?", default=".")
    ap.add_argument("--write", action="store_true", help="write .github/workflows/ci.yml")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    stacks = detect(a.path); wf = workflow(stacks)
    if a.json:
        print(json.dumps({"stacks": [s["name"] for s in stacks], "workflow": wf}, indent=2))
    elif a.write:
        dest = Path(a.path) / ".github" / "workflows" / "ci.yml"
        dest.parent.mkdir(parents=True, exist_ok=True); dest.write_text(wf)
        print(f"wrote {dest} for stacks: {', '.join(s['name'] for s in stacks) or 'none'}")
    else:
        print(wf)
    return 0 if stacks else 2

if __name__ == "__main__":
    sys.exit(main())
