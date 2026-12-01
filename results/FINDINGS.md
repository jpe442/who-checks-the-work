# Reference-resolution stage: findings

All numbers: 66-turn holdout (conv_03, held out whole), judged by claude-sonnet-5
on referent / sane / concise, gold hand-curated. Wilson 95% intervals.
Effective batch 8 (batch 1 x grad-accum 8), so 402 pairs = 51 steps/epoch and
529 pairs = 67 steps/epoch.

## The table

| run | referent | sane | concise | **strict (holdout)** | strict (train) | gap |
|---|---|---|---|---|---|---|
| untrained base | 0.303 | 0.848 | 0.621 | **0.152** [0.08, 0.26] | — | — |
| 90 pairs | — | — | — | *collapse* | — | — |
| 402, ep1 (51 steps) | 0.530 | — | — | **0.303** [0.21, 0.42] | — | — |
| 402, ep2 (102 steps) | 0.500 | — | — | **0.394** [0.29, 0.51] | — | — |
| 402, ep3 (153 steps) | 0.455 | — | — | **0.364** [0.26, 0.48] | — | — |
| 529, ep1 (67 steps) | 0.591 | 0.848 | 0.788 | **0.500** [0.38, 0.62] | 0.651 | +0.151 |
| 529, ep2 (134 steps) | 0.606 | 0.758 | 0.576 | **0.424** [0.31, 0.54] | 0.894 | +0.470 |
| hosted: haiku-5-5, 4-shot | 0.727 | 0.985 | 0.909 | **0.652** [0.53, 0.76] | — | — |

Best fine-tuned checkpoint: **529 pairs, epoch 1** — 33/66 strict, 39/66
referent. The hosted baseline beats it on all three criteria; see §6.

## 1. Memorization, isolated

The cleanest evidence is exact string match against gold:

| | train | holdout |
|---|---|---|
| 529, ep1 | 0.348 | 0.076 |
| 529, ep2 | **0.742** | **0.076** |

Exact reproduction of training rewrites more than doubled while exact match on
unseen turns did not move by a single item. The second epoch was spent
memorizing strings, not learning the task.

The judged rates say the same thing: train strict 0.651 -> 0.894 while holdout
strict 0.500 -> 0.424, so the gap tripled from +0.151 to +0.470.

Note the holdout decline *on its own* is not significant — 33/66 vs 28/66, five
items, intervals [0.38, 0.62] and [0.31, 0.54] overlap. The overfitting
conclusion rests on the train/holdout **divergence**, which is large and
unambiguous, not on the holdout drop.

## 2. What degrades is conciseness, not reference

Epoch 1 -> epoch 2, on the holdout:

- referent 0.591 -> 0.606 (39 -> 40 items; one item, noise)
- sane 0.848 -> 0.758 (56 -> 50)
- **concise 0.788 -> 0.576 (52 -> 38)**

The overfit model still finds the right referent about as often. It pads. Having
memorized the training rewrites, on unseen turns it produces over-long output
that restates and elaborates. That is a specific and recognisable signature, and
it is the failure a length-based boundary check is best placed to catch.

## 3. The optimum is a step count, not an epoch count

Ordering every judged checkpoint by optimizer steps:

| steps | pairs | strict |
|---|---|---|
| 51 | 402 | 0.303 |
| **67** | **529** | **0.500** |
| 102 | 402 | 0.394 |
| 134 | 529 | 0.424 |
| 153 | 402 | 0.364 |

Both runs rise then fall, and the peak sits in the 67–102 step region regardless
of dataset size. Since a larger dataset means more steps per epoch, **more data
needs fewer epochs** — 529 pairs peaked at epoch 1 where 402 pairs peaked at
epoch 2. The practical rule is to checkpoint and judge by step count, not to
pick an epoch budget up front.

Caveat: the two runs differ in data as well as size, so the cross-run comparison
is suggestive rather than controlled. A clean test is one from-scratch run on a
frozen dataset with checkpoints every ~30 steps.

## 4. Boundary checks catch the wrong failures

