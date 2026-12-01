# Verification locality and the division of labour

Working repo for a submission to *New Developments in AI for Social, Economic,
and Policy Research* (AI and the Future of Work), Lee C. Bollinger Forum,
Columbia University, 29 January 2027. Abstract deadline 30 November 2026.

## The claim

A general method: decompose an expert workflow into stages, each with a
declared input, a declared deliverable, and a contract that can be checked at
the boundary where work changes hands.

The reason to do this is older than AI. The division of labour in a factory did
not only specialise skill; it created inspection stations. An undivided process
has nowhere to look inside it. So decomposition buys checkability, and
checkability is what decides how much of a stage a machine can hold:

> **A stage can be delegated to the extent that its decisive check is settleable
> from that stage's own input and output.** Not how hard the stage is —
> how *local* the check on it is.

Two corollaries, and they are what make this a claim rather than a slogan:

- **Where to cut.** The seams worth choosing are the ones where the decisive
  check needs least context to settle. Granularity is not the design variable;
  check locality is.
- **Where the person stays.** Where the decisive check needs the whole upstream
  history, the stage leaks — wrong outputs pass every cheap check — and a person
  stays at that boundary. Not because the work is cognitively hard, but because
  correctness cannot be established there without redoing the judgement.

This is falsifiable in the obvious way: find a workflow whose leakage tracks
stage difficulty or stage size rather than check locality, and the claim is
wrong. The December study (below) is built to test exactly that, because its
four stages vary in how much context their check requires while the model is
held constant.

Earlier framing in this repo said "verifiable stages automate first, not simple
ones." That is true but too coarse — it does not say what makes a check cheap.
Locality does, and it is measurable.

## What is measured

See `design/METRICS.md`. Two families: stage quality (accuracy, with intervals)
and stage deployability (auto-pass, escalation, **leakage**), plus pipeline
economics on cost per completed run. Leakage is the number that decides whether
a person can supervise by reading exception reports rather than checking every
item.

## Evidence in hand: one stage, measured

Reference resolution in multi-party business conversations — rewriting each turn
so pronouns, ellipsis and deixis are explicit. A QLoRA fine-tune of
Phi-3.5-mini-instruct (3.8B) on a single consumer RTX 3080 (10GB), judged
against hand-curated gold by `claude-sonnet-5` on three criteria, 66 held-out
turns from an unseen five-participant conversation. Holdout is by whole
conversation, never shuffled turns.

| run | pairs | steps | referent | **strict** |
|---|---|---|---|---|
| untrained base | 0 | 0 | 0.303 [0.21, 0.42] | **0.152** [0.08, 0.26] |
| pilot | 90 | — | *collapse* | *collapse* |
| round 1, ep2 | 402 | 102 | 0.500 | **0.394** [0.29, 0.51] |
| **round 2, ep1** | **529** | **67** | **0.591** [0.47, 0.70] | **0.500** [0.38, 0.62] |
| round 2, ep2 | 529 | 134 | 0.606 | **0.424** [0.31, 0.54] |
| hosted baseline (Haiku 5.5, 4-shot) | — | — | 0.727 | **0.652** |

Wilson 95% intervals, n=66. **These are as-judged scores.** The model
comparison was later superseded by contract-enforced rescoring (below); where
this README and `results/FINDINGS.md` disagree, FINDINGS §7 is authoritative.
Full table, train-side numbers and the Haiku breakdown are there.

Three things this says, in order of how much they matter.

**1. Once the contract is enforced the two systems are indistinguishable, and
the honest claim is about sovereignty rather than superiority.** As judged,
`claude-haiku-5-5` given four worked exemplars scores 0.652 strict against the
specialist's 0.500. But that scoring credits a model for leaving a reference
alone: the stage contract requires every pronoun to be made explicit, all 66
gold answers do so, and eight of Haiku's apparently-correct outputs had left one
standing, against one of the specialist's. Enforcing the contract gives **0.530
against 0.485**, and exact McNemar no longer separates them (p = 0.65, against
p = 0.052 as judged). The specialist also does more of the work: 162 of gold's
202 resolutions against Haiku's 139. What it buys is sovereignty — it closes
**89%** of the distance from the untrained base (0.106) to the hosted model
(0.530) on 529 examples and ~2 GPU-hours, with the data and the weights never
leaving the machine. For an organisation that cannot export its data that
fraction is the whole question, because the hosted option is unavailable at any
price: the weights are not released, so a hospital with its own server room
still cannot run it.

