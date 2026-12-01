# The four-stage study: design, measurement, and what it costs

## Why this corpus

The US Consumer Financial Protection Bureau publishes its consumer complaints
database under CC0. Each record carries a consumer-written narrative and an
official classification assigned by agency staff: **Product → Sub-product →
Issue**, nested, so each level's legal output space is fixed by the level above.

Four properties make it the right test bed, and the fourth is the reason to use
it rather than anything else:

1. **Human-written input.** Fixes the main external-validity gap in the pilot,
   whose examples were machine-generated with hand-curated answers.
2. **Human-assigned labels -- by the filer, not by staff.** Verified against
   three CFPB sources: the field reference ("identified by the consumer"), the
   data page ("preserves the specific products and issues the consumer selected
   when they submitted their complaint"), and the complaint form's published
   option lists, where the filer picks product, then sub-product, then issue,
   then sub-issue. An earlier version of this file wrongly said agency staff
   assign them.
   **The design absorbs this by changing the target rather than the corpus.**
   The quantity to predict is *the filer's own classification*, not a corrected
   version of it. Then the label is ground truth by definition of the task,
   nothing needs adjudicating, and the task is the real one a triage system
   faces: route complaints as filed. Filers do misfile, so a bounded hand-check
   of ~50 records estimates how often a filing is idiosyncratic and that is
   reported as a ceiling on achievable accuracy -- never folded into the labels.
3. **Clerical work that is actually staffed.** Complaint intake is a real job, so
   escalation rate maps onto a real staffing question rather than a hypothetical.
4. **The stages differ in check locality, and the agency publishes what makes
   two of the checks free.** Because the option lists are public and nested, "is
   this label legal" and "is it legal *given the parent label*" are
   set-membership tests costing nothing. The decisive check -- does this match
   what the filer chose -- requires the filer, so it is non-local **by
   construction** rather than by accident. That is what makes the study a test
   of the thesis rather than a demonstration of it.

## The design

Hold the model constant; vary only the architecture.

- **Arm A (decomposed):** four stages, each with a declared input, a declared
  deliverable, and boundary checks. Stage *n* consumes stage *n−1*'s output.
- **Arm B (monolith):** the same model, same prompt budget, asked for the whole
  classification in one pass.

Because the model is identical across arms, any difference is architecture. This
is the thing the pilot could not show: one stage proves nothing about a pipeline.

Secondary arm, if time allows: a small fine-tuned specialist per stage against
the same hosted model, which is the sovereignty comparison rather than the
architecture one. Keep the two questions separate in the write-up — blurring
them is the error the pilot write-up had to be corrected for.

## The prediction being tested

Leakage tracks **how much a check needs to know**, not how fine-grained the
category is. These two normally run together and come apart here:

| stage | output space | decisive check needs | predicted |
|---|---|---|---|
| narrative → Product | ~21 categories, coarse | the narrative alone | low leakage |
| Product → Sub-product | medium, constrained by parent | narrative + parent label | low–moderate |
| → Issue | fine, many values | narrative + both parents + taxonomy semantics | moderate |
| *free-text restatement* (control) | unbounded | the whole record | high leakage |

The naive prediction — leakage rises monotonically with granularity — and the
thesis prediction agree on stages 1–3 and disagree on the control: an *easy*,
coarse restatement whose check is non-local should leak more than a *fine*
classification whose check is local. If granularity wins there, the thesis is
wrong and I would rather find that out in December than at the podium.

## What the pilot taught, that this design must absorb

Five things surfaced in the pilot that would have silently corrupted this study
if they had gone unnoticed. Finding them on 66 items instead of on thousands is
what the pilot was for.

**1. Measure components, not one strict rate.** The pilot's stage asked for two
different things — apply a convention, and exercise judgement — and the
specialist was ~3x better at the first and ~1.5x worse at the second while the
strict rate looked like a single number. A rising strict rate can be pure
convention compliance. So every stage here reports its components separately:
in-taxonomy compliance (is the label a legal value) apart from correctness (is
it the right legal value). These are different skills with different
checkability and they must not be summed.

**2. Score three outcomes, not two.** The pilot's contract permitted abstention
("if a reference has no recoverable antecedent, leave it as it surfaced") while
its rubric had only pass/fail — so abstention scored as success, on nine items.
Every stage here scores **correct / abstained / wrong**, and abstention routes
to the escalation queue rather than to either score column. A stage that may
abstain needs an explicit escalation path or abstention silently becomes
success.

**3. Do not trust a single judge's rubric.** The pilot's LLM judge made a
*systematic* error, not scattered noise: it read an unperformed stage as a minor
omission because it was assessing sentences as English with no model of what
they were for. Mitigation here is structural: the CFPB labels are assigned by
agency staff, so accuracy is exact match against a human label and needs no
model judge at all. Where a judge is still used (error-type categorisation), it
runs on a stratified subsample with hand adjudication, and the write-up reports
whether disagreements were scattered or systematic.

**4. Weight leakage by severity.** Hand-checking the pilot's hard-core items
found no gold errors — instead they were cases where the referent was
underdetermined and either reading carried little downstream consequence. So raw
leakage overstates the supervision burden. Here, leakage is reported both raw
and weighted by whether a misclassification changes the downstream routing of
the complaint, which is the consequence that actually costs something.

**5. Give the baseline a fair exemplar budget, and show the sensitivity.** The
pilot's hosted baseline got four exemplars and under-complied with the
convention; whether that was capability or under-prompting is still open, and
one run cannot tell. Every hosted arm here runs at two exemplar budgets, and
the gap between them bounds how much of any result is convention transfer.

## What gets measured

Per stage and end-to-end, per `design/METRICS.md`:

- accuracy against the staff label, with Wilson intervals
- auto-pass rate, escalation rate, **leakage** (wrong *and* passed every check),
  escalation precision
- threshold sweeps rather than one tuned operating point (`results/checkpass.py`
  already does this for the pilot)
- cost per completed case, not per token, since context requirements differ by
  stage (pilot: holdout generation took 995s for 66 turns against 333s for a
  66-item train sample, because each turn carries the whole prior conversation)
- **adjudication time**: minutes of expert attention per 100 items per stage, and
  what share of that attention the machine's own flags direct correctly. This is
  the occupational measure and the pilot only has it anecdotally (6 of 9 errors
  self-flagged).

### Boundary checks, by stage

The existing checks (`checkpass.py`) are text-rewrite checks and do not transfer
directly. For classification the local checks are:

- **content-word retention**: do the source's content words survive, minus the
  licensed substitutions? Deterministic, local, free, and absent from the pilot's
  check set -- which is why a dropped "I think" and an "Our" -> "The" erasure both
  passed every check and the judge. Add it before anything else.
- **in-taxonomy**: is the emitted label a legal value at this level?
- **parent-consistent**: is it legal *given the parent label*? (free, and the
  nesting is why)
- **abstention**: did the stage decline rather than guess?
- **margin**, if logprobs are available: top-1 vs top-2 separation

The first two are fully local and nearly free, which is the interesting part: the
nested taxonomy makes a strong local check *available by construction*. If the
thesis is right, those stages should be the ones that deploy.

## Materials budget

Rough, and deliberately itemised, because "what does this cost" is part of the
paper's argument.

| item | estimate |
|---|---|
| corpus | $0 (CC0, bulk download) |
| labels / gold | $0 (already assigned by agency staff) |
| hardware | $0 marginal (RTX 3080 already owned) |
| electricity | ~$5–10 (≈60–80 GPU-hours at ~320W, NJ residential rates) |
| hosted-model calls, both arms | ~$5–15 |
| hosted-model semantic checker, if used | ~$5 at Haiku prices; ~$50 at Sonnet prices |
| storage | negligible (<5 GB) |
| **total** | **~$15–40, or ~$70–90 with a Sonnet-class checker throughout** |

Working for the hosted-call line, so it can be checked rather than believed: a
2,000-item holdout gives roughly ±0.02 intervals. Arm A is 4 calls per item
(8,000 calls) at ~2,000 input and ~50 output tokens; Arm B is 1 call per item at
~3,000 input. At Haiku 5.5's $0.10/$0.50 per million that is ~$1.80 + ~$0.70.
Triple it for reruns, prompt iteration and threshold sweeps and it is still under
$10. A Sonnet-class pass over the same volume is ~20–30× that, which is why the
semantic checker is the one line item that could reach three figures — and why
the first thing to try is whether the free parent-consistency check does the job.

**No new equipment, no commissioned training data, and the only recurring cost
is tens of dollars.** The cost that is not on this table is mine: stage and
contract design, data preparation, per-stage check design, four training runs
with step-wise checkpointing if the specialist arm runs, and the adjudication
timing itself. Realistically 40–80 hours. That asymmetry *is* the occupational
finding — the binding input is expert time, not capital — so the budget belongs
in the paper, not just in the repo.

## Threats to this design

- **Label noise in the gold.** Staff assignments are not infallible, and
  disagreement between a model and a staff label is not automatically a model
  error. Mitigation: hand-adjudicate a stratified subsample and report an
  estimated gold error rate alongside accuracy, rather than treating staff labels
  as ground truth without qualification.
- **Narrative redaction.** Published narratives are scrubbed (`XXXX`), which may
  remove exactly the entities a reference-style check would need. Measure how
  often, and report it; it may itself be a locality finding.
- **Selection into the narrative field.** Only a subset of complaints include a
  published narrative, and that subset is not random. State the population the
  results generalise to.
- **Arm B prompt quality.** The monolith must get a fair prompt, with the same
  exemplar budget as Arm A's stages combined. A weak monolith is the first thing
  a reviewer will attack, and rightly.
