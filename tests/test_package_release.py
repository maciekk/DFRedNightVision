import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

SPEC = importlib.util.spec_from_file_location(
    "package_release", Path(__file__).resolve().parents[1] / "tools/package_release.py"
)
release = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release)


class PackagingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.output = self.root / "bin"
        self.output.mkdir()
        self.destination = self.root / "dist"
        (self.root / "ModInfo.xml").write_text('<xml><Version value="0.1.0" /></xml>')
        (self.output / "ModInfo.xml").write_bytes((self.root / "ModInfo.xml").read_bytes())
        (self.output / "DFRedNightVision.dll").write_bytes(b"test fixture")
        for name in release.DOC_FILES:
            (self.root / name).write_text("test documentation")

    def test_allowlist_and_checksum(self):
        (self.output / "Assembly-CSharp.dll").write_bytes(b"must not ship")
        (self.output / "DFRedNightVision.pdb").write_bytes(b"must not ship")
        archive, checksum = release.package(self.root, self.output, self.destination)
        with ZipFile(archive) as bundle:
            self.assertIsNone(bundle.testzip())
            self.assertEqual(
                set(bundle.namelist()),
                {f"DFRedNightVision/{name}" for name in release.RUNTIME_FILES + release.DOC_FILES},
            )
        self.assertEqual(
            checksum.read_text(),
            f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n",
        )

    def test_missing_binary_fails(self):
        (self.output / "DFRedNightVision.dll").unlink()
        with self.assertRaises(FileNotFoundError):
            release.package(self.root, self.output, self.destination)
        self.assertFalse(self.destination.exists())

    def test_stale_metadata_fails(self):
        (self.output / "ModInfo.xml").write_text('<xml><Version value="0.0.0" /></xml>')
        with self.assertRaisesRegex(ValueError, "stale"):
            release.package(self.root, self.output, self.destination)

    def test_invalid_version_fails(self):
        (self.root / "ModInfo.xml").write_text('<xml><Version value="../bad" /></xml>')
        with self.assertRaisesRegex(ValueError, "numeric version"):
            release.package(self.root, self.output, self.destination)


if __name__ == "__main__":
    unittest.main()
