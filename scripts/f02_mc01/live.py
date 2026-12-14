"""Local-only adapter for trusted miniF2F-v2s rows, Loop-EI3 and the F02 Lean verifier."""
from __future__ import annotations

from dataclasses import asdict
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import time

from .experiment import proof_input, work


def statement(source):
    """Convert named declaration binders into an explicit proposition plus introductions."""
    match = re.fullmatch(r"(?:theorem|lemma)\s+[\w'.]+\s*(.*)", source.strip(), re.S)
    if not match:
        raise ValueError("Expected a named theorem or lemma")
    suffix = match[1]
    binders, names = [], []
    pairs = {"(": ")", "{": "}", "[": "]", "⦃": "⦄"}
    while suffix and suffix[0] in pairs:
        stack = []
        for i, ch in enumerate(suffix):
            if ch in pairs:
                stack.append(pairs[ch])
            elif ch in pairs.values() and (not stack or stack.pop() != ch):
                raise ValueError("Unbalanced Lean binder")
            if not stack:
                break
        if stack:
            raise ValueError("Incomplete Lean binder")
        binder, suffix = suffix[:i+1], suffix[i+1:].strip()
        binders.append(binder)
        left, colon, _ = binder[1:-1].partition(":")
        if binder.startswith("[") and not colon:
            names.append("_")
        elif colon and re.fullmatch(r"[\w'\s]+", left) and left.strip():
            names.extend(left.split())
        else:
            raise ValueError(f"Unsupported binder {binder}")
    if not suffix.startswith(":") or not suffix[1:].strip():
        raise ValueError("Missing proposition")
    prop = suffix[1:].strip()
    if binders:
        prop = "∀ " + " ".join(binders) + ", " + prop
    return prop, ("intro " + " ".join(names) + "\n" if names else "")


def load_panel(path, limit, calibration_size):
    dev, test = [], []
    seen = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        split = row["split"]
        if split not in ("test", "valid", "validation", "dev", "val"):
            continue
        name = row["name"]
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError("Need distinct theorem IDs across calibration and test")
        seen.add(name)
        header = (row.get("header") or "import Mathlib").strip()
        decl = re.sub(r"\bsorry\s*$", "", row["formal_statement"].strip()).strip()
        decl = re.sub(r"\s*:=\s*(?:by)?\s*$", "", decl).rstrip()
        prop, intro = statement(decl)
        preamble = "\n".join(l for l in header.splitlines()
                            if l.strip() not in ("import Mathlib", "import Lean"))
        target = dict(id=name, prompt=f"{header}\n\n{decl} := by\n", prop=prop,
                      intro=intro, preamble=preamble)
        (test if split == "test" else dev).append(target)
    if len(dev) < calibration_size or not test or (limit and len(test) < limit):
        raise ValueError("Need enough calibration and test cases in the local JSONL")
    dev = dev[:calibration_size]
    if {t["prop"] for t in dev} & {t["prop"] for t in test}:
        raise ValueError("Calibration/test proposition overlap")
    return dev, test[:limit]


def verifier_options(binary, root):
    from f02_recurrent.evaluator.manifest import (
        PINNED_RUNTIME_HASHES, build_offline_lean_path, sha256_file,
    )
    binary, root = binary.resolve(strict=True), root.resolve(strict=True)
    paths = {"lean_bin": binary, "libleanshared": binary.parents[1]/"lib/lean/libleanshared.so",
             "mathlib_root_olean": root/".lake/packages/mathlib/.lake/build/lib/lean/Mathlib.olean",
             "mathlib_tuple_basic_olean":
                 root/".lake/packages/mathlib/.lake/build/lib/lean/Mathlib/Data/Fin/Tuple/Basic.olean"}
    pins = {}
    for name, path in paths.items():
        pins[name] = sha256_file(path)
        if pins[name] != PINNED_RUNTIME_HASHES[name][1]:
            raise ValueError(f"F02 pinned runtime mismatch for {name}")
    lp = build_offline_lean_path(str(root))
    env = sha256(json.dumps([lp, pins], sort_keys=True).encode()).hexdigest()
    return dict(lean_bin=str(binary), lean_path=lp, env_sha256=env), pins


def replay(verify, options, item, body):
    # Empty model output must stay empty even if the declaration has binders.
    raw = proof_input(item["intro"], body)
    verdict, reason, matched, evidence = verify(item["prop"], item["prop"], raw,
                                               extra_preamble=item["preamble"], **options)
    if verdict == "INFRA_ERROR" or any(x.status == "INFRA_ERROR" for x in evidence):
        raise RuntimeError(f"Lean infrastructure failure: {reason}")
    if (verdict == "ACCEPTED") != matched:
        raise RuntimeError("Inconsistent Lean verdict")
    receipts = [{k:v for k,v in asdict(x).items() if k not in ("stdout_text", "stderr_text")}
                for x in evidence]
    return verdict, reason, receipts


