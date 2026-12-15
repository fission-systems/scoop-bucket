import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bucket  # noqa: E402

ZIP_URL = "https://github.com/fission-systems/Fission/releases/download/v1.2.0/fission-x86_64-pc-windows-msvc.zip"
H = "9061fc1f8418ff6d042c83e9c5b9464a9e52d34f1e40b86a4be3c071100a4f5a"


def manifest(**over):
    m = {"version": "1.2.0", "architecture": {"64bit": {"url": ZIP_URL, "hash": H}},
         "bin": "bin\\fission_cli.exe"}
    m.update(over)
    return m


SUMS = f"{H}  fission-x86_64-pc-windows-msvc.zip\n{'0' * 64}  fission-x86_64-apple-darwin.tar.gz\n"


class Check(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        bucket.TARGET = Path(self.tmp.name) / "fission-cli.json"

    def test_accepts_the_release(self):
        bucket.check("v1.2.0", manifest(), SUMS)

    def test_rejects_wrong_version_url_hash_and_prerelease(self):
        for tag, m, sums in [
            ("v1.2.0", manifest(version="1.1.0"), SUMS),
            ("v1.2.0", manifest(architecture={"64bit": {"url": ZIP_URL.replace("v1.2.0", "v1.1.0"), "hash": H}}), SUMS),
            ("v1.2.0", manifest(architecture={"64bit": {"url": ZIP_URL, "hash": "1" * 64}}), SUMS),
            ("v1.2.0", manifest(), SUMS.splitlines()[1]),
            ("v1.3.0-rc.1", manifest(), SUMS),
        ]:
            with self.assertRaises(SystemExit, msg=(tag, m)):
                bucket.check(tag, m, sums)

    def test_never_moves_back(self):
        bucket.TARGET.write_text(json.dumps({"version": "1.10.0"}))
        with self.assertRaises(SystemExit):
            bucket.check("v1.2.0", manifest(), SUMS)
        bucket.TARGET.write_text(json.dumps({"version": "1.2.0"}))
        bucket.check("v1.2.0", manifest(), SUMS)


if __name__ == "__main__":
    unittest.main()
