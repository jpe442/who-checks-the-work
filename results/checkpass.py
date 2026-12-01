"""Boundary checks for the resolution stage, and what they buy.

The stage's contract: rewrite the CURRENT TURN so every first-person pronoun,
elided constituent and deictic reference is explicit, copy everything else
verbatim, and invent nothing. Three of those four conditions can be checked
deterministically at the handoff, with no model and no gold label:

  unresolved   a first-person pronoun survived -> the job was not done
  fabricated   a capitalised entity appears that is in neither the source turn,
               the prior context, nor the declared participant/organization
               lists -> something was invented
  drift        the output's length departs from the source's by more than a
               factor -> padding, summarising, or truncation

A fourth, degenerate repetition, is already flagged upstream.

What this script measures is not whether the checks are clever but what they
BUY: joined to judge verdicts on the same utterances, every prediction falls
into one of four cells.

                     judge: correct     judge: wrong
    checks pass      auto-pass          LEAKAGE
    checks escalate  false alarm        caught

Leakage is the number that bounds the architecture. If it is near zero, a human
can supervise by reading exception reports instead of re-checking every item,
and human time per run becomes escalation rate x review time. If it is
material, someone must spot-check everything and the saving is illusory.

Thresholds are swept rather than tuned, because a single hand-picked operating
point is the obvious thing to attack and the curve is more informative anyway:
it shows which operating points an organization could actually choose.

Usage:
    python results/checkpass.py --val PATH/TO/val.jsonl \
        --results PATH/TO/checkpoint-N_holdout_results.json \
        --judged  PATH/TO/checkpoint-N_holdout_judged.json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

# Pronouns the contract requires to be gone. Second-person "you" is excluded on
# purpose: the system prompt keeps generic/idiomatic "you" as-is, so its
# presence is not evidence of an unresolved reference.
FIRST_PERSON = {
    "i", "me", "my", "mine", "myself",
    "we", "us", "our", "ours", "ourselves",
}

# Sentence-initial capitalisation and common openers are not entity evidence.
STOPCAPS = {
    "The", "A", "An", "I", "We", "Our", "This", "That", "These", "Those",
    "It", "They", "There", "He", "She", "You", "If", "But", "And", "So",
    "Thank", "Thanks", "Yes", "No", "Not", "What", "When", "Where", "Which",
    "Who", "Why", "How", "Let", "Do", "Does", "Did", "Is", "Are", "Was",
    "Were", "Be", "Been", "Have", "Has", "Had", "Can", "Could", "Would",
    "Should", "Will", "Shall", "May", "Might", "Must", "Now", "Then", "Also",
    "Even", "Just", "Still", "Only", "Both", "Each", "Every", "All", "Some",
    "Any", "One", "Two", "Three", "First", "Second", "Third", "Next", "Last",
    "Okay", "Right", "Well", "Look", "Say", "See", "Maybe", "Perhaps",
    "Because", "Before", "After", "While", "Since", "Until", "Though",
    "Although", "However", "Meanwhile", "Instead", "Rather", "Given",
}

WORD = re.compile(r"[A-Za-z][A-Za-z'\-]*")
CAPWORD = re.compile(r"\b[A-Z][a-z]+\b")


def parse_user_message(content: str) -> dict:
    """Pull the declared entities, the prior context and the source turn."""
    out = {"participants": set(), "orgs": set(), "context": "", "source": ""}

    m = re.search(r"PARTICIPANTS:\s*(.*?)(?:\nORGANIZATIONS:|\nCONVERSATION SO FAR:)",
                  content, re.S)
    if m:
        for line in m.group(1).splitlines():
            name = line.split("--")[0].strip()
            if name:
                out["participants"].update(WORD.findall(name))

    m = re.search(r"ORGANIZATIONS:\s*(.*?)(?:\nCONVERSATION SO FAR:)", content, re.S)
    if m:
        out["orgs"].update(WORD.findall(m.group(1)))

    m = re.search(r"CONVERSATION SO FAR:\s*(.*?)(?:\nCURRENT TURN)", content, re.S)
    if m:
        out["context"] = m.group(1)

    m = re.search(r"CURRENT TURN[^:]*:\s*(.*)\Z", content, re.S)
    if m:
        out["source"] = m.group(1).strip()

    return out


def run_checks(pred: str, parsed: dict, drift_hi: float, drift_lo: float) -> dict:
    """Return which boundary checks fire for one prediction."""
    pred = (pred or "").strip()
    source = parsed["source"]

    unresolved = any(w.lower() in FIRST_PERSON for w in WORD.findall(pred))

    allowed = set()
    for field in ("source", "context"):
        allowed.update(CAPWORD.findall(parsed[field]))
    allowed |= parsed["participants"] | parsed["orgs"] | STOPCAPS
    fabricated = sorted({c for c in CAPWORD.findall(pred) if c not in allowed})

    n_pred, n_src = len(WORD.findall(pred)), max(1, len(WORD.findall(source)))
    ratio = n_pred / n_src
    drift = ratio > drift_hi or ratio < drift_lo

    empty = not pred

    return {
        "unresolved": unresolved,
        "fabricated": bool(fabricated),
        "fabricated_tokens": fabricated,
        "drift": drift,
        "ratio": round(ratio, 3),
        "empty": empty,
        "escalate": bool(unresolved or fabricated or drift or empty),
    }


def crosstab(rows: list[dict], truth_key: str) -> dict:
    """Four cells, plus the rates derived from them."""
    cells = {"auto_correct": 0, "leakage": 0, "false_alarm": 0, "caught": 0}
    for r in rows:
        correct, escalate = r[truth_key], r["escalate"]
        if not escalate and correct:
            cells["auto_correct"] += 1
        elif not escalate and not correct:
            cells["leakage"] += 1
        elif escalate and correct:
            cells["false_alarm"] += 1
        else:
            cells["caught"] += 1

    n = max(1, len(rows))
    passed = cells["auto_correct"] + cells["leakage"]
    escalated = cells["false_alarm"] + cells["caught"]
    return {
        **cells,
        "n": len(rows),
        "auto_pass_rate": round(passed / n, 3),
        "escalation_rate": round(escalated / n, 3),
        # leakage: of everything that passed unchecked, how much was wrong
        "leakage_rate": round(cells["leakage"] / max(1, passed), 3),
        # and as a share of all items, which is what bounds the whole stage
        "leakage_share_of_all": round(cells["leakage"] / n, 3),
        "escalation_precision": round(cells["caught"] / max(1, escalated), 3),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--val", required=True, help="val.jsonl the holdout came from")
    ap.add_argument("--results", required=True, help="*_results.json (has gold/pred)")
    ap.add_argument("--judged", required=True, help="*_judged.json (has verdicts)")
    ap.add_argument("--truth", default="all_three",
                    choices=["all_three", "referent_correct", "sane", "concise"],
                    help="which judge verdict counts as 'correct'")
    ap.add_argument("--sweep", action="store_true",
                    help="sweep drift thresholds instead of one operating point")
    ap.add_argument("--drift-hi", type=float, default=1.8)
    ap.add_argument("--drift-lo", type=float, default=0.6)
    ap.add_argument("--out", default=None, help="write per-item rows to this JSON")
    args = ap.parse_args()

    prompts = {}
    for line in Path(args.val).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        user = next(m["content"] for m in r["messages"] if m["role"] == "user")
        prompts[r["utteranceId"]] = parse_user_message(user)

    preds = {e["utteranceId"]: e
             for e in json.load(open(args.results))["examples"]}
    verdicts = {v["utteranceId"]: v
                for v in json.load(open(args.judged))["verdicts"]}

    ids = [i for i in preds if i in verdicts and i in prompts]
    missing = len(preds) - len(ids)
    if missing:
        print(f"note: {missing} prediction(s) had no matching verdict or prompt\n")

    def build(hi: float, lo: float) -> list[dict]:
        rows = []
        for uid in ids:
            chk = run_checks(preds[uid]["pred"], prompts[uid], hi, lo)
            rows.append({"utteranceId": uid, **chk,
                         **{k: verdicts[uid][k] for k in
                            ("referent_correct", "sane", "concise", "all_three")}})
        return rows

    if args.sweep:
        print(f"truth = judge '{args.truth}'   n = {len(ids)}\n")
        head = (f"{'drift band':>14} {'auto-pass':>10} {'escal':>7} "
                f"{'leak|pass':>10} {'leak|all':>9} {'esc prec':>9}")
        print(head)
        print("-" * len(head))
        for hi, lo in [(99.0, 0.0), (3.0, 0.3), (2.2, 0.5),
                       (1.8, 0.6), (1.5, 0.7), (1.3, 0.8)]:
            t = crosstab(build(hi, lo), args.truth)
            band = "none" if hi > 10 else f"{lo:.1f}-{hi:.1f}x"
            print(f"{band:>14} {t['auto_pass_rate']:10.3f} "
                  f"{t['escalation_rate']:7.3f} {t['leakage_rate']:10.3f} "
                  f"{t['leakage_share_of_all']:9.3f} "
                  f"{t['escalation_precision']:9.3f}")
        print("\nleak|pass = wrong items among those that passed unchecked")
        print("leak|all  = wrong-and-passed as a share of all items")
        return

    rows = build(args.drift_hi, args.drift_lo)
    t = crosstab(rows, args.truth)

    print(f"truth = judge '{args.truth}'   n = {t['n']}   "
          f"drift band {args.drift_lo}-{args.drift_hi}x\n")
    print(f"{'':16} {'judge correct':>14} {'judge wrong':>12}")
    print(f"{'checks pass':16} {t['auto_correct']:>14} {t['leakage']:>12}   <- leakage")
    print(f"{'checks escalate':16} {t['false_alarm']:>14} {t['caught']:>12}")
    print()
    for k in ("auto_pass_rate", "escalation_rate", "leakage_rate",
              "leakage_share_of_all", "escalation_precision"):
        print(f"  {k:24} {t[k]}")

    fired = {k: sum(1 for r in rows if r[k])
             for k in ("unresolved", "fabricated", "drift", "empty")}
    print("\n  checks fired (not exclusive):")
    for k, v in fired.items():
        print(f"    {k:14} {v}")

    if args.out:
        Path(args.out).write_text(
            json.dumps({"summary": t, "fired": fired, "rows": rows}, indent=2),
            encoding="utf-8")
        print(f"\nwrote {args.out}")


if __name__ == "__main__":
    main()
