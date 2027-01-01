"""Render the public EI3 comparison tables from paired counts."""

from collections import defaultdict

# Stable GitHub anchors and explicit direction for each contrast.
TITLES = {
    "prior_vs_selected": ("Scoring rules", "Previous rule", "New rule"),
    "blind_vs_revision": ("Showing the first answer", "Blind review", "Review with the first answer"),
    "direct_vs_revision": ("Review after answering", "One pass", "Review with the first answer"),
    "direct_vs_blind": ("Blind review", "One pass", "Blind review"),
    "direct_vs_rotated": ("Option order", "Original options", "Reordered options"),
    "direct_vs_selected": ("New rule against one answer", "One pass", "New rule"),
}
NAMES = {
    "arc_challenge": "ARC Challenge",
    "bbh_boolean": "BBH / Boolean expressions",
    "bbh_deduct5": "BBH / Logical deduction (5 objects)",
    "bbh_track5": "BBH / Tracking shuffled objects (5 objects)",
    "boolq_1000": "BoolQ",
    "mmlu_pro_stem1000": "MMLU-Pro / STEM",
    "openbookqa": "OpenBookQA",
    "sciq_1000": "SciQ",
}


def label(track):
    if track in NAMES:
        return NAMES[track]
    if not track.startswith("mmlu_"):
        raise ValueError(f"Unknown track {track}")
    words = track.removeprefix("mmlu_").split("_")
    proper = {"us": "US", "european": "European"}
    subject = " ".join(proper.get(w, w) for w in words)
    return "MMLU / " + subject[0].upper() + subject[1:]


def signed(n):
    return f"{n:+d}".replace("-", "−") if n else "0"


def panels(rows):
    net = defaultdict(dict)
    for row in rows:
        track, split = row["track"], row["split"]
        if split in net[track]:
            raise ValueError(f"Duplicate track and split {track} {split}")
        net[track][split] = int(row["gained"]) - int(row["lost"])
    if len(net) != 54 or any(set(x) != {"confirm", "repeat"} for x in net.values()):
        raise ValueError("Expected both splits for every track")
    for track, v in net.items():
        yield label(track), v["confirm"], v["repeat"]


def render(contrasts, results):
    lines = [
        "# EI3 results by track", "",
        "The new rule scored 19 more correct answers overall. The net change was −16 on Confirm and "
        "+35 on Repeat. I kept the previous rule. The two splits come from earlier runs, and "
        "each comparison reuses the same 12,428 questions.", "",
        "[Study and methods](README.md) · [Paired counts](choices.csv) · "
        "[Offline HTML file](index.html) · [Python checker](../../scripts/check_ei3.py)", "",
        "## Six comparisons", "",
        "Select a comparison to see all 54 tracks. Each number shows how many more or fewer "
        "answers EI3 got right after the change. Confirm has 6,273 questions and Repeat has 6,155.", "",
        "In blind review, EI3 sees the question again with its first answer hidden. "
        "In the other review, EI3 can see its first choice. Neither prompt reveals the correct answer.", "",
        "BBH stands for BIG-Bench Hard. The [CSV guide](README.md#recount-the-published-results) "
        "explains the method names and how to count questions per track.", "",
        "| Change | Confirm | Repeat | Net |", "|---|---:|---:|---:|",
    ]
    sections = []
    for key, (title, first, second) in TITLES.items():
        scores = results[key]
        total = scores["all"]
        anchor = title.lower().replace(" ", "-")
        lines.append(f"| [{first} to {second.lower()}](#{anchor}) | {signed(scores['confirm']['net'])} "
                     f"| {signed(scores['repeat']['net'])} | **{signed(total['net'])}** |")
        tracks = sorted(panels(contrasts[key]), key=lambda r: (r[0].casefold(), r[0]))
        flips = sum(a * b < 0 for _, a, b in tracks)
        sections.extend([
            "", f"## {title}", "",
            f"**{first}** ({total['before']:,} correct) to **{second.lower()}** "
            f"({total['after']:,} correct). EI3 corrected {total['gained']:,} mistakes "
            f"and lost {total['lost']:,} correct answers.", "",
            f"Across the two splits, {flips} tracks gained on one and lost on the other. "
            "A bold track name marks each reversal.", "",
        ])
        if key != "prior_vs_selected":
            sections.extend(["<details>", f"<summary>Show all 54 tracks for {title.lower()}</summary>", ""])
        sections.extend(["| Track | Confirm | Repeat | Net |", "|---|---:|---:|---:|"])
        for name, a, b in tracks:
            if a * b < 0:
                name = f"**{name}**"
            sections.append(f"| {name} | {signed(a)} | {signed(b)} | {signed(a+b)} |")
        if key != "prior_vs_selected":
            sections.extend(["", "</details>"])
        sections.extend(["", "[Back to the six comparisons](#six-comparisons)"])
    return "\n".join(lines + sections) + "\n"
