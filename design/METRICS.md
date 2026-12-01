# Metrics

Two families. The first describes a stage as a model; the second describes a
stage as a piece of work someone used to do. The second family is what makes
this a labor argument rather than a benchmark.

## Stage quality (per stage, against gold)

Judged by an LLM judge against gold labels fixed in advance, with human
adjudication on disagreements. The judge is not one of the models under
comparison.

- **referent accuracy** (this stage specifically) — for every reference the gold
  resolves, does the prediction resolve it to the same entity.
- **sane** — is the output grounded in the input, with nothing fabricated.
- **concise** — does the output resolve what gold resolves, without padding.
- **all-three** — the strict conjunction. This is the number to lead with; the
  component rates explain *how* a stage fails, not whether it passed.

Every rate is reported with a Wilson 95% interval (`results/summarize.py`).
With a 66-item holdout, a point estimate alone invites over-reading.

## Stage deployability (per stage, the labor-relevant family)

Accuracy says how often a stage is right. These say whether anyone can use it
without checking every item by hand.

- **auto-pass rate** — fraction whose output satisfies the stage's boundary
  checks and moves on untouched.
- **escalation rate** — fraction the checks reject and route to a human
  reviewer or a larger model.
- **leakage** — fraction that is wrong *and* passed the checks. The dangerous
  number. If leakage is near zero, review-only supervision is safe and human
  time per run collapses to `escalation rate x review time`. If leakage is
  material, someone must spot-check everything and the saving evaporates.
  Leakage, not accuracy, is what bounds the architecture.
- **escalation precision** — of escalated items, how many were genuinely
  wrong. Lower stakes than leakage: a false alarm costs a glance at a report,
  not a re-adjudication.

## Pipeline economics

- **cost per completed run**, not cost per token. A decomposed workflow is n
  calls plus retries on escalation, so the per-call ratio understates the
  comparison against a monolith. This is the number an organization budgets.
- **deployment locus** — local hardware vs third-party cloud.
- **data exposure** — whether task content leaves the organization. For some
  actors (regulated industries, public bodies) this is a gate rather than a
  gradient: the frontier option is unavailable at any price.

## Error propagation

Pipelines compound: misclassify an upstream stage and every downstream label is
wrong by construction. Report both

- **per-stage accuracy** (conditioned on correct input), and
- **end-to-end accuracy** (the whole pipeline on raw input),

since the gap between them *is* the propagation cost. A monolith holding the
whole problem in one context can sometimes recover from an early mistake that a
pipeline passes along; that advantage is real and should be measured, not
argued away.