The two systems fail *differently*, which is what connects this to the thesis.
The only check that fires often inspects first-person pronouns, and the
specialist leaves 6 standing against Haiku's 27 — so check coverage tracks
first-person residue directly. Being better at the class the check inspects is
precisely what makes the specialist's remaining errors invisible: a check set
scoped to one class of error measures that class and silently certifies the
rest.

**2. Boundary checks catch the wrong failures, for a stateable reason.** Three
deterministic checks at the handoff (surviving first-person pronoun, fabricated
entity, length drift) reach escalation precision 0.818 — when one fires it is
nearly always right — but leak 0.436 of what they pass, because only 11 of 66
items trip any check at all. 15 of 66 outputs are fluent, unpadded,
non-fabricating, and point at the wrong person.

| check | what it needs | local? |
|---|---|---|
| unresolved pronoun survived | the output alone | yes |
| invented an entity | output + declared participant list | yes |
| picked the right referent | everything said earlier in the conversation | **no** |

The decisive check is the non-local one. That is why the leak is where it is,
and it is the whole mechanism the paper claims.

**3. The data threshold is real, and the optimum is a step count.** Every
checkpoint trained on 90 examples abandoned the task on a meaningful fraction of
inputs, and the checkpoint with the *best* teacher-forced eval loss had the
*worst* generation quality — conventional training signal did not reveal it.
Below the threshold specialisation does not underperform; it does not work.
Above it, round 2 epoch 2 memorised rather than learned: exact string match
against gold went 0.348 → 0.742 on training data while holdout exact match did
not move a single item (0.076 → 0.076), and the judged train/holdout gap tripled
from +0.151 to +0.470. What degrades on unseen input is conciseness (0.788 →
0.576), not reference — the overfit model still finds the right referent and
pads. Ordered by optimizer step rather than epoch, both runs peak in the 67–102
step region, so **more data needs fewer epochs**: 529 pairs peaked at epoch 1
where 402 pairs peaked at epoch 2.

## The occupational finding

Most of the 529 training pairs were machine-generated and hand-adjudicated. In
one 127-example batch, 9 were wrong; the generating model had flagged 6 of those
9 itself as low-confidence and resolved them incorrectly anyway, and missed the
other 3 entirely — no flag, confidently wrong. So ~7% error, a third of it
unflagged, and the errors were group/subset/employer confusions that require
knowing the organisation rather than knowing linguistics.

That is the shape of the residual job, and it is what bounds scaling. Better
specialist performance plausibly needs tens of thousands of pairs, and review
does not get faster by buying more computers. **Scaling this kind of AI is
constrained by adjudicated data, which is expert labour** — the reverse of the
usual assumption that AI capability is gated by capital.

## Study in progress

Four-stage pipeline on the CFPB consumer complaints corpus (CC0): narrative →
Product → Sub-product → Issue. Human-written text, labels assigned by agency
staff, an officially nested taxonomy, and — the point — four stages whose checks
differ in how much context they require. Model held constant; only the
architecture varies. Design, measurement plan and materials budget in
`design/CFPB_STUDY.md`. Results targeted before the conference.

## Layout

```
results/    judged outputs, checkpass.py, summarize.py, run_frontier_baseline.py
design/     METRICS.md, CFPB_STUDY.md
abstract/   submission drafts
```

## Reproducing the numbers

`results/summarize.py` recomputes the score tables with Wilson intervals,
`results/checkpass.py` the boundary checks and the auto-pass / escalation /
leakage accounting, and `results/error_overlap.py` the hypergeometric overlap
tests and exact McNemar, all from the judged JSON files in `results/`.

`make_handcheck.py` and `make_audit_sample.py` additionally read
`results/val.jsonl`, the 66-turn holdout with its gold answers and the stage's
system prompt, which is not included here. The judged files carry the same gold
answer for every item, so each statistic reported in the paper recomputes
without it. The hand-check and audit artifacts those scripts produced are
included as built: `HANDCHECK_golds.md`, `HANDCHECK_core6.md`,
`AUDIT_sample.md`, `AUDIT_verdicts.md`, `VERIFY_haiku8.md`.

The corpus is synthetic: a machine-generated five-participant business meeting
with hand-curated gold answers. It is not collected human conversation, and
transfer to real transcripts is untested.
