import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import boone_mac_build as bmb

def make_project(root: Path, name="Demo", scheme=True, workspace=False):
    proj = root / f"{name}.xcodeproj"
    proj.mkdir(parents=True)
    (proj / "project.pbxproj").write_text(
        f'/* {name} */ = {{ isa = PBXNativeTarget; productType = "com.apple.product-type.application"; }} '
        'CODE_SIGN_STYLE = Automatic; IPHONEOS_DEPLOYMENT_TARGET = 16.0;')
    if scheme:
        d = proj / "xcshareddata" / "xcschemes"; d.mkdir(parents=True)
        (d / f"{name}.xcscheme").write_text("<Scheme/>")
    if workspace:
        (root / f"{name}.xcworkspace").mkdir()
    return proj

class DetectTests(unittest.TestCase):
    def test_detect_project_and_scheme(self):
        with tempfile.TemporaryDirectory() as td:
            make_project(Path(td))
            r = bmb.detect(Path(td))
            self.assertEqual(r["recommended"], {"project": "Demo.xcodeproj", "scheme": "Demo"})
    def test_workspace_preferred(self):
        with tempfile.TemporaryDirectory() as td:
            make_project(Path(td), workspace=True)
            r = bmb.detect(Path(td))
            self.assertEqual(r["projects"][0]["kind"], "workspace")
    def test_scheme_fallback_to_app_target(self):
        with tempfile.TemporaryDirectory() as td:
            make_project(Path(td), scheme=False)
            self.assertEqual(bmb.find_schemes(Path(td) / "Demo.xcodeproj"), ["Demo"])
    def test_spm_detected(self):
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "Package.swift").write_text("// swift-tools-version:5.9")
            r = bmb.detect(Path(td))
            self.assertEqual(r["projects"][0]["kind"], "spm")
    def test_empty_dir(self):
        with tempfile.TemporaryDirectory() as td:
            r = bmb.validate(Path(td), None, None)
            self.assertFalse(r["ok"])

class ValidateGenerateTests(unittest.TestCase):
    def test_validate_warns_signing(self):
        with tempfile.TemporaryDirectory() as td:
            make_project(Path(td))
            r = bmb.validate(Path(td), None, None)
            self.assertTrue(r["ok"])
            self.assertTrue(any("automatic signing" in w for w in r["warnings"]))
    def test_generate_workflow(self):
        text = bmb.generate_workflow("Demo.xcodeproj", "Demo")
        self.assertIn("macos-latest", text)
        self.assertIn("Dyo-deev/Boone/.github/actions/mac-ipa-build@main", text)
        self.assertIn("${{ steps.build.outputs.ipa-path }}", text)
    def test_cli_generate_write(self):
        with tempfile.TemporaryDirectory() as td:
            make_project(Path(td))
            out = Path(td) / ".github/workflows/mac.yml"
            rc = bmb.main(["generate", "--root", td, "--write", str(out)])
            self.assertEqual(rc, 0)
            self.assertIn("scheme: Demo", out.read_text())
    def test_doctor(self):
        self.assertIn("python", bmb.doctor())

if __name__ == "__main__":
    unittest.main()
