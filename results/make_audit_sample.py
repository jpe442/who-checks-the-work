"""Build a BLIND audit sample for estimating the judge's error rate.

Why blind, and why with controls. The six-item hand-check was selected on
universal model failure, so it cannot estimate anything about the other sixty
items. To correct a headline rate you need a random sample. And to keep the
auditor honest you need items the judge marked CORRECT mixed in, unlabelled --
otherwise every item in front of you is one the judge called wrong, and finding
them defensible is the outcome that flatters your own model.

So: 10 random items the judge marked referent-wrong, plus 5 random items it
marked referent-correct, shuffled, with the judge's verdict withheld. The
auditor answers each on its merits. Unblinding then gives error rates in both
directions:

  - of the 10 marked wrong, how many were actually wrong  -> judge precision
  - of the 5 marked correct, how many were actually wrong -> judge miss rate

Only the specialist's output is shown, not the other systems', so the auditor
is judging one verdict rather than comparing models.

Seed is fixed so the draw is reproducible and auditable after the fact.

Writes AUDIT_sample.md (for the auditor) and AUDIT_key.json (the unblinding
key -- do not read before auditing).
"""
import json
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 20261130
N_WRONG = 10
N_CORRECT = 5
SPECIALIST = "refstage_round2_epoch1_holdout_judged.json"


def field(text, name, until):
    m = re.search(rf"{name}:\s*(.*?)(?:\n{until})", text, re.S)
    return m.group(1).strip() if m else ""


def main():
    rows = {}
    for line in (HERE / "val.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            rows[r["utteranceId"]] = r

    verdicts = {x["utteranceId"]: x
                for x in json.loads((HERE / SPECIALIST).read_text())["verdicts"]}

    # The six hard-core items were already audited by hand, selected on
    # universal model failure. They must stay out of a random sample: the
    # auditor knows them, and their selection is what makes them unusable for
    # rate estimation. Their verdicts are reported separately, never pooled.
    ALREADY_SEEN = {"cv3_13", "cv3_17", "cv3_23", "cv3_24", "cv3_43", "cv3_45"}

    wrong = sorted(u for u, v in verdicts.items()
                   if not v["referent_correct"] and u not in ALREADY_SEEN)
    right = sorted(u for u, v in verdicts.items()
                   if v["referent_correct"] and u not in ALREADY_SEEN)

    rng = random.Random(SEED)
    pick_wrong = rng.sample(wrong, min(N_WRONG, len(wrong)))
    pick_right = rng.sample(right, min(N_CORRECT, len(right)))
    sample = pick_wrong + pick_right
    rng.shuffle(sample)

    last = max(rows, key=lambda u: int(u.split("_")[1]))
    user_last = next(x["content"] for x in rows[last]["messages"] if x["role"] == "user")
    participants = field(user_last, "PARTICIPANTS", "ORGANIZATIONS")
    orgs = field(user_last, "ORGANIZATIONS", "CONVERSATION SO FAR")
    transcript = field(user_last, "CONVERSATION SO FAR", "CURRENT TURN")

    def key(s):
        return re.sub(r"\s+", " ", s.strip())[:70].lower()

    by_text = {}
    for uid, r in rows.items():
        uc = next(x["content"] for x in r["messages"] if x["role"] == "user")
        m = re.search(r"CURRENT TURN[^:]*:\s*(.*)\Z", uc, re.S)
        if m:
            by_text[key(m.group(1))] = uid

    pos = {uid: i + 1 for i, uid in enumerate(sample)}

    L = ["# Blind audit sample", ""]
    L += [f"Fifteen items drawn at random (seed {SEED}) from the 66-item holdout.",
          "**The judge's verdict is withheld on purpose.** Some of these the judge",
          "scored correct and some it scored wrong, in a proportion you are not told.",
          "", "For each item, answer on the merits:", "",
          "- **CORRECT** — the specialist's resolution is right (or a defensible reading)",
          "- **WRONG** — the specialist picked the wrong referent",
          "- **VAGUE** — genuinely underdetermined; either reading is legitimate",
          "- **GOLD BAD** — the specialist is right and the gold is wrong", "",
          "Report fifteen verdicts and I will unblind and compute the judge's error",
          "rate in both directions. Only then is a headline correction defensible.", ""]

    # jump table
    L += ["## Jump to", "", "| item | in transcript | question |", "|---|---|---|"]
    for i, uid in enumerate(sample, 1):
        L.append(f"| [Sample {i}](#sample-{i}) | "
                 f"[in context](#transcript-sample-{i}) | ___________ |")
    L += ["",
          "---", "", "## Participants", "", participants, "",
          "## Organizations", "", orgs, "", "## Transcript, in order", "",
          "Sampled turns get their own sub-heading and link down to the item.", ""]
    for line in transcript.splitlines():
        if not line.strip():
            continue
        line = line.strip()
        body = line.split(":", 1)[1] if ":" in line else line
        uid = by_text.get(key(body))
        if uid in pos:
            n = pos[uid]
            # own heading so the slug is predictable for the back-link
            L += ["", f"#### Transcript: Sample {n}", "",
                  f"[↓ jump to Sample {n}](#sample-{n})", "",
                  "> **" + line + "**", ">", ""]
        elif uid:
            L += [f"> *({uid})* " + line, ">"]
        else:
            L += ["> " + line, ">"]

    L += ["", "---", "", "# The fifteen items", ""]
    for i, uid in enumerate(sample, 1):
        r = rows[uid]
        uc = next(x["content"] for x in r["messages"] if x["role"] == "user")
        m = re.search(r"CURRENT TURN[^:]*:\s*(.*)\Z", uc, re.S)
        src = m.group(1).strip() if m else "(not found)"
        gold = next(x["content"] for x in r["messages"] if x["role"] == "assistant")
        nxt = (f"  ·  [next →](#sample-{i + 1})" if i < len(sample) else "")
        L += [f"## Sample {i}", "",
              f"`{uid}`  ·  [↑ see it in the transcript](#transcript-sample-{i})"
              f"  ·  [top](#jump-to){nxt}", "",
              "**As spoken:**", "",
              "> " + src.replace("\n", " "), "",
              "**Gold:**", "", "> " + gold.replace("\n", " "), "",
              "**Specialist:**", "",
              "> " + (verdicts[uid]["pred"] or "(empty)").replace("\n", " "), "",
              "**Verdict:** ___________", "", "---", ""]

    (HERE / "AUDIT_sample.md").write_text("\n".join(L), encoding="utf-8")
    (HERE / "AUDIT_key.json").write_text(json.dumps({
        "seed": SEED,
        "drawn_from_wrong": pick_wrong,
        "drawn_from_correct": pick_right,
        "order": sample,
        "judge_verdict": {u: verdicts[u]["referent_correct"] for u in sample},
    }, indent=2), encoding="utf-8")
    print(f"AUDIT_sample.md: {len(sample)} items "
          f"({len(pick_wrong)} judge-wrong, {len(pick_right)} judge-correct), blinded")
    print("AUDIT_key.json written - do not open before auditing")


if __name__ == "__main__":
    main()
