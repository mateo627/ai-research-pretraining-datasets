"""The versioned download stays verifiable even when the live report changes."""

import hashlib
import json
from pathlib import Path
import unittest
from zipfile import ZipFile


TAG = "lean-eval-v1.0.0"
FOLDER = Path(__file__).resolve().parents[1] / "releases" / TAG


def checksums(files):
    return "".join(
        f"{hashlib.sha256(content).hexdigest()}  {name}\n"
        for name, content in sorted(files.items())
    ).encode("utf-8")


class EvaluationDownloadTests(unittest.TestCase):
    def test_download_and_unpacked_files(self):
        files = {item.name: item.read_bytes() for item in FOLDER.iterdir() if item.is_file()}
        manifest = files.pop("SHA256SUMS.txt")
        self.assertEqual(manifest, checksums(files))
        self.assertEqual(set(files), {TAG + ".zip", "CITATION.cff", "SOURCE.json", "results.json"})
        meta = json.loads(files["SOURCE.json"])
        self.assertEqual(meta["tag"], TAG)
        self.assertEqual(len(set(meta["scorecards"])), 5)
        names = set(meta["scorecards"]) | {
            "README.md", "CITATION.cff", "SOURCE.json", "results.json", "SHA256SUMS",
            "scripts/check_lean_results.py", "tests/test_lean_results.py",
            "f02_rec_artifacts_reports/results.html",
        }
        with ZipFile(FOLDER / (TAG + ".zip")) as archive:
            self.assertEqual(sorted(archive.namelist()), sorted(TAG + "/" + name for name in names))
            self.assertLess(sum(f.file_size for f in archive.infolist()), 2_000_000)
            contents = {name: archive.read(TAG + "/" + name) for name in names}
        inner = contents.pop("SHA256SUMS")
        self.assertEqual(inner, checksums(contents))
        for name in ("CITATION.cff", "SOURCE.json", "results.json"):
            self.assertEqual(contents[name], files[name], name)