`checkpass.py` on 529/ep1: three deterministic checks at the handoff
(unresolved first-person pronoun, fabricated entity, length drift).

| | judge correct | judge wrong |
|---|---|---|
| checks pass | 31 | **24** |
| checks escalate | 2 | 9 |

Escalation precision 0.818 — when a check fires it is nearly always right. But
leakage is 0.436 of everything that passed, because only 11 of 66 items trip any
check at all.

Of the 24 leaked items, **15 have a wrong referent while being sane and
concise** (11 of those passed every check). They are indistinguishable from
correct output by any surface property. Criterion failures are also positively
correlated — 51 failure instances across 33 items, 1.55 each, against the 0.395
an independence assumption predicts for the conjunction versus the 0.500
observed.

Conclusion: these checks verify that the *transformation happened*, not that it
was *correct*. Syntactic verification is exhausted; closing the leak needs a
semantic checker — a second stage that tests referent assignments against the
declared participant list and prior context.

## 5. Context cost is not flat

Generation on the holdout took 995s for 66 turns against 333s for the 66-item
train sample. conv_03 is processed in order and each turn resolves against the
whole conversation so far, so per-item cost climbs through the conversation
(141s for the first ten, 193s for items 50–60). The train sample is drawn from
many short conversations and stays cheap.

So a stage's inference cost scales with how much context its contract requires,
which is a design variable rather than a constant: cost per completed run
depends on the context each stage needs, not just the number of stages.

## 6. The hosted baseline wins, and what survives of the claim

`claude-haiku-5-5`, four worked exemplars in the prompt (spread across the
context-length range by `run_frontier_baseline.py`, so the baseline sees both an
opening turn and a deep-context turn), same 66 items, same judge:

| | referent | sane | concise | strict |
|---|---|---|---|---|
| specialist, 529/ep1 | 0.591 | 0.848 | 0.788 | **0.500** |
| haiku-5-5, 4-shot | 0.727 | 0.985 | 0.909 | **0.652** |

It wins on all three criteria, and the strict intervals ([0.38, 0.62] vs
[0.53, 0.76]) overlap, so the gap is suggestive rather than established — but it
is in the hosted model's favour and must be reported as such. Two things to be
careful about:

- **This is not a small-beats-large result and should never be written as one.**
  What the specialist does is close ~70% of the distance from the untrained base
  (0.152) to the hosted model (0.652) on 529 examples and ~2 GPU-hours, with the
  data and weights never leaving the machine. That fraction is the claim.
- **Convention leakage, not circularity.** The gold encodes a convention —
  expand "we" to named participants, keep everything else verbatim, leave
  unrecoverable references alone. The specialist learned it from 529 examples; a
  prompted baseline must infer it from four. The comparison is still valid (it is
  exactly the choice an organisation faces), but part of the remaining 0.152 gap
  may be convention transfer rather than capability. A `--shots 8` run would
  bound that, and is cheap.

The failure *modes* differ in a way that matters more than the levels. The
hosted model tends to leave a reference alone when unsure, which the
`unresolved` check catches locally. The specialist resolves confidently and
sometimes wrongly, which no local check catches — §4's 15 fluent-but-wrong
items. So the architecture conclusion is unchanged by losing the comparison: the
decisive check is non-local either way, and locality is what the paper claims.

## 7. Do two systems fail on the same items?

`error_overlap.py`, same 66 holdout items, referent criterion. This is the
question that decides whether a verifier is worth building: a gate only helps if
its errors are independent of the generator's.

| pair | both wrong | expected | ratio | P(>=both) |
|---|---|---|---|---|
| baseline x phi | 20 | 18.8 | 0.93–1.06 | 0.358 |
| baseline x haiku | 15 | 12.5 | 1.20 | 0.118 |
| **phi x haiku** | **11** | **7.4** | **1.49** | **0.040** |

And within the fine-tuned family (402 and 529 runs, four checkpoints): every
pair overlaps at **1.56–1.67x chance, all p < 0.001**, while the untrained base
sits at 0.93–1.06x against all of them (p > 0.35).

Three conclusions, in order of how much they matter.

