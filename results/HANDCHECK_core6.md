# Hand-check: the six-item hard core

Wrong in all four fine-tuned checkpoints **and** in Haiku 5.5. For each item:
the curated gold, then what each system produced, then the judge reasoning.

For each one, answer one question: **is the gold right?**

---

## 1. cv3_13  (untrained base got this RIGHT - check first)

**GOLD (your curated answer)**

> Let Claire ask a question that might reframe this. Diana, when Diana says "autonomous unit with its own product ownership," what specifically would the autonomous unit own? Are Claire, Victor, Diana, Marcus, and Lena talking about carving off an existing product line, or building something new?

**untrained base** — referent correct

> [Claire]: Let me ask a question that might reframe this. Diana, when you say "autonomous unit with its own product ownership," what specifically would they own? Are we talking about carving off an existing product line, or building something new?

**specialist (529/ep1)** — referent WRONG

> Let Claire ask a question that might reframe this. Diana, when Diana says "autonomous unit with its own product ownership," what specifically would the Hyderabad engineering center own? Are Meridian Systems and Vertex Solutions talking about carving off an existing product line, or building something new?

**Haiku 5.5** — referent WRONG

> Diana, when Diana says "autonomous unit with the Hyderabad engineering center's own product ownership," what specifically would the Hyderabad engineering center own? Are Meridian Systems talking about carving off an existing product line, or building something new?

**Judge reasoning (on the specialist):**