class Live:
    def __init__(self, args):
        if os.name != "posix":
            raise RuntimeError("Use Linux or WSL2 for the F02 verifier")
        import resource
        import torch
        import transformers
        from f01_heavy_train_scripts import lean_sampling
        from f02_recurrent import load_f02_checkpoint
        from f02_recurrent.evaluator.lean_verifier import verify_double_fresh_replay

        if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
            raise RuntimeError("Live runs require a BF16 CUDA GPU")
        self.torch, self.sampling, self.resource = torch, lean_sampling, resource
        self.verify = verify_double_fresh_replay
        self.options, pins = verifier_options(args.lean_bin, args.lean_root)
        for prop, intro, body in (("True", "", "trivial"), ("∀ (n : Nat), n = n", "intro n\n", "rfl")):
            probe = dict(prop=prop, intro=intro, preamble="")
            if replay(self.verify, self.options, probe, body)[0] != "ACCEPTED":
                raise RuntimeError("Lean positive preflight failed")
        if replay(self.verify, self.options, dict(prop="False", intro="", preamble=""),
                  "exact True.intro")[0] == "ACCEPTED":
            raise RuntimeError("Lean negative preflight failed")

        parent, ckpt = args.parent_dir.resolve(strict=True), args.f02_ckpt_dir.resolve(strict=True)
        self.tok = transformers.AutoTokenizer.from_pretrained(parent, local_files_only=True)
        if self.tok.eos_token_id is None:
            raise ValueError("Missing EOS")
        if self.tok.pad_token_id is None:
            self.tok.pad_token = self.tok.eos_token
        base = transformers.AutoModelForCausalLM.from_pretrained(
            parent, dtype=torch.bfloat16, attn_implementation="sdpa", local_files_only=True)
        base.requires_grad_(False).eval()
        self.net = load_f02_checkpoint(base, str(ckpt)).to("cuda").eval()
        rec, cfg = self.net.rec_config, self.net.config
        if (rec.arm != "infiloop_channel" or rec.adapter_on_first_visit or not rec.use_lora_adapters
                or rec.lora_rank != 32 or (rec.core_start, rec.core_end) != (12, 16)
                or not {2,4}.issubset(rec.enabled_depths) or cfg.num_hidden_layers != 28
                or cfg.hidden_size != 1536 or cfg.model_type != "qwen2"):
            raise ValueError("Expected Loop-EI3 configuration with a rank-32 repeat adapter")
        self.shape = dict(hidden=cfg.hidden_size, ff=cfg.intermediate_size, vocab=cfg.vocab_size,
                          kv=cfg.num_key_value_heads * (cfg.hidden_size//cfg.num_attention_heads))
        self.seed = args.seed
        self.max_new = args.max_new
        self.info = dict(
            versions=dict(torch=str(torch.__version__), transformers=transformers.__version__,
                          cuda=torch.version.cuda, device=torch.cuda.get_device_name()),
            pins=pins, env=self.options["env_sha256"], shape=self.shape,
            signature=lean_sampling.generation_signature(
                str(parent), lean_sampling.sha256_file(args.panel),
                lean_sampling.policy(args.maximum, 1, 1024, args.max_new, args.seed), __file__),
            checkpoint={n:lean_sampling.sha256_file(ckpt/n)
                        for n in ("f02_wrapper_meta.json", "f02_wrapper_state.pt")},
        )

    def cpu_ms(self):
        u = self.resource.getrusage(self.resource.RUSAGE_CHILDREN)
        return 1000*(u.ru_utime+u.ru_stime)

    def attempt(self, item, depth, index, previous):
        cuda, sampler = self.torch.cuda, self.sampling
        cuda.synchronize()
        cuda.reset_peak_memory_stats()
        begin, end = cuda.Event(enable_timing=True), cuda.Event(enable_timing=True)
        t0 = time.perf_counter()
        enc = self.tok([item["prompt"]], return_tensors="pt").to("cuda")
        prompt = int(enc.input_ids.shape[1])
        if prompt > 1024:
            raise ValueError(f"Prompt exceeds 1024 tokens: {item['id']}")
        begin.record()
        draws = None if index == 1 else sampler.uniform_draws(
            self.seed, [(item["id"], index)], self.max_new, "cuda")
        seq = sampler.decode_batch(self.net, enc.input_ids, enc.attention_mask, depth=depth,
                                   max_new_tokens=self.max_new, eos_id=self.tok.eos_token_id,
                                   pad_id=self.tok.pad_token_id, draws=draws)
        end.record()
        end.synchronize()
        gpu = begin.elapsed_time(end)
        ids = seq[0].tolist()
        body = sampler.clean_lean_proof(self.tok.decode(ids, skip_special_tokens=False))
        peak = cuda.max_memory_allocated()
        cpu = self.cpu_ms()
        if body in previous:
            status, reason, receipts = "DUPLICATE", "already checked", []
        else:
            status, reason, receipts = replay(self.verify, self.options, item, body)
        lean_cpu = self.cpu_ms()-cpu
        wall = (time.perf_counter()-t0)*1000
        return dict(attempt=index, depth=depth, body=body, status=status, reason=reason,
                    verified=status == "ACCEPTED", receipts=receipts,
                    checks=sum(int(x["executed"]) for x in receipts), peak_bytes=peak,
                    gpu_ms=gpu, lean_cpu_ms=lean_cpu, wall_ms=wall, prompt=prompt, generated=len(ids),
                    flops_est=work(self.shape, depth, prompt, len(ids)))
