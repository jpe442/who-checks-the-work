# Verify: 8 Haiku items scored fully correct that kept a first-person pronoun

Each of these was scored correct on all three criteria (right referent, nothing
invented, nothing padded) while retaining a first-person pronoun. All 66 gold
answers contain none, so the stage contract required resolution here.

**For each one, answer: did Haiku actually fail to do the job, or is my flag wrong?**

A flag would be wrong if the surviving pronoun sits inside quoted or reported
speech, or if gold itself would have kept it. Otherwise the flag stands.

---

## 1. cv3_10 — survived: 'we'

**GOLD**

> Lena wants to bring some data to Marcus's point because Lena thinks the coordination concern is empirically measurable, and Claire, Victor, Diana, Marcus, and Lena should treat the coordination concern that way rather than relying on anecdote. Lena reviewed six academic and industry studies on distributed software engineering teams. The consistent finding is that distributed teams experience a fifteen to twenty-five percent increase in communication overhead in the first twelve to eighteen months. After the first twelve to eighteen months, overhead decreases but rarely reaches parity with co-located teams. The studies also show that the overhead is not evenly distributed—the overhead falls disproportionately on senior engineers and team leads, exactly as Marcus suggests. So the concern isn't speculative. The concern is well-documented.

**HAIKU**

> Lena Park wants to bring some data to Marcus Webb's point because the coordination concern is empirically measurable, and we should treat it that way rather than relying on anecdote. Lena Park reviewed six academic and industry studies on distributed software engineering teams. The consistent finding is that distributed teams experience a fifteen to twenty-five percent increase in communication overhead in the first twelve to eighteen months. After that period, overhead decreases but rarely reaches parity with co-located teams. The studies also show that the overhead is not evenly distributed. The overhead falls disproportionately on senior engineers and team leads, exactly as Marcus Webb suggests. So the coordination concern isn't speculative. The coordination concern is well-documented.

*judge said:* PRED correctly resolves Lena/Marcus names, 'that period' and the overhead pronoun references matching GOLD; it leaves 'we' unresolved (GOLD expands to the five named participants) but this is a minor omission not affecting core referents and PRED is still referentially aligned overall. Output is gro

---

## 2. cv3_11 — survived: 'we'

**GOLD**

> Lena, Diana appreciates the rigor, and Diana isn't going to dispute Lena's findings. But Diana would note that Lena's studies measure overhead in organizations that were adding distributed capacity to existing co-located teams. Adding distributed capacity to existing co-located teams isn't the only model. If Meridian Systems stands up the Hyderabad center as an autonomous unit with the Hyderabad center's own product ownership—not just an extension of Marcus's teams here—the coordination overhead profile changes significantly. You're not passing work back and forth across time zones. You're giving the Hyderabad team ownership of a workstream.

**HAIKU**

> Lena, Diana Reeves appreciates the rigor, and Diana Reeves is not going to dispute those findings. But Diana Reeves would note that the six academic and industry studies Lena reviewed measure overhead in organizations that were adding distributed capacity to existing co-located teams. That's not the only model. If we stand up the Hyderabad center as an autonomous unit with its own product ownership, not just an extension of Marcus Webb's teams here, the coordination overhead profile changes significantly. You're not passing work back and forth across time zones. You're giving the Hyderabad center ownership of a workstream.

*judge said:* PRED resolves all key references (Diana, Lena's studies, Marcus's teams, Hyderabad center) consistently with GOLD, though PRED leaves 'we' and 'its own product ownership' partly unresolved similar to GOLD which fully resolves 'we' to Meridian Systems and 'its' to Hyderabad center's; this is a minor 

---

## 3. cv3_14 — survived: 'I'

**GOLD**

> Diana was thinking of the data integration layer. The data integration layer is a discrete, well-scoped part of the platform with clear API boundaries. The data integration layer is important but relatively independent of the core workflow engine. The data integration layer is the kind of thing that can be owned end-to-end by a team that isn't embedded in Marcus's daily standups at Meridian Systems.

**HAIKU**

> I was thinking of the data integration layer. The data integration layer is a discrete, well-scoped part of the platform with clear API boundaries. The data integration layer is important but relatively independent of the core workflow engine. The data integration layer is the kind of thing that can be owned end-to-end by a team that isn't embedded in Meridian Systems' daily standups here.

*judge said:* PRED resolves all the same referents (data integration layer repeated, "I" implied as Diana though not explicit), matching GOLD closely. The only difference is PRED says 'Meridian Systems' daily standups' instead of GOLD's 'Marcus's daily standups at Meridian Systems' -- this changes whose standups 

---

## 4. cv3_16 — survived: 'I'

**GOLD**

> Diana wants to hand the data integration layer to a capable team with proper documentation and transition support. Marcus, Diana understands this feels like giving away something Marcus's team invested in. But part of scaling is delegating ownership. Marcus can't hold every component forever.

**HAIKU**

