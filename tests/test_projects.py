import json, plistlib, sys, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "tools"))
import ipa_inspect, repo_to_ci, rtl_lint

def make_ipa(tmp, signed=False):
    p = tmp / "Test.ipa"
    pl = plistlib.dumps({"CFBundleIdentifier": "com.example.test", "CFBundleName": "Test",
                         "CFBundleShortVersionString": "1.2", "CFBundleVersion": "3",
                         "MinimumOSVersion": "16.0", "CFBundleExecutable": "Test"})
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("Payload/Test.app/Info.plist", pl)
        z.writestr("Payload/Test.app/Test", b"\xcf\xfa\xed\xfe")
        if signed:
            z.writestr("Payload/Test.app/_CodeSignature/CodeResources", b"x")
            z.writestr("Payload/Test.app/embedded.mobileprovision", b"x")
    return p

def test_ipa_unsigned(tmp_path):
    info = ipa_inspect.inspect(make_ipa(tmp_path))
    assert info["bundle_id"] == "com.example.test" and info["version"] == "1.2"
    assert info["signed"] is False and info["installable_as_is"] is False
    assert any("unsigned" in w for w in info["warnings"]) and len(info["sha256"]) == 64

def test_ipa_signed(tmp_path):
    info = ipa_inspect.inspect(make_ipa(tmp_path, signed=True))
    assert info["signed"] and info["has_provisioning_profile"] and info["installable_as_is"]

def test_ipa_invalid(tmp_path):
    p = tmp_path / "bad.ipa"; p.write_bytes(b"nope")
    assert "error" in ipa_inspect.inspect(p)

def test_detect_node_python(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({"scripts": {"build": "tsc", "test": "jest"}}))
    (tmp_path / "requirements.txt").write_text("pytest\n")
    names = [s["name"] for s in repo_to_ci.detect(tmp_path)]
    assert names == ["node", "python"]
    wf = repo_to_ci.workflow(repo_to_ci.detect(tmp_path))
    assert "npm run build" in wf and "setup-python" in wf

def test_detect_swift_uses_mac(tmp_path):
    (tmp_path / "Package.swift").write_text("// swift")
    assert "macos-latest" in repo_to_ci.workflow(repo_to_ci.detect(tmp_path))

def test_detect_none(tmp_path):
    assert repo_to_ci.detect(tmp_path) == [] and repo_to_ci.main([str(tmp_path)]) == 2

def test_rtl_bidi_control(tmp_path):
    f = tmp_path / "a.md"; f.write_text("hello \u202E world\n", encoding="utf-8")
    assert any("Trojan" in i["issue"] for i in rtl_lint.lint_file(f))

def test_rtl_html_missing_dir(tmp_path):
    f = tmp_path / "a.html"; f.write_text("<html><body>سڵاو</body></html>", encoding="utf-8")
    issues = rtl_lint.lint_file(f)
    assert any('dir="rtl"' in i["issue"] for i in issues) and any("lang" in i["issue"] for i in issues)

def test_rtl_clean(tmp_path):
    f = tmp_path / "a.html"; f.write_text('<html dir="rtl" lang="ckb"><body>سڵاو</body></html>', encoding="utf-8")
    assert rtl_lint.lint_file(f) == []
