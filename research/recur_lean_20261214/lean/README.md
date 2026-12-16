# Lean source and dataset index

Two collection passes used different units. Do not add the totals across the two passes.

| Snapshot | What it counts | Where to look |
| --- | --- | --- |
| 13 December 2026 | 337 GitHub subject entries from 328 distinct repositories and 11 Hugging Face entries in ten priority domains. A repository may supply disjoint subject subsets. | [Initial totals](priority-initial.csv) · [Revision-level sources](priority-sources.csv) |
| 14 December 2026 | 197 primary dataset releases, including 106 from Hugging Face and 91 from GitHub. They contain 2,972,046 retained records. | [Dataset register](datasets.csv) · [Topic counts](topics.csv) · [Domains](domains.csv) |
| 14 December 2026 | 262,325 of those records belong to the ten priority domains. | [Priority update](priority-update.csv) |
| 14 December 2026 | Four additional training collections contain 5,793,218 examples. Multiple examples may come from the same goal. | [Training sets](training.csv) · [Training by topic](training-topics.csv) |
| 14 December 2026 | 43,108 source files from 213 project selections. These are code files and may contain unfinished work. | [Projects](projects.csv) · [Version counts](versions.csv) |

The primary dataset register has one row per key. Join it to the topic table on that key. The 4,779 topic rows describe 3,397 distinct domain and subdomain pairs across 25 domains. One release can contribute to several subjects. A release’s headline domain is not an allocation of every item to that field. For a subject total, sum the topic counts or use the domain table.

The primary version breakdown includes one early tag 0.1 release, one Lean 2 release, one Lean 3 release, 192 Lean 4 releases and two early or unconfirmed releases. The [seven historical snapshots](history.csv) document repository and test-suite coverage. Early repository names and current version labels do not always match. Do not treat compiler regression tests as proof corpora.

**Limits.** The inventory is a search snapshot. Hash comparisons remove many duplicates, but cannot detect every equivalent proposition or prove independence across splits. Seven earlier groups could not be fully compared. Counts of examples, files, theorem attempts and distinct goals answer different questions. Existing assignment labels, licensing restrictions and evaluation-only designations still apply. Placeholder flags are screening signals. An unflagged item still needs elaboration and proof checks.
