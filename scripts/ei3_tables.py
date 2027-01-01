"""Render the public EI3 comparison tables from paired counts."""

from collections import defaultdict
from urllib.parse import urlencode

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
        yield track, v["confirm"], v["repeat"]


def view_url(comparison, track):
    params = {"pair": comparison.replace("_vs_", ":"), "split": "all", "track": track}
    return "https://mateocaff.com/notes/ei3.html#" + urlencode(params)


def render(contrasts, results):
    lines = [
        "# EI3 results by track", "",
        "The new scoring rule got 19 more answers right out of 12,428. The score fell on "
        "Confirm and rose on Repeat. I kept the simpler rule.", "",
        "[Study and methods](README.md) · [Paired counts](choices.csv) · "
        "[Offline HTML file](index.html) · [Python checker](../../scripts/check_ei3.py)", "",
        "## Six comparisons", "",
        "Choose a comparison, then a track to open the plot. Try "
        f"[college physics]({view_url('prior_vs_selected', 'mmlu_college_physics')}). "
        "Both rules scored 28 of 68, yet 20 answers changed.", "",
        "Each column shows the change in correct answers. Confirm covers 6,273 questions "
        "and Repeat covers 6,155. All six comparisons use the same two splits from earlier runs.", "",
        "| Change | Confirm | Repeat | Net |", "|---|---:|---:|---:|",
    ]
    sections = []
    for key, (title, first, second) in TITLES.items():
        scores = results[key]
        total = scores["all"]
        anchor = title.lower().replace(" ", "-")
        lines.append(f"| [{first} to {second.lower()}](#{anchor}) | {signed(scores['confirm']['net'])} "
                     f"| {signed(scores['repeat']['net'])} | **{signed(total['net'])}** |")
        tracks = sorted(panels(contrasts[key]), key=lambda r: label(r[0]).casefold())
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
        for track, a, b in tracks:
            name = f"[{label(track)}]({view_url(key, track)})"
            if a * b < 0:
                name = f"**{name}**"
            sections.append(f"| {name} | {signed(a)} | {signed(b)} | {signed(a+b)} |")
        if key != "prior_vs_selected":
            sections.extend(["", "</details>"])
        sections.extend(["", "[Back to the six comparisons](#six-comparisons)"])
    lines.extend([
        "", "Blind review hides EI3’s first answer. The other review shows it. Neither reveals "
        "the correct answer. BBH stands for BIG-Bench Hard. The "
        "[CSV guide](README.md#recount-the-published-results) explains the methods and counts.",
    ])
    return "\n".join(lines + sections) + "\n"
