#!/usr/bin/env python3
"""Boone Mac Build CLI.

Build unsigned iOS IPAs on GitHub macOS runners — no Mac required.

Commands:
  detect    Find Xcode projects/workspaces/SPM packages and their schemes.
  validate  Check a project is ready for an unsigned CI build.
  generate  Write a ready-to-commit GitHub Actions workflow.
  doctor    Report the local environment (macOS/Xcode when present).
"""
from __future__ import annotations
import argparse, json, os, platform, re, shutil, subprocess, sys
from pathlib import Path

SKIP_DIRS = {".git", "DerivedData", "Pods", ".build", "node_modules", "build"}

def _walk(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        yield Path(dirpath), dirnames, filenames

def find_projects(root: Path) -> list[dict]:
    """Return [{path, kind}] for .xcworkspace/.xcodeproj/Package.swift under root."""
    found = []
    for dirpath, dirnames, filenames in _walk(root):
        for d in list(dirnames):
            if d.endswith(".xcworkspace"):
                found.append({"path": str((dirpath / d).relative_to(root)), "kind": "workspace"})
            elif d.endswith(".xcodeproj"):
                found.append({"path": str((dirpath / d).relative_to(root)), "kind": "project"})
        if "Package.swift" in filenames:
            found.append({"path": str((dirpath / "Package.swift").relative_to(root)), "kind": "spm"})
    # A workspace usually wraps a project: prefer workspaces, then projects, then SPM.
    order = {"workspace": 0, "project": 1, "spm": 2}
    return sorted(found, key=lambda p: (order[p["kind"]], p["path"].count("/"), p["path"]))

def find_schemes(project_path: Path) -> list[str]:
    """Shared schemes from xcshareddata/xcschemes, else app targets from pbxproj."""
    schemes = []
    for base in [project_path, project_path.parent]:
        for scheme_file in sorted(base.rglob("xcshareddata/xcschemes/*.xcscheme")):
            schemes.append(scheme_file.stem)
    if schemes:
        return sorted(set(schemes))
    pbx = project_path / "project.pbxproj"
    if pbx.is_file():
        text = pbx.read_text(errors="ignore")
        # Application targets: productType = "com.apple.product-type.application"
        for m in re.finditer(r'/\* ([^*]+) \*/ = \{\s*isa = PBXNativeTarget;.*?productType = "com\.apple\.product-type\.application";', text, re.S):
            schemes.append(m.group(1).strip())
    return sorted(set(schemes))

def detect(root: Path) -> dict:
    projects = find_projects(root)
    result = {"root": str(root), "projects": [], "recommended": None}
    for p in projects:
        entry = dict(p)
        if p["kind"] in ("project", "workspace"):
            entry["schemes"] = find_schemes(root / p["path"])
        result["projects"].append(entry)
    for p in result["projects"]:
        if p["kind"] in ("workspace", "project") and p.get("schemes"):
            result["recommended"] = {"project": p["path"], "scheme": p["schemes"][0]}
            break
    if result["recommended"] is None and projects:
        result["recommended"] = {"project": projects[0]["path"], "scheme": None}
    return result

def validate(root: Path, project: str | None, scheme: str | None) -> dict:
    errors, warnings = [], []
    info = detect(root)
    if not info["projects"]:
        errors.append("No .xcodeproj, .xcworkspace or Package.swift found.")
        return {"ok": False, "errors": errors, "warnings": warnings, "detect": info}
    chosen = project or (info["recommended"] or {}).get("project")
    chosen_scheme = scheme or (info["recommended"] or {}).get("scheme")
    if chosen and not (root / chosen).exists():
        errors.append(f"Project not found: {chosen}")
    if chosen and chosen.endswith((".xcodeproj", ".xcworkspace")) and not chosen_scheme:
        warnings.append("No shared scheme found. Share the scheme in Xcode "
                        "(Product > Scheme > Manage Schemes > Shared) or pass --scheme.")
    # Signing / deployment-target hints from pbxproj files.
    for dirpath, dirnames, _ in _walk(root):
        for d in dirnames:
            if d.endswith(".xcodeproj"):
                pbx = dirpath / d / "project.pbxproj"
                if pbx.is_file():
                    text = pbx.read_text(errors="ignore")
                    if "CODE_SIGN_STYLE = Automatic" in text:
                        warnings.append(f"{d}: automatic signing is on; CI builds unsigned "
                                        "(CODE_SIGNING_ALLOWED=NO), sign the IPA yourself.")
                    targets = sorted(set(re.findall(r"IPHONEOS_DEPLOYMENT_TARGET = ([\d.]+);", text)))
                    if targets:
                        warnings.append(f"{d}: iOS deployment target(s): {', '.join(targets)}")
    return {"ok": not errors, "errors": errors, "warnings": warnings,
            "project": chosen, "scheme": chosen_scheme, "detect": info}

WORKFLOW_TEMPLATE = """name: Mac IPA Build
on:
  workflow_dispatch:
  push:
    branches: [main]
jobs:
  build-ipa:
    runs-on: macos-latest
    steps:
      - uses: actions/checkout@v4
      - name: Build unsigned IPA on a GitHub Mac
        id: build
        uses: Dyo-deev/Boone/.github/actions/mac-ipa-build@main
        with:
          project: {project}
          scheme: {scheme}
          configuration: {configuration}
          output-name: {output}
      - uses: actions/upload-artifact@v4
        with:
          name: ipa
          path: ${{{{ steps.build.outputs.ipa-path }}}}
"""

def generate_workflow(project: str, scheme: str, configuration="Release", output="app.ipa") -> str:
    return WORKFLOW_TEMPLATE.format(project=project, scheme=scheme,
                                    configuration=configuration, output=output)

def doctor() -> dict:
    info = {"platform": platform.platform(), "python": platform.python_version(),
            "xcodebuild": shutil.which("xcodebuild"), "swift": shutil.which("swift")}
    if info["xcodebuild"]:
        try:
            out = subprocess.run(["xcodebuild", "-version"], capture_output=True, text=True, timeout=30)
            info["xcode_version"] = out.stdout.strip().splitlines()
        except Exception as exc:  # pragma: no cover
            info["xcode_version_error"] = str(exc)
    return info

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="boone-mac-build", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("detect", "validate", "generate"):
        p = sub.add_parser(name)
        p.add_argument("--root", default=".")
        p.add_argument("--project")
        p.add_argument("--scheme")
        if name == "generate":
            p.add_argument("--configuration", default="Release")
            p.add_argument("--output", default="app.ipa")
            p.add_argument("--write", help="Write workflow to this path instead of stdout")
    sub.add_parser("doctor")
    args = ap.parse_args(argv)
    if args.cmd == "doctor":
        print(json.dumps(doctor(), indent=2)); return 0
    root = Path(args.root).resolve()
    if args.cmd == "detect":
        print(json.dumps(detect(root), indent=2)); return 0
    if args.cmd == "validate":
        result = validate(root, args.project, args.scheme)
        print(json.dumps(result, indent=2))
        return 0 if result["ok"] else 1
    # generate
    result = validate(root, args.project, args.scheme)
    if not result["ok"] or not result["scheme"]:
        print(json.dumps(result, indent=2), file=sys.stderr)
        print("Cannot generate: fix errors / pass --project and --scheme.", file=sys.stderr)
        return 1
    text = generate_workflow(result["project"], result["scheme"], args.configuration, args.output)
    if args.write:
        dest = Path(args.write); dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text); print(f"Wrote {dest}")
    else:
        print(text)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
