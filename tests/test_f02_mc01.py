"""Offline tests for paired policies. No model, network or Lean needed."""
from contextlib import redirect_stdout
from copy import deepcopy
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch
import sys

from scripts.f02_mc01 import __main__ as cli, experiment as ex, live


def run(*args):
    with patch.object(sys, "argv", ["mc01", *map(str, args)]), redirect_stdout(StringIO()):
        cli.main()


class Budgets(unittest.TestCase):
    def test_inclusive_and_no_skipping(self):
        rows = [{"gpu_ms":8, "checks":1, "verified":False},
                {"gpu_ms":2, "checks":2, "verified":True}]
        self.assertEqual(ex.bounded(rows, "gpu_ms", 10, 3), (True, False))
        self.assertEqual(ex.bounded(rows, "gpu_ms", 9, 3), (False, False))
        self.assertEqual(ex.bounded(rows, "gpu_ms", 10, 2), (False, False))
        self.assertEqual(ex.bounded(rows[:1], "gpu_ms", 10, 2), (False, True))
        self.assertEqual(ex.bounded(rows, "gpu_ms", 2), (False, False))

    def test_policy_uses_only_prefix(self):
        miss = {"body":"  simp"}
        self.assertEqual(ex.choose("adaptive", []), 2)
        self.assertEqual(ex.choose("adaptive", [miss]), 2)
        self.assertEqual(ex.choose("adaptive", [dict(body="")]), 4)
        self.assertEqual(ex.choose("adaptive", [miss, miss]), 4)
        self.assertEqual(ex.choose("R2", [miss,miss]), 2)
        self.assertEqual(ex.choose("R4", []), 4)

    def test_cached_work(self):
        shape = dict(hidden=4, kv=2, ff=8, vocab=32)
        # P=3, G=2 -> four processed tokens, ten causal pairs and two logits.
        linear = 2*16+2*4*2+3*4*8
        expected = 2*(4*(32*linear+4*4*4*32)+2*4*32) + 4*4*32*10
        self.assertEqual(ex.work(shape, 2, 3, 2), expected)
        self.assertGreater(ex.work(shape, 4, 3, 2), expected)
        with self.assertRaises(ValueError):
            ex.work(shape, 4, 3, 0)

    def test_paired(self):
        self.assertEqual(ex.paired(set(range(6)), {6,7})["exact_p"], .2890625)
        self.assertEqual(ex.paired(set(), set())["exact_p"], 1.)

    def test_receipt_binding(self):
        body = "  trivial"
        r = dict(status="PASS", executed=True, defeq_result="PASS", kernel_check="PASS",
                 input_sha256=sha256(b"trivial").hexdigest(), environment_sha256="env",
                 proof_expr_sha256="p", canonical_type_sha256="c", inferred_type_sha256="t",
                 options_sha256="o", sorted_axioms=[], axiom_check_complete=True,
                 dependency_policy_result="PASS", fresh_worker_id="a")
        event = dict(receipts=[r,dict(r, fresh_worker_id="b")], verified=True,
                     status="ACCEPTED", body=body, checks=2)
        ex.audit_receipts(event, "", "env")
        for key, value in [("proof_expr_sha256","another"), ("status","TIMEOUT"),
                           ("sorted_axioms", ["sorryAx"]), ("fresh_worker_id","a")]:
            modified = deepcopy(event)
            modified["receipts"][1][key] = value
            with self.assertRaises(ValueError):
                ex.audit_receipts(modified, "", "env")
        with self.assertRaises(ValueError):
            ex.audit_receipts(dict(event, body="rfl"), "", "env")
        with self.assertRaises(ValueError):
            ex.audit_receipts(dict(event, receipts=[r]), "", "env")

    def test_statement_translation(self):
        self.assertEqual(live.statement("theorem t (x y : ℕ) (h₀ : x = (y+1)) : x > 0"),
                         ("∀ (x y : ℕ) (h₀ : x = (y+1)), x > 0", "intro x y h₀\n"))
        self.assertEqual(live.statement("lemma a : True"), ("True", ""))
        self.assertEqual(ex.proof_input("intro x\n","  rfl\n  done"), "intro x\nrfl\ndone")
        self.assertEqual(ex.proof_input("intro x\n"," "), "")
        with self.assertRaises(ValueError):
            live.statement("theorem a (x : Nat : True")

    def test_live_adapter_slot_pairing_and_duplicate_charge(self):
        # Exercise the production call boundary with a stand-in for CUDA and Lean.
        engine = live.Live.__new__(live.Live)
        engine.torch = MagicMock()
        engine.torch.cuda.Event.return_value.elapsed_time.return_value = 10.5
        engine.torch.cuda.max_memory_allocated.return_value = 4096
        engine.tok = MagicMock()
        engine.tok.return_value.to.return_value.input_ids.shape = (1, 13)
        engine.sampling = MagicMock()
        engine.sampling.decode_batch.return_value = [MagicMock()]
        engine.sampling.decode_batch.return_value[0].tolist.return_value = [54, 6, 2]
        engine.sampling.clean_lean_proof.return_value = "  rfl"
        engine.shape = cli.Fixture.shape
        engine.seed, engine.max_new = 42, 224
        engine.cpu_ms = MagicMock(return_value=5)
        engine.net, engine.verify, engine.options = object(), object(), {}
        target = dict(id="t", prompt="example")
        with patch.object(live, "replay", return_value=("INVALID_PROOF","test",[dict(executed=True)])) as replay:
            first = engine.attempt(target, 2, 1, set())
            engine.sampling.uniform_draws.assert_not_called()
            second = engine.attempt(target, 4, 2, {first["body"]})
            replay.assert_called_once()
        engine.sampling.uniform_draws.assert_called_once_with(42,[("t", 2)],224,"cuda")
        self.assertEqual([x.kwargs["depth"] for x in engine.sampling.decode_batch.call_args_list], [2,4])
        self.assertEqual(first["checks"], 1)
        self.assertEqual(second["checks"], 0)
        self.assertEqual(second["gpu_ms"], 10.5)
        self.assertGreater(second["flops_est"], first["flops_est"])
        self.assertEqual(second["status"], "DUPLICATE")


