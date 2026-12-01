"""Summarize reference-resolution stage judged results with Wilson 95% confidence intervals.

Reads every results/*_judged.json produced by judge_referents.py and prints a
table of referent accuracy and the strict all-three rate, each with an
interval. Intervals matter here because the holdout is 66 items: a point
estimate alone invites a reviewer to over-read a 4-point difference between
epochs.

Usage:  python results/summarize.py
"""

import glob
import json
import math
import os

Z = 1.96  # 95%


def wilson(k: int, n: int, z: float = Z) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    halfwidth = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - halfwidth), min(1.0, centre + halfwidth))


# Training-set size per run, for the dose-response curve. The 90-pair pilot
# (2026-09-07, Phi-3-mini-128k) is recorded in the source repo's README but
# produced no judged file: every checkpoint collapsed into degenerate
# repetition or unrelated prose, so there is nothing to score here.
TRAIN_PAIRS = {
    "refstage_baseline": 0,
    "refstage_round1_epoch1": 402,
    "refstage_round1_epoch2": 402,
    "refstage_round1_epoch3": 402,
    "refstage_round2_epoch1": 529,
    "refstage_round2_epoch2": 529,
    "refstage_round2_epoch3": 529,
}


def label(path: str) -> str:
    stem = os.path.basename(path).replace("_judged.json", "")
    return stem.replace("_holdout", "")


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    paths = sorted(glob.glob(os.path.join(here, "*_judged.json")))
    if not paths:
        print("No *_judged.json files found in results/.")
        return

    header = f"{'run':34} {'pairs':>6} {'n':>4} {'referent acc':>22} {'all-three':>22}"
    print(header)
    print("-" * len(header))
    for path in paths:
        d = json.load(open(path))
        name = label(path)
        n = d["n_examples"]
        ref, all3 = d["n_referent_correct"], d["n_all_three"]
        lo_r, hi_r = wilson(ref, n)
        lo_a, hi_a = wilson(all3, n)
        pairs = TRAIN_PAIRS.get(name, "?")
        print(
            f"{name:34} {str(pairs):>6} {n:4d} "
            f"{ref/n:6.3f} [{lo_r:.2f},{hi_r:.2f}]  "
            f"{all3/n:6.3f} [{lo_a:.2f},{hi_a:.2f}]"
        )
    print()
    print(f"judge: {d.get('model', 'unknown')}  "
          "rubric: referent_correct / sane / concise")


if __name__ == "__main__":
    main()
