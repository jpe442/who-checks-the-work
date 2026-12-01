"""Build the gold hand-check document for the six items no system resolved.

All six come from one conversation, so the transcript is printed once and the
six turns follow. Reads val.jsonl (gitignored) and the judged outputs.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORE = ["cv3_13", "cv3_17", "cv3_23", "cv3_24", "cv3_43", "cv3_45"]
SYSTEMS = [
    ("untrained base", "refstage_baseline_judged.json"),
    ("your specialist", "refstage_round2_epoch1_holdout_judged.json"),
    ("Haiku 5.5", "haiku_judged.json"),
]


def field(text, name, until):
    """Text between 'NAME:' and the next 'UNTIL' header.

    The current-turn header reads 'CURRENT TURN -- [Name]:', not
    'CURRENT TURN:', so the terminator must not require a colon.
    """
    m = re.search(rf"{name}:\s*(.*?)(?:\n{until})", text, re.S)
    return m.group(1).strip() if m else ""


def main():
    rows = {}
    for line in (HERE / "val.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            rows[r["utteranceId"]] = r

    # the latest turn carries the longest "conversation so far"
    last = max(rows, key=lambda u: int(u.split("_")[1]))
    user_last = next(x["content"] for x in rows[last]["messages"] if x["role"] == "user")
    participants = field(user_last, "PARTICIPANTS", "ORGANIZATIONS")
    orgs = field(user_last, "ORGANIZATIONS", "CONVERSATION SO FAR")
    transcript = field(user_last, "CONVERSATION SO FAR", "CURRENT TURN")

    judged = {}
    for name, fn in SYSTEMS:
        judged[name] = {x["utteranceId"]: x
                        for x in json.loads((HERE / fn).read_text())["verdicts"]}

    L = []
    L += ["# Hand-check: the six items no system resolved correctly", ""]
    L += ["These six are wrong in all four fine-tuned checkpoints **and** in Haiku.",
          "For each, the question is one thing: **is the gold right?**", "",
          "Answer per item: **yes** / **no, the models are right** / **underdetermined**.",
          "If any gold is wrong, every accuracy figure in the paper moves up — these",
          "are 6 of 66 items, so three mislabels would shift the headline by ~4 points.", ""]
    L += ["The transcript appears once, since all six come from the same meeting.", "", "---", ""]
    L += ["## Participants", "", participants, "", "## Organizations", "", orgs, ""]
    # Every val row is a turn of this same conversation, so each transcript line
    # can be labelled with its utteranceId. Match on a normalised prefix of the
    # turn text, since the transcript carries a "[Speaker]: " prefix the stored
    # source turn does not.
    def key(s):
        return re.sub(r"\s+", " ", s.strip())[:70].lower()

    by_text = {}
    for uid, r in rows.items():
        uc = next(x["content"] for x in r["messages"] if x["role"] == "user")
        m = re.search(r"CURRENT TURN[^:]*:\s*(.*)\Z", uc, re.S)
        if m:
            by_text[key(m.group(1))] = uid

    L += ["## Transcript, in order", "",
          "Turns under check are **bold** and marked with their item number.", ""]
    for line in transcript.splitlines():
        if not line.strip():
            continue
        line = line.strip()
        body = line.split(":", 1)[1] if ":" in line else line
        uid = by_text.get(key(body))
        if uid in CORE:
            n = CORE.index(uid) + 1
            L.append(f"> **[ITEM {n} — {uid}]**")
            L.append(">")
            L.append("> **" + line + "**")
        elif uid:
            L.append(f"> *({uid})* " + line)
        else:
            L.append("> " + line)
        L.append(">")
    L += ["", "---", "", "# The six items", ""]

    for i, uid in enumerate(CORE, 1):
        r = rows[uid]
        uc = next(x["content"] for x in r["messages"] if x["role"] == "user")
        m = re.search(r"CURRENT TURN[^:]*:\s*(.*)\Z", uc, re.S)
        src = m.group(1).strip() if m else "(not found)"
        gold = next(x["content"] for x in r["messages"] if x["role"] == "assistant")
        L += [f"## {i}. {uid}", "", "**As spoken:**", "",
              "> " + src.replace("\n", " "), "",
              "**Your gold:**", "", "> " + gold.replace("\n", " "), ""]
        for name, _ in SYSTEMS:
            rec = judged[name].get(uid)
            if not rec:
                continue
            L += [f"**{name}** — judge said referent={rec['referent_correct']}:", "",
                  "> " + (rec["pred"] or "(empty)").replace("\n", " "), ""]
        L += ["**Is the gold right?**  ___________", "", "---", ""]

    out = HERE / "HANDCHECK_golds.md"
    out.write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {out.name}: {len('\n'.join(L))} chars, {len(CORE)} items")


if __name__ == "__main__":
    main()
