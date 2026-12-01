# Audit verdicts as reported (blind)

Seed 20261130. Order is deterministic; this file records Josh's verdicts as they
come in, before unblinding.

| sample | uid | verdict | note |
|---|---|---|---|
| 1 | cv3_49 | VAGUE | leans to the five in the room (board wants a recommendation from them), but unclear. Superset reading is the safe one. |
| 2 | cv3_07 | VAGUE + miss | Marcus's intent is probably the people in the room; Meridian Systems is the safest under vagueness. But the specialist left a new "itself" unresolved after substituting — a genuine miss. |
| 3 | cv3_28 | VAGUE / sufficient | gold right; specialist's "the cost model" may resolve sufficiently for downstream use where "the model" would not. |
| 4 | cv3_15 | WRONG | gold right — Diana is the one Marcus addresses. Specialist said Claire. Plainly false. |
| 5 | cv3_02 | | |
| 6 | cv3_50 | | |
| 7 | cv3_40 | | |
| 8 | cv3_53 | | |
| 9 | cv3_36 | | |
| 10 | cv3_62 | | |
| 11 | cv3_27 | | |
| 12 | cv3_32 | | |
| 13 | cv3_20 | | |
| 14 | cv3_35 | | |
| 15 | cv3_09 | | |

## Standing observation from items 1-2

Under referential vagueness the superset resolution ("Meridian Systems") is
truth-preserving: it contains whatever subset was meant, so it is never false,
only less specific. Gold's convention (expand to the five named participants) is
more specific but can be flatly wrong. That makes gold's rule a *stipulation*
rather than a semantic fact, and arguably not the best available one. A
downstream consumer may prefer "never false, sometimes coarse" over "specific,
sometimes wrong" -- which is a convention choice the architect makes, not a
model capability.
