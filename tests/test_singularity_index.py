import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import singularity_index as si


def example(name, category="math", weight=1.0):
    return {"id": name, "eci": 151.23, "slope": 0.1, "categories": [category],
            "included": True, "organization": "test", "baseWeight": weight,
            "quality": 100, "olderVersion": weight < 1, "categoryFactor": 1,
            "organizationFactor": 1, "siWeight": weight}


class IndexTests(unittest.TestCase):
    def test_pins_are_evaluation_only(self):
        cfg = si.pin()
        self.assertEqual(len(cfg["files"]), 7)
        for entry in cfg["files"].values():
            self.assertRegex(entry["sha256"], r"^[0-9a-f]{64}$")
            self.assertGreater(entry["bytes"], 0)
        for name in ("DATASET_REGISTRY.json", "TRAINING_MIXTURES.json"):
            text = (si.ROOT / name).read_text(encoding="utf-8").lower()
            self.assertNotIn("singularityindex.xyz", text)
            self.assertNotIn("singularity-index", text)

    def test_snapshot_refuses_same_size_corruption(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "models.csv"
            f.write_bytes(b"model")
            meta = {"bytes": 5, "sha256": hashlib.sha256(b"model").hexdigest()}
            si.verify_file(f, meta)
            f.write_bytes(b"mOdel")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                si.verify_file(f, meta)
            f.write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "Size"):
                si.verify_file(f, meta)

    def test_fit_and_boundaries(self):
        b = example("a")
        self.assertEqual(si.fit([(b, 0.5)]), 151.23)
        for rows in ([], [(b, 1)], [(b, 0)]):
            self.assertIsNone(si.fit(rows))

    def test_reweighting_and_version_discount(self):
        active = [example("a"), example("b", weight=0.25)]
        self.assertAlmostEqual(sum(si.scaled_weights(active).values()), 1.25)
        active[0]["siWeight"] = 0.5
        with self.assertRaisesRegex(ValueError, "Final weight"):
            si.scaled_weights(active)

    def test_multi_tag_must_drop_once_per_tag(self):
        a, b, c = example("a"), example("b"), example("c", "science")
        a["categories"].append("science")
        with patch.object(si, "fit", return_value=100) as calculate:
            result = si.omit_groups([(a, 0.1), (b, 0.5), (c, 0.4)], 101)
        self.assertEqual(result["max_shift"], 1)
        self.assertEqual([call.args[0][0][0]["id"] for call in calculate.call_args_list], ["c", "b"])
        self.assertTrue(all(len(call.args[0]) == 1 for call in calculate.call_args_list))

    def test_missing_is_distinct_from_zero(self):
        a, b, c = example("a"), example("b"), example("c")
        c["included"] = False
        data = {"benchmarks": [a, b, c], "scores": {"a": {"m": 0}, "c": {"m": 1}}}
        self.assertEqual(si.samples_by_model(data)["m"], [(a, 0)])

    def test_exact_ids_and_small_overlap(self):
        data = dict(date="2026-12-16", benchmarks=[example("task")],
                    models=[dict(id=n, lab="sample", ranked=False, si=151.23) for n in ("a", "b")],
                    scores={"task": {"a": 0.5, "b": 0.5}})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "index.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with patch.object(si, "verify_file"):
                result = si.compare(path.parent, ["a", "b"])
                self.assertEqual(result["shared_benchmarks"], ["task"])
                self.assertIsNone(result["models"][0]["shared_only"])
                with self.assertRaisesRegex(ValueError, "Unknown"):
                    si.compare(path.parent, ["a", "a-uncensored"])
                with self.assertRaisesRegex(ValueError, "distinct"):
                    si.compare(path.parent, ["a", "a"])

    def test_release_summaries(self):
        report_dir = si.ROOT / "benchmarks" / "singularity-index" / si.pin()["date"]
        def read(name):
            return json.loads((report_dir / (name + ".json")).read_text(encoding="utf-8"))
        audit = read("audit")
        self.assertEqual(audit["date"], si.pin()["date"])
        self.assertEqual(audit["with_score"] + audit["without_score"], audit["models"])
        self.assertEqual(audit["category_omission"]["models"], audit["with_twenty"])
        self.assertEqual(audit["active_pairs"], 7037)
        for filename, size in [("frontier", 40), ("open-models", 17)]:
            group = read(filename)
            self.assertEqual(len(set(group["shared_benchmarks"])), size)
            for entry in group["models"]:
                self.assertEqual(entry["shared_results"], size)
                self.assertGreaterEqual(entry["results"], size)
                self.assertLessEqual(entry["lower90"], entry["published"])
                self.assertGreaterEqual(entry["upper90"], entry["published"])


if __name__ == "__main__":
    unittest.main()