> I want to hand the data integration layer to a capable team with proper documentation and transition support. Marcus, I understand this feels like giving away something Marcus's team invested in. But part of scaling is delegating ownership. Marcus can't hold every component forever.

*judge said:* PRED resolves 'it' to the data integration layer and 'your team' to Marcus's team, matching GOLD; it retains first-person 'I' for Diana's own statements similar to GOLD's handling, and is same length/shape without extra padding.

---

## 5. cv3_18 — survived: 'I'

**GOLD**

> Marcus, Lena thinks what Marcus is describing is exactly the kind of tacit knowledge transfer problem that makes distributed transitions difficult. But Lena wants to ask whether the solution is to never transfer ownership, or to invest in making tacit knowledge explicit. Because if the seventeen undocumented edge cases are only in Marcus's team's heads, the seventeen undocumented edge cases being only in Marcus's team's heads is also a risk. What happens if three of Marcus's team's engineers leave?

**HAIKU**

> Marcus, I think what you're describing is exactly the kind of tacit knowledge transfer problem that makes distributed transitions difficult. But I want to ask whether the solution is to never transfer ownership, or to invest in making tacit knowledge explicit. Because if the seventeen undocumented edge cases in the data integration layer are only in Marcus's team's heads, that's also a risk. What happens if three of the engineers on Marcus's team leave?

*judge said:* PRED resolves "your team" and "those/these engineers" to Marcus's team, and "those seventeen edge cases" to the seventeen undocumented edge cases, matching GOLD's referents (though PRED retains first-person 'I' instead of 'Lena' for the speaker, this is a stylistic choice that still clearly identifi

---

## 6. cv3_21 — survived: 'My'

**GOLD**

> Architecturally, the data integration layer is one of the better candidates. The API boundaries are reasonably clean, and most of the interaction with the core platform is through well-defined contracts. Victor would rate the data integration layer maybe a six out of ten on the autonomy-readiness scale. There are coupling points that would need refactoring, but the data integration layer being a candidate is not unreasonable. Victor's concern is less about the architecture and more about the governance model. Who makes decisions when the Hyderabad team wants to change an API contract that affects three domestic teams? What's the escalation path? Who owns the integration tests? These are organizational design questions, not engineering questions, and organizational design questions are where most distributed setups break down.

**HAIKU**

> Architecturally, the data integration layer is one of the better candidates. The API boundaries are reasonably clean, and most of the interaction with the core platform is through well-defined contracts. I'd rate the data integration layer maybe a six out of ten on the autonomy-readiness scale. There are coupling points that would need refactoring, but autonomous ownership by a separate team is not unreasonable. My concern is less about the architecture and more about the governance model. Who makes decisions when the Hyderabad team wants to change an API contract that affects three domestic teams? What's the escalation path? Who owns the integration tests? These questions are organizational design questions, not engineering questions, and organizational design questions are where most distributed setups break down.

*judge said:* PRED resolves all key references (data integration layer, Victor's rating, "not unreasonable" referring to autonomous ownership being feasible, concern about governance, 'these are organizational design questions' referring to escalation/ownership questions) consistently with GOLD's referents, just 

---

## 7. cv3_50 — survived: 'I'

**GOLD**

> Marcus, Claire doesn't think Marcus's soft-commitment concern is the case, and Diana, Claire would prefer that board-level conversations on strategic decisions of this magnitude happen through Claire. But let Claire, Victor, Diana, Marcus, and Lena stay focused on the substance. The question is whether Claire, Victor, Diana, Marcus, and Lena have enough alignment to make a recommendation or whether Claire, Victor, Diana, Marcus, and Lena need more work. Where are Claire, Victor, Diana, Marcus, and Lena?

**HAIKU**

> Marcus Webb, I don't think it's the case that the decision has already been soft-committed, and Diana Reeves, I'd prefer that board-level conversations on strategic decisions of this magnitude happen through Claire Nguyen. But let's stay focused on the substance. The question is whether Claire Nguyen, Diana Reeves, Marcus Webb, Victor Hale, and Lena Park have enough alignment to make a recommendation or whether they need more work. Where do Claire Nguyen, Diana Reeves, Marcus Webb, Victor Hale, and Lena Park stand?

*judge said:* PRED resolves all the same references as GOLD: "that" to the soft-commitment claim, "me" to Claire Nguyen, "we" to all five participants, and "where are we" to the same group. It matches referents correctly, is grounded in the conversation with no fabrication, and stays close in length/shape to GOLD

---

## 8. cv3_62 — survived: 'I'

**GOLD**

> Marcus appreciates Claire sequencing the offshore decision responsibly, Claire.

**HAIKU**

> I appreciate Claire's decision to commission the scoping work and sequence it responsibly, Claire.

*judge said:* PRED resolves 'that' to Claire's decision to sequence responsibly, matching GOLD's referent, and 'Claire' stays the same. It adds a brief extra phrase ('commission the scoping work') not in GOLD, but this is minor and still grounded in the conversation, keeping it close in length/shape to GOLD.

---
