"""Do two systems fail on the SAME items?

This is the question that decides whether a verifier is worth building. A gate
only helps if its errors are independent of the generator's: a checker that is
wrong exactly where the generator is wrong passes everything that matters and
adds cost for nothing.

Three things measured here, on judged files that share a holdout:

  1. Pairwise overlap of wrong-referent items against chance, with a
     hypergeometric tail probability. Ratio ~1.0 = independent; >1 = a shared
     error core.
  2. The core itself: items every listed system gets wrong, and whether a
     named reference system (e.g. the untrained base) gets them right.
  3. McNemar on the strict verdict for one pair, which is the paired test for
     "is system A actually better than B on these items" -- the unpaired
     Wilson intervals overlap, so the paired test is the informative one.

An established finding from the fine-tuned checkpoints (see FINDINGS.md): the
checkpoints share an error core at ~1.6x chance, while the untrained base sits
at ~1.0x against all of them. So the correlation is introduced by fine-tuning
on this corpus, not inherited from the base model's pretraining -- which is why
a differently-trained verifier on the same base is not doomed, and why a
verifier trained on the SAME 529 pairs probably is.

Usage:
    python results/error_overlap.py --judged \
        baseline=refstage_baseline_judged.json \
        phi=refstage_round2_epoch1_holdout_judged.json \
        haiku=haiku_judged.json \
        --core phi,haiku --reference baseline --mcnemar phi,haiku
"""

from __future__ import annotations

import argparse
import itertools
import json
from math import comb
from pathlib import Path


def hyper_sf(k: int, K: int, n: int, N: int) -> float:
    """P(overlap >= k) for two subsets of sizes K and n drawn from N."""
    if K == 0 or n == 0:
        return 1.0
    hi = min(K, n)
    if k > hi:
        return 0.0
    return sum(comb(K, i) * comb(N - K, n - i)
               for i in range(k, hi + 1)) / comb(N, n)


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar on the discordant pairs (b wins vs c wins)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def load(path: Path, key: str) -> dict[str, dict]:
    """utteranceId -> verdict row."""
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data.get("verdicts") or data.get("examples") or []
    out = {}
    for r in rows:
        uid = r.get("utteranceId")
        if uid is not None:
            out[uid] = r
    if not out:
        raise SystemExit(f"{key}: no verdicts/examples with utteranceId in {path}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--judged", nargs="+", required=True,
                    help="name=path pairs; paths relative to this file or cwd")
    ap.add_argument("--criterion", default="referent_correct",
                    help="verdict field that counts as correct for the overlap test")
    ap.add_argument("--core", default=None,
                    help="comma-separated names whose shared errors form the core")
    ap.add_argument("--reference", default=None,
                    help="name to check the core against (e.g. the untrained base)")
    ap.add_argument("--mcnemar", default=None,
                    help="two names, comma-separated, for the paired strict test")
    ap.add_argument("--strict", default="all_three")
    args = ap.parse_args()

    here = Path(__file__).resolve().parent
    systems: dict[str, dict[str, dict]] = {}
    for spec in args.judged:
        if "=" not in spec:
            raise SystemExit(f"expected name=path, got {spec!r}")
        name, raw = spec.split("=", 1)
        p = Path(raw)
        if not p.exists():
            p = here / raw
        if not p.exists():
            raise SystemExit(f"{name}: not found: {raw}")
        systems[name] = load(p, name)

    # Restrict to items every system judged, so every comparison is paired.
    shared = set.intersection(*[set(v) for v in systems.values()])
    N = len(shared)
    print(f"items judged by all {len(systems)} systems: {N}\n")
    for name, rows in systems.items():
        extra = len(rows) - N
        note = f"  ({extra} not shared, ignored)" if extra else ""
        print(f"  {name:12} {len(rows)} judged{note}")

    err = {name: {u for u in shared if not rows[u].get(args.criterion)}
           for name, rows in systems.items()}
    print(f"\nwrong on '{args.criterion}':")
    for name in systems:
        print(f"  {name:12} {len(err[name]):3}/{N} = {len(err[name])/N:.3f}")

    print(f"\npairwise overlap vs chance (N={N}):")
    head = f"  {'pair':28} {'both':>5} {'exp':>6} {'ratio':>6} {'P(>=both)':>10}"
    print(head)
    print("  " + "-" * (len(head) - 2))
    for a, b in itertools.combinations(systems, 2):
        A, B = err[a], err[b]
        k = len(A & B)
        e = len(A) * len(B) / N if N else 0.0
        p = hyper_sf(k, len(A), len(B), N)
        star = " *" if p < 0.05 else ""
        ratio = k / e if e else 0.0
        print(f"  {a + ' x ' + b:28} {k:5} {e:6.1f} {ratio:6.2f} {p:10.4f}{star}")
    print("\n  ratio ~1.0 = independent errors (a gate can help)")
    print("  ratio >1   = shared error core (a gate on the same data will not)")

    if args.core:
        names = [n.strip() for n in args.core.split(",") if n.strip()]
        missing = [n for n in names if n not in err]
        if missing:
            raise SystemExit(f"--core names not loaded: {missing}")
        core = set.intersection(*[err[n] for n in names])
        print(f"\ncore: wrong in ALL of {names}: {len(core)} items")
        if args.reference:
            if args.reference not in err:
                raise SystemExit(f"--reference not loaded: {args.reference}")
            got_right = core - err[args.reference]
            print(f"  of those, '{args.reference}' got RIGHT: {len(got_right)}")
            if got_right:
                print("  -> those items were broken by whatever the others share")
        anyerr = set.union(*[err[n] for n in names])
        print(f"  wrong in at least one: {len(anyerr)}   never wrong: {N - len(anyerr)}")
        if core:
            print("\n  core utteranceIds (hand-check these for gold errors):")
            for uid in sorted(core):
                print(f"    {uid}")

    if args.mcnemar:
        pair = [n.strip() for n in args.mcnemar.split(",") if n.strip()]
        if len(pair) != 2:
            raise SystemExit("--mcnemar takes exactly two names")
        a, b = pair
        if a not in systems or b not in systems:
            raise SystemExit(f"--mcnemar names not loaded: {pair}")
        A, B = systems[a], systems[b]
        a_only = sum(1 for u in shared
                     if A[u].get(args.strict) and not B[u].get(args.strict))
        b_only = sum(1 for u in shared
                     if B[u].get(args.strict) and not A[u].get(args.strict))
        both = sum(1 for u in shared
                   if A[u].get(args.strict) and B[u].get(args.strict))
        neither = N - a_only - b_only - both
        p = mcnemar_exact(a_only, b_only)
        print(f"\npaired strict test on '{args.strict}' ({a} vs {b}):")
        print(f"  both correct      {both}")
        print(f"  {a} only{'':10} {a_only}")
        print(f"  {b} only{'':10} {b_only}")
        print(f"  neither           {neither}")
        print(f"  exact McNemar p = {p:.4f}"
              f"{'  (significant)' if p < 0.05 else '  (not significant)'}")
        print("  discordant pairs are the whole evidence here; the concordant"
              "\n  ones carry none, which is why this beats comparing two rates.")


if __name__ == "__main__":
    main()
