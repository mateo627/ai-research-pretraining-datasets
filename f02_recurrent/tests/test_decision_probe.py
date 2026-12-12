"""CPU tests with a randomly initialized Qwen2. No external weights or panels."""
import unittest
from unittest.mock import patch

import torch

from f02_recurrent import F02RecurrentConfig, F02RecurrentQwen2ForCausalLM
from f02_recurrent import decision_probe as probe
from f02_recurrent.tests.test_p1_parity import make_tiny_qwen2


class Tokenizer:
    all_special_ids = (0,)

    def encode(self, text, *, add_special_tokens):
        assert not add_special_tokens
        return list(text.encode())


def tiny_model(**config):
    return F02RecurrentQwen2ForCausalLM(
        make_tiny_qwen2(17).requires_grad_(False),
        F02RecurrentConfig(arm="infiloop_channel", core_start=1, core_end=3,
                           use_lora_adapters=True, **config),
    ).eval()


class DecisionProbeTests(unittest.TestCase):
    def test_parent_identity_and_repeat_only_weight_effect(self):
        model = tiny_model(default_R=2)
        ids, labels = probe.prepare(Tokenizer(), "Answer:", 20)
        with torch.no_grad():
            x = torch.tensor([ids])
            expected = model.base_model(input_ids=x, attention_mask=torch.ones_like(x),
                                        use_cache=False, logits_to_keep=1).logits[0, -1, labels]
        with patch.object(model, "forward", wraps=model.forward) as call, \
                patch.object(model, "generate", side_effect=AssertionError):
            before = probe.decide(model, ids, labels)
            self.assertEqual([c.kwargs["R"] for c in call.call_args_list], [1, 2, 4])
            for c in call.call_args_list:
                self.assertTrue(torch.equal(c.kwargs["input_ids"], x))
                self.assertFalse(c.kwargs["use_cache"])
        self.assertEqual(before["1"]["logits"], expected.tolist())
        self.assertEqual([d["layer_visits"] for d in before.values()], [4, 6, 10])
        with torch.no_grad():
            model.core_adapters[0].o_B.normal_(std=0.2)
        after = probe.decide(model, ids, labels)
        self.assertEqual(before["1"]["logits"], after["1"]["logits"])
        for depth in ("2", "4"):
            self.assertNotEqual(before[depth]["logits"], after[depth]["logits"])

    def test_bad_first_visit_or_missing_depth_fails_before_query(self):
        for model in (tiny_model(adapter_on_first_visit=True), tiny_model(enabled_depths=(1, 2))):
            with patch.object(model, "forward", side_effect=AssertionError), self.assertRaises(ValueError):
                probe.decide(model, [1], [2, 3, 4, 5])

    def test_broken_schedule_is_rejected(self):
        model = tiny_model()
        forward = model.forward

        def drop_trace(**kwargs):
            kwargs.pop("trace_hook", None)
            return forward(**kwargs)

        with patch.object(model, "forward", side_effect=drop_trace), self.assertRaisesRegex(
                RuntimeError, "layer visit sequence"):
            probe.decide(model, [1], [2, 3, 4, 5])

    def test_wrong_parent_dispatch_is_rejected(self):
        model = tiny_model()
        forward = model.forward
        with patch.object(model, "forward", side_effect=lambda **kw: forward(
                force_generic_one_pass=True, **kw)), self.assertRaisesRegex(RuntimeError, "native parent"):
            probe.decide(model, [1], [2, 3, 4, 5])
        self.assertFalse(model.base_model._forward_hooks)

    def test_context_boundary_duplicate_and_special_tokens(self):
        for bad in ([1], [1, 2], [58, 1, 2], [58, 66], [58, 0]):
            tok = Tokenizer()
            encode = tok.encode
            tok.encode = lambda s, **kw: bad if s == ":A" else encode(s, **kw)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                probe.prepare(tok, ":", 10)

    def test_no_key_fields_repeated_ids_or_truncation(self):
        model = tiny_model()
        first = {"id": "x", "prefix": "First:"}
        for bad in [first, {"id": "y", "prefix": "Second:", "answer": "A"},
                    {"id": "y", "prefix": "x" * 513}]:
            with patch.object(model, "forward", side_effect=AssertionError), self.assertRaises(ValueError):
                probe.run_panel(model, Tokenizer(), [first, bad])

    def test_paired_macro_score_and_rejection_of_mismatched_evidence(self):
        rows = [{"id": i, "prefix": i + ":"} for i in ("x", "y", "z")]
        items = probe.run_panel(tiny_model(), Tokenizer(), rows)
        report = {"schema": probe.SCHEMA, "labels": probe.LABELS, "generated_tokens": 0, "items": items}
        keys = [{"id": i, "prefix_sha256": probe.sha((i + ":").encode()),
                 "family": "one" if i in "xy" else "two", "answer": "A"} for i in "zyx"]
        for item in items:
            for r, value in item["decisions"].items():
                correct = r == "4" or (r == "2" and item["id"] == "x")
                value.update(choice="A" if correct else "B", logits=[int(correct), int(not correct), 0, 0])
        result = probe.score(report, keys)
        self.assertEqual(result["family_accuracy"], {"1": 0, "2": 0.25, "4": 1})
        self.assertEqual(result["delta_pp_vs_R1"], {"2": 25, "4": 100})
        for bad in (keys[:-1], keys + keys[:1], [dict(keys[0], prefix_sha256="wrong"), *keys[1:]]):
            with self.assertRaises(ValueError):
                probe.score(report, bad)
        del items[0]["decisions"]["4"]
        with self.assertRaises(ValueError):
            probe.score(report, keys)

    def test_mislabelled_parent_cannot_be_scored_as_recurrence(self):
        rows = [{"id": "x", "prefix": "Answer:"}]
        items = probe.run_panel(tiny_model(), Tokenizer(), rows)
        report = {"schema": probe.SCHEMA, "labels": probe.LABELS, "generated_tokens": 0, "items": items}
        keys = [{"id": "x", "prefix_sha256": items[0]["prefix_sha256"], "family": "f", "answer": "A"}]
        items[0]["decisions"]["2"] = items[0]["decisions"]["1"]
        with self.assertRaisesRegex(ValueError, "Invalid decision"):
            probe.score(report, keys)
