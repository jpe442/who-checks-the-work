"""Frontier baseline for the resolution stage: prompt a hosted model on the
same holdout the fine-tuned specialist was scored on.

Why: without this, the specialist result only says "fine-tuning helped a small
model on its own task." The comparison that matters is against the model an
organization would actually deploy for a high-volume stage, scored on the same
items by the same judge.

Fairness matters here, and in one specific way. The gold resolutions encode a
CONVENTION -- expand "we" to the named participants, keep everything else
verbatim, leave unrecoverable references alone. The specialist learned that
convention from hundreds of examples. A cold-prompted baseline has to guess it,
and would be penalised for guessing differently rather than for resolving
wrongly. So this script puts real training exemplars in the prompt. A zero-shot
baseline here would be a strawman, and "your baseline didn't know the output
format" is the first thing a reviewer says.

Writes a results JSON in eval_smoke_test.py's shape, so the existing judge
consumes it unchanged:

    python results/run_frontier_baseline.py --model claude-haiku-4.5 \
        --out haiku_results.json
    python judge_referents.py haiku_results.json --out haiku_judged.json

Needs ANTHROPIC_API_KEY (env var or .env, same as the judge).
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def split_messages(row: dict) -> tuple[str, str, str]:
    """(system, user, gold) for one row."""
    by_role = {m["role"]: m["content"] for m in row["messages"]}
    return by_role.get("system", ""), by_role.get("user", ""), by_role.get("assistant", "")


def pick_exemplars(train_rows: list[dict], k: int, cap: int = 9000) -> list[dict]:
    """K few-shot exemplars, deterministic, spanning the context-length range.

    Taking the k shortest would pick only opening turns, where "CONVERSATION SO
    FAR" is empty -- that teaches the output convention but never shows
    resolution against a long history, which is most of the holdout (mean
    ~12.8k chars of prompt). So: one candidate per conversation, then k picks
    spread evenly across the length distribution, so the baseline sees both an
    opening turn and a deep-context turn.

    `cap` keeps any single exemplar from dominating the prompt.
    """
    by_conv: dict[str, list[dict]] = {}
    for r in train_rows:
        if len(split_messages(r)[1]) <= cap:
            by_conv.setdefault(r.get("conversationId", "?"), []).append(r)
    # one candidate per conversation: its median-length turn
    cands = []
    for conv in sorted(by_conv):
        rows = sorted(by_conv[conv], key=lambda r: len(split_messages(r)[1]))
        cands.append(rows[len(rows) // 2])
    cands.sort(key=lambda r: len(split_messages(r)[1]))
    if k >= len(cands):
        return cands
    # k evenly spaced indices across the sorted candidates
    idx = [round(i * (len(cands) - 1) / (k - 1)) for i in range(k)] if k > 1 else [0]
    return [cands[i] for i in dict.fromkeys(idx)]


def degenerate(text: str, min_run: int = 4) -> bool:
    """Same token repeated min_run+ times in a row, or the same 5-gram twice."""
    toks = re.findall(r"\S+", text.lower())
    run = 1
    for a, b in zip(toks, toks[1:]):
        run = run + 1 if a == b else 1
        if run >= min_run:
            return True
    grams = [" ".join(toks[i:i + 5]) for i in range(max(0, len(toks) - 4))]
    return len(grams) != len(set(grams)) and len(grams) > 8


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="claude-haiku-4.5",
                    help="Hosted model to prompt (the deployment-realistic tier).")
    ap.add_argument("--val", default=str(HERE / "val.jsonl"))
    ap.add_argument("--train", default=str(HERE / "train.jsonl"))
    ap.add_argument("--out", default="frontier_results.json")
    ap.add_argument("--shots", type=int, default=4,
                    help="Few-shot exemplars from train.jsonl. 0 = zero-shot (not recommended).")
    ap.add_argument("--max-tokens", type=int, default=2048,
                    help="Raised from 512: thinking blocks can consume the whole "
                         "budget and leave no text block, yielding an empty pred.")
    ap.add_argument("--sleep", type=float, default=0.0)
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    try:
        from anthropic import Anthropic
    except ImportError:
        sys.exit("pip install anthropic")

    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        envf = Path(".env")
        if envf.exists():
            m = re.search(r"^\s*ANTHROPIC_API_KEY\s*=\s*(\S+)", envf.read_text(), re.M)
            if m:
                key = m.group(1).strip().strip('"').strip("'")
    if not key:
        sys.exit("ANTHROPIC_API_KEY not set (env var or .env)")
    client = Anthropic(api_key=key)

    val_rows = load_jsonl(Path(args.val))
    if args.limit:
        val_rows = val_rows[:args.limit]
    train_rows = load_jsonl(Path(args.train))

    shots = pick_exemplars(train_rows, args.shots) if args.shots else []
    shot_msgs = []
    for r in shots:
        _, user, gold = split_messages(r)
        shot_msgs += [{"role": "user", "content": user},
                      {"role": "assistant", "content": gold}]
    print(f"model      : {args.model}")
    print(f"holdout    : {len(val_rows)} examples")
    print(f"few-shot   : {len(shots)} exemplars "
          f"({', '.join(r.get('conversationId','?') for r in shots)})")

    examples, t0 = [], time.time()
    for i, row in enumerate(val_rows, 1):
        system, user, gold = split_messages(row)
        pred, err, stop, blocks = "", None, None, []
        budget = args.max_tokens
        for attempt in range(4):
            try:
                resp = client.messages.create(
                    model=args.model,
                    max_tokens=budget,
                    system=system,
                    messages=shot_msgs + [{"role": "user", "content": user}],
                )
                stop = getattr(resp, "stop_reason", None)
                blocks = [getattr(b, "type", "?") for b in resp.content]
                # Collect from any block carrying text. Some models emit
                # thinking blocks first; if those eat the whole budget there is
                # no text block at all, which is why we retry with more room
                # rather than recording an empty prediction.
                pred = "".join(getattr(b, "text", "") or "" for b in resp.content
                               if getattr(b, "type", "") == "text").strip()
                if not pred:
                    pred = "".join(getattr(b, "text", "") or "" for b in resp.content
                                   if getattr(b, "type", "") != "thinking").strip()
                err = None
                if not pred and stop == "max_tokens" and budget < 8192:
                    budget *= 4
                    print(f"  [{i}] empty + stop=max_tokens; retrying with "
                          f"max_tokens={budget}")
                    continue
                break
            except Exception as e:  # noqa: BLE001 - retry any API failure
                err = str(e)
                time.sleep(2 ** attempt)
        if err:
            print(f"  [{i}/{len(val_rows)}] FAILED: {err[:120]}")
        elif not pred:
            print(f"  [{i}/{len(val_rows)}] EMPTY pred "
                  f"(stop={stop}, blocks={blocks})")

        examples.append({
            "utteranceId": row.get("utteranceId"),
            "conversationId": row.get("conversationId"),
            "gold": gold,
            "pred": pred,
            "exact_match": pred.strip() == gold.strip(),
            "similarity": difflib.SequenceMatcher(None, pred, gold).ratio(),
            "hedge_violation": False,
            "empty_prediction": not pred.strip(),
            "degenerate_repeat": degenerate(pred),
            "api_error": err,
            "stop_reason": stop,
            "block_types": blocks,
        })
        if i % 10 == 0 or i == len(val_rows):
            print(f"  [{i}/{len(val_rows)}] ({time.time()-t0:.0f}s elapsed)")
        if args.sleep:
            time.sleep(args.sleep)

    n = len(examples)
    out = {
        "mode": "frontier_baseline",
        "model": args.model,
        "shots": len(shots),
        "shot_conversations": [r.get("conversationId") for r in shots],
        "n_examples": n,
        "exact_match_rate": sum(e["exact_match"] for e in examples) / max(1, n),
        "mean_similarity": sum(e["similarity"] for e in examples) / max(1, n),
        "empty_prediction_rate": sum(e["empty_prediction"] for e in examples) / max(1, n),
        "degenerate_repeat_rate": sum(e["degenerate_repeat"] for e in examples) / max(1, n),
        "n_api_errors": sum(1 for e in examples if e["api_error"]),
        "eval_set": "holdout",
        "examples": examples,
    }
    Path(args.out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nwrote {args.out}")
    print(f"  exact_match {out['exact_match_rate']:.3f}  "
          f"mean_similarity {out['mean_similarity']:.3f}  "
          f"api_errors {out['n_api_errors']}")
    print(f"\nnext: python judge_referents.py {args.out} --out "
          f"{Path(args.out).stem.replace('_results','')}_judged.json")


if __name__ == "__main__":
    main()