### 7.1 The shared error core comes from the training corpus, not the base model

If the correlation were inherited from Phi-3.5-mini's pretraining, the untrained
base would share it. It does not. Fine-tuning on this corpus is what creates the
common error mode.

Caveat on power: the baseline is wrong on 46/66, and when one set is that large
the overlap ratio is mechanically capped (max 1.43 against phi), so this is
attenuated rather than cleanly established. The 1.0 vs 1.6 contrast is the
signal; do not state it as proven independence.

**Design consequence.** A verifier fine-tuned on the same 529 pairs probably
inherits the core and adds cost for nothing. A verifier trained on different
signal — negatives the generator never saw, a discriminative objective, or a
different architecture entirely (an encoder-only cross-encoder in an NLI
framing) — is not doomed by sharing the base model. The correlation lives in the
data, so change the data.

### 7.2 Independent verification has real headroom

Of the specialist's 27 referent errors, **haiku gets 16 right**; only 11 are
shared. In the other direction, phi gets 7 of haiku's 18 errors right.

An oracle that ran phi and deferred to haiku wherever phi was wrong would reach
**0.833 referent accuracy (55/66)** against phi's 0.591. That is an upper bound
and not achievable — it assumes a checker that already knows when phi is wrong,
and any real checker brings its own false positives — but it bounds the prize,
and the prize is large. The gate is worth building.

### 7.3 The hosted model's advantage is not statistically established

Exact McNemar on the strict verdict, phi vs haiku:

| | count |
|---|---|
| both correct | 25 |
| haiku only | 18 |
| phi only | 8 |
| neither | 15 |

**p = 0.076, two-sided.** Haiku scored higher on every measure and the direction
is unambiguous, but at n=66 the paired test falls just short of conventional
significance, so the *size* of the gap is not pinned down. Report it that way:
not "no difference" (the evidence points one way), and not a settled margin
either.

### 7.4 Delegability is a property of the model-and-check pair, not the stage

The `unresolved` check alone (scan the output for ten first-person pronouns —
the only one of the three computable without `val.jsonl`), run on each system's
predictions:

| | fires | referent errors | caught | leakage on this check |
|---|---|---|---|---|
| specialist 529/ep1 | 5/66 | 27 | **4 (15%)** | 0.377 |
| haiku-5-5 4-shot | 17/66 | 18 | **9 (50%)** | 0.184 |
| untrained base | 42/66 | 46 | 34 (74%) | 0.500 |

The cheapest conceivable check catches half the hosted model's referent errors
and 15% of the specialist's. So the same stage with the same check is far more
delegable under one model than another.

The mechanism, corrected. It is NOT that haiku knows when to abstain. On all
eight flagged items the PARTICIPANTS block enumerated the names, so "we" was
recoverable without even reading the conversation -- haiku simply did not
comply, most plausibly over-extending the instruction that leaves idiomatic
"you" alone. So this is convention failure, not calibrated hedging.

But an incompletely learned convention fails VISIBLY: the pronoun is still
there and a free check sees it. The specialist learned the convention perfectly
and therefore produces output that is well-formed, brief and wrong.
**Learning a stage's conventions is part of what makes a model's errors
invisible; fine-tuning buys accuracy at the cost of the supervision signal.**

Threat to this: if haiku's visible failures are an artifact of a 4-shot prompt,
then 8 shots should raise compliance and lower its escalation rate toward the
specialist's, shrinking the catchability gap. `--shots 8` tests it directly and
has not been run. Until it is, the catchability result is measured but its
mechanism is provisional.

Consequence for stage design: the right model for a stage depends on whether its
failure mode is catchable there, not on accuracy or price alone. A cheap model
with invisible errors can cost more in supervision than a dearer one whose
errors announce themselves.

Caveats. One check of three; `fabricated` and `drift` need `val.jsonl`, which is
not in this repo. And haiku's 17 fires cannot be cleanly split between epistemic
hedging and simple convention failure — a 4-shot prompt may not convey "always
expand *we*" — which inspecting those items would settle.

### 7.6 The judge accepted non-resolution, and it was not evenly distributed

