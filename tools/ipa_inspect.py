#!/usr/bin/env python3
"""Inspect an .ipa before signing/installing. Read-only; never modifies the IPA.

Reports bundle id, version, minimum iOS, executable, frameworks, whether it is
signed, whether a provisioning profile is embedded, size and SHA-256, plus
plain warnings a phone-first user (or coding agent) can act on.
"""
import argparse, hashlib, json, plistlib, re, sys, zipfile
from pathlib import Path

def inspect(path):
    p = Path(path)
    data = p.read_bytes()
    info = {"file": p.name, "size_bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(), "warnings": []}
    try:
        z = zipfile.ZipFile(p)
    except zipfile.BadZipFile:
        info["error"] = "not a zip/IPA file"; return info
    names = z.namelist()
    apps = sorted({n.split("/")[1] for n in names if n.startswith("Payload/") and len(n.split("/")) > 2 and n.split("/")[1].endswith(".app")})
    info["apps"] = apps
    if not apps:
        info["error"] = "no Payload/*.app found — not a valid IPA"; return info
    app = apps[0]; base = f"Payload/{app}/"
    info["signed"] = any(n.startswith(base + "_CodeSignature/") for n in names)
    info["has_provisioning_profile"] = (base + "embedded.mobileprovision") in names
    info["frameworks"] = sorted({n.split("/")[3] for n in names if n.startswith(base + "Frameworks/") and len(n.split("/")) > 3})
    plist_name = base + "Info.plist"
    if plist_name in names:
        try:
            pl = plistlib.loads(z.read(plist_name))
            info.update({
                "bundle_id": pl.get("CFBundleIdentifier"),
                "name": pl.get("CFBundleDisplayName") or pl.get("CFBundleName"),
                "version": pl.get("CFBundleShortVersionString"),
                "build": pl.get("CFBundleVersion"),
                "minimum_ios": pl.get("MinimumOSVersion"),
                "executable": pl.get("CFBundleExecutable"),
                "device_families": pl.get("UIDeviceFamily"),
            })
            exe = base + str(pl.get("CFBundleExecutable", ""))
            info["executable_present"] = exe in names
            if not info["executable_present"]:
                info["warnings"].append("executable named in Info.plist is missing from the bundle")
        except Exception as e:
            info["warnings"].append(f"Info.plist could not be parsed: {e}")
    else:
        info["warnings"].append("Info.plist missing")
    if not info["signed"]:
        info["warnings"].append("unsigned: sign it with your own certificate before installing (e.g. AltStore/SideStore/ESign with your Apple ID)")
    if info["signed"] and not info["has_provisioning_profile"]:
        info["warnings"].append("signed but no embedded provisioning profile: may not install on a normal device")
    if len(apps) > 1:
        info["warnings"].append(f"multiple .app bundles: {apps}")
    info["installable_as_is"] = bool(info["signed"] and info["has_provisioning_profile"] and not info.get("error"))
    return info

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("ipa"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    info = inspect(a.ipa)
    if a.json:
        print(json.dumps(info, indent=2, ensure_ascii=False))
    else:
        for k, v in info.items():
            if k != "warnings": print(f"{k}: {v}")
        for w in info["warnings"]: print(f"WARNING: {w}")
    return 1 if info.get("error") else 0

if __name__ == "__main__":
    sys.exit(main())