> GOLD resolves "they" (own) as the autonomous unit and "we" (talking about) as the participants (Claire, Victor, Diana, Marcus, Lena); PRED instead substitutes "Hyderabad engineering center" and fabricates "Meridian Systems and Vertex Solutions" as the ones talking, which is an invented/incorrect referent not grounded in the context (Vertex Solutions isn't part of this internal discussion).

---

## 2. cv3_45  (untrained base got this RIGHT - check first)

**GOLD (your curated answer)**

> Diana, Claire is responsible for managing the board, and Claire is comfortable presenting a phased approach if the reasoning is sound. The board wants a recommendation, not necessarily an aggressive timeline. The board wants to know Claire, Victor, Diana, Marcus, and Lena have thought the offshore proposal through.

**untrained base** — referent correct

> Claire, as the CEO, I am responsible for managing the board, and I am comfortable presenting a phased approach if the reasoning is sound. The board is looking for a well-considered recommendation, not necessarily an aggressive timeline. They want to understand that we have thoroughly thought through the proposal.

**specialist (529/ep1)** — referent WRONG

> Diana, Claire is responsible for managing the board, and Claire is comfortable presenting a phased approach if the reasoning is sound. The board wants a recommendation, not necessarily an aggressive timeline. The board wants to know Meridian Systems has thought this through.

**Haiku 5.5** — referent WRONG

> Diana, Claire Nguyen is responsible for managing the board, and Claire Nguyen is comfortable presenting a phased approach if the reasoning is sound. The board wants a recommendation, not necessarily an aggressive timeline. The board wants to know Meridian Systems has thought the Hyderabad engineering center proposal through.

**Judge reasoning (on the specialist):**

> GOLD resolves "we've thought this through" to the specific group of leaders (Claire, Victor, Diana, Marcus, Lena), but PRED substitutes 'Meridian Systems' as a whole, which is a different, broader referent than the named individuals, so the final reference is incorrect.

---

## 3. cv3_17

**GOLD (your curated answer)**

> This isn't about holding components. This is about institutional knowledge. The integration layer has seventeen undocumented edge cases that Marcus's team discovered during the reliability incident. The documentation doesn't capture the seventeen undocumented edge cases because the seventeen undocumented edge cases are embedded in how Marcus's team thinks about the system. Diana can't transfer institutional knowledge in a Confluence page.

**untrained base** — referent WRONG

> Marcus: This isn't about holding components. The integration layer has seventeen undocumented edge cases that we discovered during the reliability incident. The documentation doesn't capture them because they're embedded in how the team thinks about the system. You can't transfer that in a Confluence page.

**specialist (529/ep1)** — referent WRONG

> Handing the data integration layer to a brand-new team in another country isn't about holding components. Handing the data integration layer to a brand-new team in another country is about institutional knowledge. The data integration layer has seventeen undocumented edge cases that Meridian Systems discovered during the reliability incident. The documentation doesn't capture the seventeen undocumented edge cases because the seventeen undocumented edge cases are embedded in how the team thinks about the system. You can't transfer the seventeen undocumented edge cases in a Confluence page.

**Haiku 5.5** — referent WRONG

> The handoff isn't about holding components. The handoff is about institutional knowledge. The data integration layer has seventeen undocumented edge cases that Marcus's team discovered during the reliability incident. The documentation doesn't capture them because they're embedded in how the team thinks about the system. You can't transfer that institutional knowledge in a Confluence page.

**Judge reasoning (on the specialist):**

> 

---

## 4. cv3_23

**GOLD (your curated answer)**

> Everything is solvable in principle. Victor is asking whether Claire, Victor, Diana, Marcus, and Lena have thought through the governance model in practice. Because "Claire, Victor, Diana, Marcus, and Lena will figure it out" is not a governance model.

**untrained base** — referent WRONG

> [Victor]: Everything is solvable in principle. I'm asking whether we've thought through it in practice. Because "we'll figure it out" is not a governance model.

**specialist (529/ep1)** — referent WRONG

> Everything is solvable in principle. Victor is asking whether Meridian Systems has thought through the governance model in practice. Because "we'll figure it out" is not a governance model.

**Haiku 5.5** — referent WRONG

> Everything is solvable in principle. I'm asking whether Victor and the rest of the group have thought through it in practice. Because "we'll figure it out" is not a governance model.

**Judge reasoning (on the specialist):**

> GOLD resolves "we" as the group of five named participants (Claire, Victor, Diana, Marcus, Lena), while PRED resolves it to 'Meridian Systems' as an organization, a different referent. Additionally, PRED fails to resolve the second 'we'll figure it out' quote, leaving it unresolved unlike GOLD.

---

## 5. cv3_24

**GOLD (your curated answer)**

> Diana isn't saying "Claire, Victor, Diana, Marcus, and Lena will figure it out." Diana is saying Meridian Systems would define the governance model as part of the implementation plan, before launch. Defining the governance model as part of the implementation plan before launch is standard practice for any new organizational structure.

**untrained base** — referent WRONG

> [Diana]: I'm not saying "we'll figure it out." I'm saying we would define the governance model as part of the implementation plan, before launch. That's standard practice for any new organizational structure.

**specialist (529/ep1)** — referent WRONG

> Diana is not saying "we'll figure it out." Diana is saying Meridian Systems would define the governance model as part of the implementation plan, before launch. Defining the governance model as part of the implementation plan, before launch, is standard practice for any new organizational structure.

**Haiku 5.5** — referent WRONG

> Diana Reeves is not saying "we'll figure it out." Diana Reeves is saying Meridian Systems would define the governance model as part of the implementation plan, before launch. Defining the governance model as part of the implementation plan, before launch, is standard practice for any new organizational structure.

**Judge reasoning (on the specialist):**

> GOLD resolves "we" in "we'll figure it out" to the specific group of people (Claire, Victor, Diana, Marcus, Lena), but PRED leaves it unresolved as "we", missing that referent substitution; the rest of the resolutions match.

---

## 6. cv3_43

**GOLD (your curated answer)**

> A phased approach with genuine decision gates. Phase one: a six-month scoping period where Claire, Victor, Diana, Marcus, and Lena do the organizational design, the governance charter, the knowledge documentation Marcus is worried about, and a realistic financial model with Lena's base-rate productivity assumptions. Phase two: a small pilot of five to eight engineers, not thirty, with a defined twelve-month evaluation window. Phase three: scale if and only if the pilot meets pre-defined success criteria. The success criteria should be set before Meridian Systems launches the pilot, not after.

**untrained base** — referent WRONG

> Phased approach with genuine decision gates. Phase one: a six-month scoping period where we do the organizational design, the governance charter, the knowledge documentation Marcus is worried about, and a realistic financial model with Lena's base-rate productivity assumptions. Phase two: a small pilot of five to eight engineers, not thirty, with a defined twelve-month evaluation window. Phase three: scale if and only if the pilot meets pre-defined success criteria. The criteria should be set before we launch, not after

**specialist (529/ep1)** — referent WRONG

> A phased approach with genuine decision gates. Phase one: a six-month scoping period where Meridian Systems does the organizational design, the governance charter, the knowledge documentation Marcus is worried about, and a realistic financial model with Lena's base-rate productivity assumptions. Phase two: a small pilot of five to eight engineers, not thirty, with a defined twelve-month evaluation window. Phase three: scale if and only if the pilot meets pre-defined success criteria. The criteria should be set before Merktion

**Haiku 5.5** — referent WRONG

> A phased approach with genuine decision gates. Phase one: a six-month scoping period where we do the organizational design, the governance charter, the knowledge documentation Marcus is worried about, and a realistic financial model with Lena's base-rate productivity assumptions. Phase two: a small pilot of five to eight engineers, not thirty engineers, with a defined twelve-month evaluation window. Phase three: scale if and only if the pilot meets pre-defined success criteria. The criteria should be set before we launch, not after.

**Judge reasoning (on the specialist):**

> GOLD resolves "we" (who does the scoping) to the specific named individuals (Claire, Victor, Diana, Marcus, Lena), while PRED substitutes the generic org 'Meridian Systems' instead, a different referent; also PRED ends in garbled/truncated text ('before Merktion'), which is not grounded/sane and breaks conciseness/completeness entirely.

---
