"""CPU-only tests for the paired Lean benchmark sampler. No pretrained weights required."""
import unittest
from types import SimpleNamespace

import torch
from transformers import BatchEncoding

from f01_heavy_train_scripts import lean_sampling as sampling
from f02_recurrent import F02RecurrentConfig, F02RecurrentQwen2ForCausalLM
from f02_recurrent.tests.test_p1_parity import make_tiny_qwen2


class Tokenizer:
    """Expose raw token IDs as text, with left padding and an explicit stop token."""

    eos_token_id = 1
    pad_token_id = 0

    def __call__(self, prompts, **kwargs):
        size = max(map(len, prompts))
        ids = torch.tensor([[0] * (size - len(p)) + list(p) for p in prompts])
        return BatchEncoding({"input_ids": ids, "attention_mask": ids.ne(0).long()})

    def decode(self, ids, **kwargs):
        return " ".join(map(str, ids))


class PairedSamplingTests(unittest.TestCase):
    def test_nucleus_uses_full_vocabulary_and_includes_crossing_token(self):
        # Stable ties put 0..94 in a uniform 95% nucleus. Rank 94 must remain reachable.
        logits = torch.zeros((2, 100))
        draws = torch.tensor([[0.0], [0.999]])
        self.assertEqual(sampling.sample_tokens(logits, draws).tolist(), [0, 94])
        logits = torch.tensor([[0.6, 0.34, 0.06]]).log() * 0.7
        self.assertEqual(sampling.sample_tokens(logits, draws[1:]).item(), 2)

    def test_reordering_and_rebatching_preserve_random_draws(self):
        keys = [("a", 2), ("b", 2), ("a", 3)]
        before = torch.random.get_rng_state()
        draws = sampling.uniform_draws(2026, keys, 8, "cpu")
        reverse = sampling.uniform_draws(2026, keys[::-1], 8, "cpu")
        single = sampling.uniform_draws(2026, [keys[0]], 4, "cpu")
        self.assertTrue(torch.equal(draws, reverse.flip(0)))
        self.assertTrue(torch.equal(draws[:1, :4], single))
        self.assertFalse(torch.equal(draws[0], draws[2]))
        self.assertFalse(torch.equal(draws[0], draws[1]))
        self.assertFalse(torch.equal(draws, sampling.uniform_draws(17, keys, 8, "cpu")))
        self.assertTrue(torch.equal(before, torch.random.get_rng_state()))

    def test_candidate_order_and_greedy_prefix_with_unequal_batches(self):
        parent = make_tiny_qwen2(17)
        wrapper = F02RecurrentQwen2ForCausalLM(
            parent, F02RecurrentConfig(core_start=1, core_end=3, enabled_depths=(1, 2, 4))
        ).eval()
        prompts, targets = [[5, 7], [11, 13, 17, 19]], ["a", "b"]
        tok = Tokenizer()
        flat = sampling.generate_candidates(
            parent, tok, prompts, targets, sampling.policy(4, 4, 16, 8, 2026), "cpu")
        loop = sampling.generate_candidates(
            wrapper, tok, prompts[::-1], targets[::-1], sampling.policy(4, 1, 16, 8, 2026), "cpu", depth=1)
        self.assertEqual(flat, loop[::-1])
        self.assertEqual([len(row) for row in flat], [4, 4])
        self.assertNotEqual(flat[0][1], flat[0][2])
        greedy = sampling.generate_candidates(
            parent, tok, prompts, targets, sampling.policy(1, 2, 16, 8, 17), "cpu")
        self.assertEqual(greedy, [row[:1] for row in flat])

    def test_eos_stops_only_the_finished_row_and_cleans_up_padding(self):
        steps = iter(([1, 5], [7, 1]))

        def model(**kwargs):
            logits = torch.nn.functional.one_hot(torch.tensor(next(steps)), num_classes=8).float()
            return SimpleNamespace(logits=logits.unsqueeze(1), cache=None)

        output = sampling.generate_candidates(
            model, Tokenizer(), [[2], [3]], ["a", "b"], sampling.policy(1, 2, 16, 8, 17), "cpu")
        self.assertEqual(output, [[""], ["  5"]])

    def test_tiny_qwen_parent_and_bypass_have_identical_token_ids(self):
        parent = make_tiny_qwen2(17)
        parent.generation_config.top_k = 1  # Generation defaults must not leak into either arm.
        wrapper = F02RecurrentQwen2ForCausalLM(
            parent, F02RecurrentConfig(core_start=1, core_end=3, enabled_depths=(1, 2, 4))
        ).eval()
        ids = torch.tensor([[0, 0, 5, 7], [11, 13, 17, 19]])
        mask = ids.ne(0).long()
        for seed in (17, 2026):
            for sample in (False, True):
                draws = sampling.uniform_draws(seed, [("a", 2), ("b", 2)], 8, "cpu") if sample else None
                with self.subTest(seed=seed, sample=sample):
                    def decode(model, depth, draws=draws):
                        return sampling.decode_batch(model, ids, mask, depth=depth, max_new_tokens=8,
                                                     eos_id=1, pad_id=0, draws=draws)

                    flat = decode(parent, None)
                    self.assertTrue(torch.equal(flat, decode(wrapper, 1)))
                    self.assertEqual(flat.shape[0], 2)
                    self.assertGreater(flat.shape[1], 0)
                    for depth in (2, 4):
                        self.assertTrue(torch.equal(decode(wrapper, depth), decode(wrapper, depth)))
