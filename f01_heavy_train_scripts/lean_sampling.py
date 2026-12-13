"""Paired Lean evaluation for flat models and all recurrent depths.

Use the same token selection code on both arms' forward logits. The public
model generation APIs and their checkpoint-specific defaults stay untouched.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import struct
from typing import Any

import torch

BATCH_SIZE = 64
SEED = 2026
TEMPERATURE = 0.7
TOP_P = 0.95
FAMILY = "lean-eval-v1"


def policy(k: int, batch_size: int, max_input: int, max_new: int, seed: int) -> dict:
    if min(k, batch_size, max_input, max_new) < 1:
        raise ValueError("Candidate count, batch size and token limits must be positive")
    return {
        "family": FAMILY, "k": k, "greedy_slots": 1, "batch_size": batch_size,
        "max_input_tokens": max_input, "max_new_tokens": max_new, "seed": seed,
        "temperature": TEMPERATURE, "top_p": TOP_P, "top_k": 0,
        "seed_derivation": "sha256-lp32be-utf8-first64-v1",
        "rng": "shake256-u24be-v1",
    }


def draw_seed(seed: int, target_id: str, slot: int) -> bytes:
    """Appendix A uses 1-based slots. Slot one is greedy and consumes no random numbers."""
    h = hashlib.sha256()
    for value in (str(seed), target_id, str(slot), FAMILY):
        field = value.encode("utf-8")
        h.update(struct.pack(">I", len(field)))
        h.update(field)
    return h.digest()[:8]


def uniform_draws(seed: int, keys: list[tuple[str, int]], steps: int, device):
    """One independent stream per target and slot, generated once before decoding."""
    rows = []
    for target_id, slot in keys:
        stream = hashlib.shake_256(draw_seed(seed, target_id, slot)).digest(steps * 4)
        # The high 24 bits give exactly representable FP32 values in [0, 1).
        rows.append([(v >> 8) / 2**24 for (v,) in struct.iter_unpack(">I", stream)])
    return torch.tensor(rows, dtype=torch.float32, device=device)


def sample_tokens(logits, draws):
    """Inverse-CDF sampling over the smallest top-p prefix, breaking ties by token ID."""
    ranked = logits.float().sort(dim=-1, descending=True, stable=True)
    cdf = (ranked.values / TEMPERATURE).softmax(dim=-1).cumsum(dim=-1)
    last = torch.searchsorted(cdf, torch.full_like(draws, TOP_P)).clamp_max(cdf.shape[1] - 1)
    thresholds = draws * cdf.gather(1, last)
    ranks = torch.searchsorted(cdf, thresholds, right=True).minimum(last)
    return ranked.indices.gather(1, ranks).squeeze(1)


def decode_batch(model, ids, mask, *, depth, max_new_tokens, eos_id, pad_id, draws):
    """Decode left-padded inputs through the native or depth-indexed KV cache."""
    kwargs = {} if depth is None else {"R": depth}
    positions = (mask.long().cumsum(-1) - 1).masked_fill(mask == 0, 0)
    finished = torch.zeros_like(ids[:, 0], dtype=torch.bool)
    cache = None
    tokens = []
    with torch.no_grad():
        for step in range(max_new_tokens):
            out = model(input_ids=ids, attention_mask=mask, position_ids=positions, cache=cache,
                        use_cache=True, return_dict=True, logits_to_keep=1, **kwargs)
            cache = out.cache
            logits = out.logits[:, -1, :]
            token = logits.argmax(dim=-1) if draws is None else sample_tokens(logits, draws[:, step:step + 1])
            token = token.masked_fill(finished, pad_id)
            tokens.append(token)
            mask = torch.cat((mask, (~finished).long().unsqueeze(1)), dim=1)
            finished = finished | (token == eos_id)
            if bool(finished.all()):
                break
            ids = token.unsqueeze(1)
            positions = positions[:, -1:] + 1
    return torch.stack(tokens, dim=1)


def generate_candidates(model, tok, prompts, target_ids, config, device, *, depth=None, on_tokens=None):
    """One greedy answer followed by ordered draws. Optionally observe tokens through first EOS."""
    if len(prompts) != len(target_ids) or len(set(target_ids)) != len(target_ids):
        raise ValueError("Each Lean prompt needs one unique target ID")
    if any(not isinstance(t, str) or not t for t in target_ids):
        raise ValueError("Lean target IDs must be nonempty strings")
    output = [[] for _ in prompts]
    k, size = config["k"], config["batch_size"]
    for slots in (range(1, 2), range(2, k + 1)):
        jobs = [(i, slot) for i in range(len(prompts)) for slot in slots]
        for start in range(0, len(jobs), size):
            batch = jobs[start:start + size]
            enc = tok([prompts[i] for i, _ in batch], return_tensors="pt", padding=True,
                      truncation=True, max_length=config["max_input_tokens"]).to(device)
            draws = None
            if slots.start > 1:
                keys = [(target_ids[i], slot) for i, slot in batch]
                draws = uniform_draws(config["seed"], keys, config["max_new_tokens"], device)
            generated = decode_batch(
                model, enc["input_ids"], enc["attention_mask"], depth=depth, draws=draws,
                max_new_tokens=config["max_new_tokens"], eos_id=tok.eos_token_id, pad_id=tok.pad_token_id,
            ).tolist()
            for row, (i, slot) in enumerate(batch):
                ids = generated[row]
                end = ids.index(tok.eos_token_id) if tok.eos_token_id in ids else len(ids)
                if on_tokens is not None:
                    on_tokens(target_ids[i], slot, ids[:end + 1])
                output[i].append(clean_lean_proof(tok.decode(ids[:end], skip_special_tokens=False)))
    return output


def build_prompt(target: dict) -> str:
    return (
        f"-- Lean 4.34.1 Theorem Proving | Module: {target['source_module']}\n"
        f"import Mathlib\n\n"
        f"theorem {target['theorem_name']} : {target['target_type_str']} := by\n"
    )


def generate_panel(model, tok, targets, config, device, *, depth=None):
    return generate_candidates(
        model, tok, [build_prompt(t) for t in targets], [t["target_id"] for t in targets],
        config, device, depth=depth,
    )


def clean_lean_proof(raw_text: str) -> str:
    if "<|endoftext|>" in raw_text:
        raw_text = raw_text.split("<|endoftext|>", 1)[0]
    lines = raw_text.splitlines()
    kept = []
    top_re = re.compile(
        r"^(?:@\[|theorem|lemma|def|abbrev|structure|class|inductive|instance|example|axiom|namespace|end\b|section|import\b|#)"
    )
    for ln in lines:
        if kept and ln and not ln[0].isspace() and top_re.match(ln):
            break
        kept.append(ln)
    body = "\n".join(kept).rstrip()
    indented = []
    for ln in body.splitlines():
        if not ln.strip():
            continue
        indented.append(ln if ln[0].isspace() else "  " + ln)
    return "\n".join(indented)


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def generation_signature(model_dir: str, inputs: Any, settings: dict, driver: str) -> dict:
    """Bind cached predictions to the local weights, tokenizer, ordered inputs and decoding policy."""
    root = pathlib.Path(model_dir)
    weights = sorted([*root.glob("*.safetensors"), *root.glob("pytorch_model*.bin")])
    config = ("config.json", "generation_config.json", "tokenizer.json", "tokenizer_config.json",
              "tokenizer.model", "vocab.json", "merges.txt", "special_tokens_map.json", "added_tokens.json")
    return {
        "weights": {p.name: sha256_file(p) for p in weights},
        "config": {name: sha256_file(root / name) for name in config if (root / name).is_file()},
        "inputs_sha256": hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest(),
        "generator_sha256": sha256_file(pathlib.Path(driver)),
        "sampler_sha256": sha256_file(pathlib.Path(__file__)),
        "settings": settings,
    }


def check_cached_dump(meta_path: pathlib.Path, signature: dict, outputs: dict) -> bool:
    """Skip only a complete, identical run. Preserve mismatched artifacts for inspection."""
    if not meta_path.exists() and not any(p.exists() for p in outputs.values()):
        return False
    if meta_path.is_file() and signature["weights"]:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        dumps = meta.get("dumps", {})
        if meta.get("generation") == signature and dumps.keys() == outputs.keys() and all(
            path.is_file() and dumps[name].get("jsonl_path") == str(path)
            and dumps[name].get("sha256") == sha256_file(path)
            and (name not in ("minif2f_v2s_test", "proofnet_verified")
                 or dumps[name].get("sampling_policy") == signature["settings"]["sampling_policy"])
            for name, path in outputs.items()
        ):
            return True
    raise FileExistsError(f"Cannot verify existing dump for {meta_path}. Use a new label or output directory.")


def wrapper_settings(checkpoint: pathlib.Path, depth: int, driver: str) -> dict:
    return {
        "R": depth,
        "architecture_sha256": sha256_file(pathlib.Path(driver).with_name("architecture.py")),
        "wrapper_meta_sha256": sha256_file(checkpoint / "f02_wrapper_meta.json"),
        "wrapper_state_sha256": sha256_file(checkpoint / "f02_wrapper_state.pt"),
    }


def check_panel_cache(receipt: pathlib.Path, output: pathlib.Path, signature: dict) -> bool:
    """An old pre-parity dump must never be treated as a matched evaluation."""
    if not receipt.exists() and not output.exists():
        return False
    if receipt.is_file() and output.is_file() and signature["weights"]:
        meta = json.loads(receipt.read_text(encoding="utf-8"))
        if (meta.get("generation") == signature
                and meta.get("sampling_policy") == signature["settings"]["sampling_policy"]
                and meta.get("candidates_jsonl") == str(output)
                and meta.get("candidates_jsonl_sha256") == sha256_file(output)):
            return True
    raise FileExistsError(f"Unverified or mismatched Lean dump {output}. Use a fresh label or output directory.")