Hand-checking the judge's verdicts turned up a systematic error, not scattered
disagreement. On nine items the judge scored an output fully correct while a
first-person pronoun survived, reasoning in several cases that the omission was
minor.

It is not minor. The stage's deliverable is a self-contained rewrite; the next
stage works without the conversation; a surviving pronoun is recoverable only
from the conversation. Such an output has not performed the stage at all. The
judge was assessing the sentences as English, with no model of what they were
for -- the same failure mode as the boundary checks in section 4, one level up.

All nine were confirmed by hand as genuine non-resolutions (8 haiku, 1
specialist). Enforcing the contract the stage was specified with:

| scoring | specialist | haiku | gap | paired test |
|---|---|---|---|---|
| as judged | 0.485 | 0.652 | +0.167 | p = 0.052 |
| **contract-enforced** | **0.485** | **0.530** | **+0.045** | **p = 0.65** |

The hosted model's advantage does not survive. It was substantially an artifact
of being rewarded for hedging: haiku declines to resolve when unsure, the judge
read that as "did not pick the wrong referent," and eight items were credited.
The specialist, trained to always commit, was credited once.

Knock-on: the base-to-hosted sovereignty figure becomes 0.106 -> 0.485 -> 0.530,
so the specialist closes **89%** of the distance rather than 70%.

Two cautions, both of which belong in any write-up:

- This is a post-hoc rescoring that favours the author. It is defensible only
  because the resolution requirement predates the experiment (it is in the stage
  system prompt) and because all 66 gold answers satisfy it -- not because of
  what it does to the comparison. Report both rows, always.
- Every rate in this file comes from that judge. The bias runs one way, toward
  accepting contract violations, so leakage and the criterion rates all carry
  it. The correction does not invalidate them; it does mean the judge is not a
  neutral instrument and hand adjudication was load-bearing rather than a
  formality.

### 7.5 A six-item hard core, and two oddities in it

Wrong in all four fine-tuned checkpoints **and** in haiku:

`cv3_13  cv3_17  cv3_23  cv3_24  cv3_43  cv3_45`

Every system tried, including a frontier model, fails these. They are the prime
suspects for **gold errors** rather than model errors, and hand-checking six
items is cheap.

Two of them — **cv3_13 and cv3_45** — the *untrained* base scored correct on
referent. That turned out to be an artifact, not insight: the base left the
pronouns in place, and the judge scored non-resolution as not-wrong (see 7.6).
Under contract enforcement it fails them too.

**Correction:** an earlier version of this section said hand-checking the six
found no gold errors. That is not what happened -- the check was attempted
without the surrounding conversation (val.jsonl was not available at the time)
and could not be settled. The observation that was made is weaker and still
useful: several of these look like items where the referent is underdetermined
by the context and either reading would carry little downstream consequence. That is a
separate and useful finding: **not all leakage costs the same.** A wrong referent
that changes who is accountable matters; one between two near-coextensive
descriptions does not. So 0.436 probably overstates the supervision burden, and
a severity-weighted leakage measure is the right instrument for the next study.

Note also the clustering in the larger 17-item checkpoint core: cv3_13–24 and
cv3_43–50 are two contiguous stretches, not scattered items. Something about
those passages defeats every checkpoint, which points at a referent chain or a
participant introduction rather than 17 independent difficulties.

### 7.7 Full check picture, all three checks, all three systems

With `val.jsonl` in hand, `checkpass.py` runs properly on every system:

| | auto-pass | escalation | leak\|pass | esc. precision | reviews | bad shipped |
|---|---|---|---|---|---|---|
| specialist 529/ep1 | 0.833 | 0.167 | **0.436** | 0.909 | 11 | **24** |
| haiku-5-5 4-shot | 0.712 | 0.288 | **0.255** | **1.000** | 19 | **12** |
| untrained base | 0.258 | 0.742 | 0.588 | 0.939 | 49 | 10 |