class Command(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)/"run"

    def test_calibration_separation(self):
        dev = dict(name="a", split="valid", formal_statement="theorem a : True := by sorry")
        test = dict(name="b", split="test", formal_statement="theorem b (x : Nat) : x=x := by\n  sorry")
        self.out.write_text(json.dumps(dev)+"\n"+json.dumps(test))
        development, held = live.load_panel(self.out,None,1)
        self.assertEqual(development[0]["id"], "a")
        self.assertEqual(held[0]["prompt"], "import Mathlib\n\ntheorem b (x : Nat) : x=x := by\n")
        self.out.write_text(json.dumps(dev)+"\n"+json.dumps(dict(dev,name="c",split="test")))
        with self.assertRaises(ValueError):
            live.load_panel(self.out,None,1)

    def test_archive(self):
        run("historical", "--out", self.out)
        with (self.out/"prefixes.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([int(x["solves"]) for x in rows if x["depth4_prefix"]=="0"],
                         [0,36,42,49,51])
        self.assertEqual([int(x["solves"]) for x in rows if x["depth2_prefix"]=="0"],
                         [0,37,39,46,47])
        self.assertEqual(int(rows[-1]["solves"]), 53)

    def test_smoke_and_interrupt(self):
        run("smoke", "--out", self.out)
        run("check", "--out", self.out)
        result = json.loads((self.out/"summary.json").read_bytes())
        self.assertEqual(result["evidence"], "fixture")
        self.assertEqual(len(result["curves"]), 12)
        checks = self.out/"checksums.json"
        original = checks.read_bytes()
        with self.assertRaises(SystemExit):
            run("smoke", "--out", self.out)
        checks.unlink()
        (self.out/"records"/"00001.json").unlink()
        with self.assertRaisesRegex(SystemExit, "Cannot mix"):
            run("smoke", "--out", self.out, "--resume", "--seed", 17)
        run("smoke", "--out", self.out, "--resume")
        self.assertEqual(checks.read_bytes(), original)
        path = self.out/"records"/"00002.json"
        record = json.loads(path.read_bytes())
        self.assertEqual(record["policies"]["adaptive"][1]["status"], "DUPLICATE")
        self.assertEqual(record["policies"]["adaptive"][1]["checks"], 0)
        record["policies"]["R4"][0]["depth"] = 2
        path.write_bytes(cli.encoded(record))
        with self.assertRaisesRegex(SystemExit, "checksum"):
            run("check", "--out", self.out)
        checks.write_bytes(cli.encoded(cli.inventory(self.out, 6)))
        with self.assertRaisesRegex(SystemExit, "slot or depth"):
            run("check", "--out", self.out)

    def test_no_silent_fallback(self):
        with self.assertRaises(SystemExit):
            run("run", "--out", self.out, "--panel", self.out/"missing", "--parent-dir", self.out,
                "--f02-ckpt-dir", self.out, "--lean-bin", self.out, "--lean-root", self.out)
        self.assertFalse(self.out.exists())

    def test_score_rejects_nonfinite_or_incomplete_logs(self):
        run("smoke","--out",self.out,"--maximum","5")
        meta = json.loads((self.out/"manifest.json").read_bytes())
        data = cli.load_ledger(self.out, meta)
        curves = ex.score(meta,data)["curves"]
        self.assertTrue(any(sum(r["short"].values()) > 0 for r in curves))
        first = data["toy-0"]["R2"]
        first[0]["gpu_ms"] = float("nan")
        with self.assertRaisesRegex(ValueError, "gpu_ms"):
            ex.score(meta,data)
        data.pop("toy-0")
        with self.assertRaisesRegex(ValueError, "roster"):
            ex.score(meta,data)
