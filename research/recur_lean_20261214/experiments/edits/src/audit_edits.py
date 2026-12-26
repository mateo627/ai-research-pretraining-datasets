"""Recompute the published decision and inverse results using only Python 3.10+."""
import csv
import hashlib
import itertools
import json
import math
import struct
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def table(d, name):
    with (d / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def metadata(d, name):
    return json.loads((d / (name + ".json")).read_bytes())


def sha(b):
    return hashlib.sha256(b).hexdigest()


def run_id(q):
    return "-".join(q[a] for a in ("policy", "view", "arm", "seed"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def compare(row, **expected):
    for k, expected_value in expected.items():
        actual = float(row[k])
        require(math.isclose(actual, expected_value, rel_tol=1e-9, abs_tol=1e-10),
                (k, actual, expected_value))


def exact_intervals(families):
    # Independent exact distribution for eight draws with replacement.
    pmf = Counter({0: 1})
    for _ in families:
        shifted = Counter()
        for k, frequency in pmf.items():
            for x in families:
                shifted[k+x] += frequency
        pmf = shifted
    mass = sum(pmf.values())
    require(mass == 8**8, "resamples")

    def percentile(p):
        at = 0
        for k, wt in sorted(pmf.items()):
            at += wt
            if at / mass >= p:
                return k / 384

    signs = itertools.product([-1, 1], repeat=8)
    threshold = abs(sum(families))
    tails = sum(abs(sum(a*b for a, b in zip(direction, families))) >= threshold for direction in signs)
    return percentile(0.025), percentile(0.975), tails/256


def validate(d=None):
    d = ROOT / "results" if d is None else Path(d)
    meta = metadata(d, "summary")
    variants = meta["conditions"]
    states = table(d, "states")
    require(len(states) == 128 and len({r["case"] for r in states}) == 128, "128 cases")
    require([int(r["index"]) for r in states] == list(range(128)), "join order")
    require(len(variants) == 8 and len(set(variants)) == 8, "conditions")
    labels = [int(r["winner"]) for r in states]
    families = defaultdict(list)
    pairs = defaultdict(list)
    groups = {"all": list(range(128)), "hypothesis": [], "order": []}
    for i, s in enumerate(states):
        families[s["family"]].append(i)
        pairs[s["pair"]].append(i)
        groups[s["edit"]].append(i)
    require(len(families) == 8 and all(len(ii) == 16 for ii in families.values()), "families")
    require(len(pairs) == 64 and all(len(ii) == 2 and sum(labels[i] for i in ii) == 1
                                     for ii in pairs.values()), "balanced pairs")
    require(all(len({states[i]["edit"] for i in ii}) == 1 for ii in pairs.values()), "pair stratum")
    recipe = table(d, "runs")
    runs = {run_id(r): r for r in recipe}
    require(len(runs) == len(recipe) == 248, "run IDs")
    orders = defaultdict(set)
    frozen = 0
    for q in recipe:
        if q["policy"] == "frozen":
            frozen += 1
            require(not q["batch_order_sha256"], "frozen stream")
        else:
            orders[q["seed"]].add(q["batch_order_sha256"])
    require(frozen == 24 and len(orders) == 8 and all(len(z) == 1 for z in orders.values()),
            "paired minibatch order")
    stats = {"decisions": table(d, "by_seed"), "inverse": table(d, "inverse_by_seed")}
    lookup = {(run_id(r), r["variant"], r["edit"]): r for block in stats.values() for r in block}
    require(len(lookup) == 248*8*3, "results per stratum")
    by_family = {(run_id(r), r["variant"], r["family"]): r for r in table(d, "by_family")}
    require(len(by_family) == (248-32)*8*8, "results per family")
    population = {}
    origin = {}
    h = {k: hashlib.sha256() for k in runs}
    variant_order = {k: [] for k in runs}
    accept = Counter()
    per_seed = {}
    primary = defaultdict(int)
    with (d / "scores.csv").open("r", encoding="ascii", newline="") as src:
        scores = csv.reader(src)
        expect = ["run", "variant"] + [f"s{i:03d}_a{a}" for i in range(128) for a in (0, 1)]
        require(next(scores) == expect, "score columns")
        for k, v, *vals in scores:
            rec = runs[k]
            variant_order[k].append(v)
            z = list(map(float, vals))
            require(len(z) == 256 and all(map(math.isfinite, z)), "score row")
            h[k].update(struct.pack("<256d", *z))
            pairscores = list(zip(z[::2], z[1::2]))
            if rec["arm"] == "inverse":
                for tag, indices in groups.items():
                    oks = [(pairscores[i][0] <= 0, pairscores[i][1] > 0) for i in indices]
                    compare(lookup[k, v, tag], transitions=len(indices)*2,
                            accuracy=sum(sum(r) for r in oks)/(2*len(indices)),
                            both=sum(all(r) for r in oks)/len(indices))
                continue
            reverse = int(v in {"reverse", "joint_reverse"})
            gold = [label ^ reverse for label in labels]
            pred = [int(b > a) for a, b in pairscores]
            hit = [x == y for x, y in zip(pred, gold)]
            margin = [(b-a) * (2*y-1) for (a, b), y in zip(pairscores, gold)]
            confidence = [1 / (1 + math.exp(-abs(x))) for x in margin]
            losses = [max(0, -x) + math.log1p(math.exp(-abs(x))) for x in margin]
            brier = [(1-c if x >= 0 else c)**2 for x, c in zip(margin, confidence)]
            if v == "original":
                origin[k] = hit
            previous = origin[k]
            for tag, indices in groups.items():
                n = len(indices)
                groupset = set(indices)
                eligible = [ii for ii in pairs.values() if set(ii) <= groupset]
                require(len(eligible)*2 == n, "pair accounting")
                gain = sum(hit[i] and not previous[i] for i in indices)
                loss = sum(previous[i] and not hit[i] for i in indices)
                correct = sum(hit[i] for i in indices)
                both = [(all(hit[i] for i in ii), all(previous[i] for i in ii)) for ii in eligible]
                compare(lookup[k, v, tag], states=n, correct=correct, accuracy=correct/n,
                        pairs=len(eligible), both=sum(a for a,b in both)/len(both),
                        pair_gain=sum(a and not b for a,b in both)/len(both),
                        pair_loss=sum(b and not a for a,b in both)/len(both),
                        flips=gain+loss, flip_rate=(gain+loss)/n, gains=gain, losses=loss,
                        wrong_both=n-correct-loss, near_ties=sum(abs(margin[i]) < 1e-5 for i in indices),
                        nll=math.fsum(losses[i] for i in indices)/n,
                        brier=math.fsum(brier[i] for i in indices)/n,
                        confidence=math.fsum(confidence[i] for i in indices)/n)
            f_rate = {}
            for name, ii in families.items():
                num = sum(hit[i] for i in ii)
                f_rate[name] = num/16
                compare(by_family[k, v, name], accuracy=num/16,
                        gains=sum(hit[i] and not previous[i] for i in ii),
                        losses=sum(previous[i] and not hit[i] for i in ii))
            population[k, v] = f_rate
            if k.startswith("frozen-raw-predict-") and v == "joint":
                per_seed[rec["seed"]] = sum(hit)-sum(previous)
                for i, s in enumerate(states):
                    primary[s["family"]] += hit[i]-previous[i]
                for name in ("correct", "gains", "losses", "flips"):
                    accept[name] += int(lookup[k, v, "all"][name])
                accept["before"] += sum(previous)
    for k, rec in runs.items():
        require(h[k].hexdigest() == rec["scores_sha256"], ("score hash", k))
        require(variant_order[k] == variants, ("order", k))
    for r in table(d, "contrast_families"):
        a, b = r["contrast"].split(" minus ")
        view, arm, name = r["view"], r["arm"], r["family"]
        def group(which):
            policy, variant = ("frozen", which) if which in ("joint", "original") else (which, "joint")
            values = [population[k, variant][name] for k, row in runs.items()
                      if row["policy"] == policy and row["arm"] == arm and row["view"] == view]
            require(len(values) == (3 if policy == "frozen" else 8), "contrast seeds")
            return sum(values)/len(values)
        low, high = group(b), group(a)
        compare(r, start=low, end=high, delta=high-low)
    lower, upper, p = exact_intervals(list(primary.values()))
    compare(meta["primary"], start=accept["before"]/384, end=accept["correct"]/384,
            mean=sum(per_seed.values())/384, family_sign_sensitivity=p)
    require(all(primary[k]/48 == v or abs(primary[k]/48 - v) < 1e-14
                for k, v in meta["primary"]["family_deltas"].items()), "primary families")
    report = dict(scores=len(runs)*8*256, paired_order_digests=len(orders),
                  fits=len(runs)-frozen, frozen=frozen, counts=dict(accept),
                  net_correct_by_seed=per_seed, net_correct_by_family=dict(primary),
                  family_percentiles_exact=[lower, upper], exact_sign_sensitivity=p)
    print(json.dumps(report, sort_keys=True))
    return report


if __name__ == "__main__":
    validate()