(Precision and the leak column are contract-enforced; the checks fired on all
eight of haiku's pronoun-survivors, which the judge had scored as passes, so
enforcing the contract converts haiku's 8 "false alarms" into true catches.)

**Every one of haiku's 19 escalations was a genuine failure.** Zero false
alarms. The checks are not weak instruments -- the specialist simply gives them
almost nothing to fire on, because its errors have no surface signature.

The deployment trade, stated plainly: eight further reviews per 66 items buys
twelve fewer bad outputs shipped. Favourable in nearly any application, and the
opposite of what per-item inference cost would suggest.

### 7.8 The contract has an abstention clause, and the rubric had no slot for it

The stage system prompt says: "If a reference has no recoverable antecedent,
leave it exactly as it surfaced -- never guess." So abstention is contractually
sanctioned, and it is free to detect (a surviving pronoun).

But the rubric had two outcomes where the contract implies three: **resolved,
abstained, wrong.** An abstention should route to a person, not score as a pass
and not score as a failure. The judge collapsed three into two and chose pass.

Design rule for the next pipeline: a stage with an abstention clause needs an
explicit escalation path, or abstention silently becomes success. This is also
the cleanest statement of why the checks matter -- they are the escalation path
the rubric lacked.

Note the clause does not rescue the eight: gold resolves a pronoun on all 66
items, so the curator judged every reference recoverable, and hand-checking
confirmed each of the eight had a recoverable antecedent.

### 7.9 Decomposed: the specialist wins the checkable part, loses the rest

The strict comparison is a wash once the contract is enforced -- 26 referent
failures for haiku against 28 for the specialist. The decomposition is the
finding. The stage asks for two different things:

- **convention**: expand first-person pronouns to the named participants, who
  are enumerated in the prompt
- **judgement**: work out which person or proposal an ambiguous reference means

| | convention (pronoun expanded) | judgement (right referent, both complied, n=47) |
|---|---|---|
| specialist 529/ep1 | **5 failures** | 14 wrong (0.298) |
| haiku-5-5 4-shot | 17 failures | **9 wrong (0.191)** |

**The specialist is ~3x better at the component a ten-word regex verifies for
free, and ~1.5x worse at the component no boundary check can touch.**

So what 529 examples bought was convention compliance -- the mechanical part,
where the answer is printed in the prompt. They did not buy referential
judgement. For delegability that is the worst available allocation of effort:
it went into the sub-task a free check already covers, and the expensive
sub-task got no better.

Three consequences.

1. **It bears on the scaling question.** If 529 examples bought convention
   rather than judgement, more of the same data may buy more convention and
   still not buy judgement. Any scaling experiment should measure the two
   components separately rather than one strict rate -- a rising strict rate
   could be pure convention.

2. **The two systems are complementary along the checkability seam.** The
   specialist is strong where checks work; haiku is strong where they do not.
   That is the concrete case for a gate, replacing the hopeful one in 7.2.

3. **The thesis, applied reflexively, says cut this stage again.** Convention
   application and referent selection differ in exactly the property the thesis
   cares about, so they belong in separate stages: the first with a
   deterministic gate, the second with semantic adjudication. This is the
   framework producing an architectural decision about its own test case.

Note this also retires the contaminated 16-of-27 figure in 7.2: that count used
the judge's referent verdict, which scored non-resolution as not-wrong. Under
contract enforcement the overlap analysis should be re-run with
`--criterion` on an enforced field.

### 7.10 Blind judge audit: the judge enforces a stipulation

Fifteen items drawn at random (seed 20261130) from the holdout, excluding the
six hard-core items: 10 the judge scored referent-wrong and 5 it scored
referent-correct, shuffled with the verdict withheld, specialist output only.
Controls included on purpose -- if every item shown is one the judge called
wrong, "defensible, actually" is the verdict that flatters the author's model.

| | expert: wrong | expert: acceptable |
|---|---|---|
| judge said wrong | 8 | **2** |
| judge said correct | **0** | 5 |

Agreement 13/15 = 86.7%. **False-error rate 2/10 = 0.200**, Wilson [0.057,
0.510]. **Miss rate 0/5 = 0.000**, Wilson [0.000, 0.430].

The false errors are not noise. Both are cases where the specialist resolved a
first-person plural to **Meridian Systems** -- the organisation -- where gold
expands to the five named participants. Split the drawn errors by that:

| of the 10 judge-wrong items | n | expert says acceptable |
|---|---|---|
| used the superset (organisation) reading | 5 | **2 (40%)**, Wilson [0.12, 0.77] |
| did not | 5 | **0 (0%)**, Wilson [0.00, 0.43] |

Every false error is a superset reading. So the judge is enforcing gold's
convention as though it were semantics.

**And the convention is a stipulation, not a fact.** "We have thought it
through -- my SVP drew up a draft we can work from" is ordinary and true, so a
corporate "we" can denote the organisation as agent rather than the bodies in
the room. More: the superset reading is **truth-preserving** -- it contains
whatever subset was meant, so it is never false, only less specific, where the
five-participant expansion is specific but can be flatly wrong. A downstream
consumer might reasonably prefer "never false, sometimes coarse". Gold chose
otherwise, and that choice was never argued for.

### 7.11 What this licenses, and what it does not

Applying the superset-conditional rate to superset errors only:

| | referent accuracy as judged | corrected |
|---|---|---|
| specialist | 0.591 | ~0.688 |
| haiku | 0.727 | ~0.776 |

**Do not publish the corrected figures as results.** n = 5 per sub-bucket and
the Wilson interval on the 40% runs [0.12, 0.77]. What is defensible:

- report the audit, its design, and the two rates with intervals
- state that both models' referent rates are **lower bounds**, for the same
  reason and in the same direction
- state that the specialist/haiku comparison is unaffected in direction (it uses
  the superset reading in 59% of its errors against haiku's 44%, so correction
  helps it slightly more, and the gap was not significant to begin with)

**Note the two judge biases run opposite ways and are both real:**

1. **Lenient on non-resolution** (§7.6): nine items where it accepted an
   unperformed stage as a minor omission. The rubric never asked "was the job
   done".
2. **Over-strict on referent choice** (here): it penalises a defensible
   alternative convention, 20% of the time overall and 40% on superset readings.

Neither is noise, both are specification failures rather than model failures,
and together they are the clearest evidence in this study that an LLM judge is
an instrument requiring its own validation rather than a measuring stick.

### 7.12 Three failure types no check and no judge looks for

Surfaced by the same audit:

- **Reference erasure.** cv3_32: the specialist's only change in 432 characters
  was "Our" -> "The". That removes the reference instead of resolving it, and it
  *satisfies* the `unresolved` check, which only asks whether a first-person
  pronoun is present. Checked across the holdout, this is 1 item of 66 -- entity
  tokens gained per first-person pronoun removed is 2.10 for the specialist
  against gold's 2.88 and haiku's 3.64 -- so it is not a systematic confound and
  the 95.4% convention figure stands. The specialist's lower ratio is the
  superset choice showing up in token counts, not erasure.
- **Reference creation.** cv3_07: having substituted "Meridian Systems", the
  specialist then wrote "getting ahead of itself" -- a new unresolved reference
  the substitution produced. Neither the checks nor the judge look for
  references the rewrite introduces.
- **Verbatim no-op.** cv3_36: pred byte-identical to source, 96 characters.
  Scored referent-wrong, correctly, but by accident -- nothing in the rubric
  asks whether the stage ran.

## Open

- **Hand-check the six-item hard core.** Still outstanding. `HANDCHECK_golds.md`
  now carries the full transcript plus all three systems' outputs per item, which
  is what the first attempt lacked. 6 of 66 items, so three mislabels would move
  the headline by ~4 points.
- Semantic checking pass, to attack the 15-item wrong-referent class.
- `checkpass.py` on `haiku_judged.json`, plus McNemar on the paired items, to
  test whether the two systems fail on the *same* items or different ones. The
  judged file is on the training machine and needs pushing.
- `--shots 8` baseline run, to bound convention transfer (above).
- One from-scratch run on a frozen dataset, checkpointed by step, to replace the
  confounded cross-run step comparison.
- Rotating holdout across conversations: n=66 gives +/-0.12, which is the main
  limit on every number above.
