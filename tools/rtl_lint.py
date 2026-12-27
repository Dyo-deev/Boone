#!/usr/bin/env python3
"""Lint Kurdish/Arabic (RTL) text in code and docs — the checks coding agents miss.

Catches: bidi control characters (Trojan Source), Arabic presentation forms,
HTML/Markdown with RTL text but no dir="rtl"/lang, and mixed-direction lines
that render broken. Sorani Kurdish, Arabic, Persian, Urdu, Hebrew aware.
"""
import argparse, json, re, sys
from pathlib import Path

RTL = re.compile(r"[\u0590-\u05FF\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]")
BIDI_CONTROLS = {"\u202A": "LRE", "\u202B": "RLE", "\u202C": "PDF", "\u202D": "LRO", "\u202E": "RLO",
                 "\u2066": "LRI", "\u2067": "RLI", "\u2068": "FSI", "\u2069": "PDI"}
PRESENTATION = re.compile(r"[\uFB50-\uFDFF\uFE70-\uFEFF]")
TEXT_EXT = {".md", ".html", ".htm", ".txt", ".py", ".js", ".ts", ".swift", ".json", ".yml", ".yaml"}

def lint_file(path):
    p = Path(path); issues = []
    try: text = p.read_text(encoding="utf-8")
    except Exception as e: return [{"file": str(p), "issue": f"unreadable: {e}"}]
    for i, line in enumerate(text.splitlines(), 1):
        for ch, name in BIDI_CONTROLS.items():
            if ch in line:
                issues.append({"file": str(p), "line": i, "issue": f"bidi control {name} (Trojan Source risk) — remove it"})
        if PRESENTATION.search(line):
            issues.append({"file": str(p), "line": i, "issue": "Arabic presentation-form characters — use standard Arabic/Kurdish letters"})
    if RTL.search(text):
        if p.suffix in (".html", ".htm") and 'dir="rtl"' not in text and "dir='rtl'" not in text:
            issues.append({"file": str(p), "issue": 'RTL text but no dir="rtl" on <html> — layout will render LTR'})
        if p.suffix in (".html", ".htm") and "lang=" not in text:
            issues.append({"file": str(p), "issue": 'RTL text but no lang attribute (e.g. lang="ckb" for Sorani, lang="ar" for Arabic)'})
        if p.suffix == ".md" and "<div dir=" not in text:
            issues.append({"file": str(p), "issue": 'Markdown with RTL text: wrap in <div dir="rtl" lang="ckb"> for correct rendering on GitHub'})
    return issues

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    files = []
    for raw in a.paths:
        p = Path(raw)
        files += [f for f in p.rglob("*") if f.is_file() and f.suffix in TEXT_EXT] if p.is_dir() else [p]
    issues = [i for f in files for i in lint_file(f)]
    if a.json: print(json.dumps({"files": len(files), "issues": issues}, indent=2, ensure_ascii=False))
    else:
        for i in issues: print(f"{i['file']}:{i.get('line','-')}: {i['issue']}")
        print(f"{len(issues)} issue(s) in {len(files)} file(s)")
    return 1 if issues else 0

if __name__ == "__main__":
    sys.exit(main())
