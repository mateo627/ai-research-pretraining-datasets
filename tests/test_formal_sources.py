import hashlib
import subprocess
import unittest
from unittest.mock import patch

from scripts import check_formal_sources as fs

A = "a" * 40
B = "b" * 40
TEXT = (f"ref: refs/heads/main\tHEAD\n{A}\tHEAD\n{B}\trefs/tags/v1\n"
        f"{A}\trefs/tags/v1^{{}}\n{A}\trefs/heads/main\n")


class FormalSourceTests(unittest.TestCase):
    def test_primary_and_period_repositories(self):
        data = fs.validate()
        self.assertEqual(len(data), 47)
        self.assertEqual(sum(x["branches"] for x in data), 100)
        self.assertEqual(sum(x["tags"] for x in data), 26)
        self.assertEqual(sum(x["source"].startswith("google-deepmind/formal-papers")
                             for x in data), 43)

    def test_anthropic_repositories_have_independent_pins(self):
        records = {r["source"]: r for r in fs.validate() if r["source"].startswith("anthropics/")}
        math = records["anthropics/formal-math"]
        fermat = records["anthropics/fermats-last-theorem"]
        self.assertTrue(records.keys() <= fs.PRIMARY)
        self.assertEqual((math["branches"], math["tags"]), (14, 1))
        self.assertEqual((fermat["branches"], fermat["tags"], fermat["reachable_commits"]), (1, 0, 3))
        self.assertEqual(fermat["revision"], "6e837e75355538c7f80bab5b956861e86c4eacc2")
        self.assertNotEqual(fermat["tree"], math["tree"])
        self.assertNotEqual(fermat["refs_sha256"], math["refs_sha256"])

    def test_annotated_tag(self):
        result = fs.advertised(TEXT)
        payload = f"HEAD {A}\nrefs/heads/main {A}\nrefs/tags/v1 {B}\n"
        self.assertEqual(result["refs_sha256"], hashlib.sha256(payload.encode()).hexdigest())
        self.assertEqual(result["tags"], 1)
        self.assertEqual(result["revision"], A)
        self.assertEqual(result["branch"], "main")

    def test_malformed_refs_rejected(self):
        for text in (TEXT.replace(f"{A}\tHEAD", f"{B}\tHEAD"),
                     TEXT + f"{A}\trefs/tags/v1\n", TEXT.replace(A, "bad")):
            with self.assertRaises(ValueError):
                fs.advertised(text)

    def test_change_outside_default_branch(self):
        item = dict(source="openai/math", **fs.advertised(TEXT))
        with patch.object(subprocess, "check_output", return_value=TEXT + f"{B}\trefs/heads/topic\n"):
            result = fs.compare(item)
        self.assertEqual(result["status"], "changed")
        self.assertEqual(set(result["changes"]), {"branches", "refs_sha256"})

    def test_unreachable_source(self):
        with patch.object(subprocess, "check_output", side_effect=subprocess.TimeoutExpired("git", 1)):
            result = fs.compare({"source": "openai/math"})
        self.assertEqual(result["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()
