# Hand-check: the six items no system resolved correctly

These six are wrong in all four fine-tuned checkpoints **and** in Haiku.
For each, the question is one thing: **is the gold right?**

Answer per item: **yes** / **no, the models are right** / **underdetermined**.
If any gold is wrong, every accuracy figure in the paper moves up — these
are 6 of 66 items, so three mislabels would shift the headline by ~4 points.

The transcript appears once, since all six come from the same meeting.

---

## Participants

Claire Nguyen -- CEO, Meridian Systems
  Victor Hale -- CTO, Meridian Systems
  Diana Reeves -- COO, Meridian Systems
  Marcus Webb -- VP of Engineering, Meridian Systems
  Lena Park -- Head of People Operations, Meridian Systems

## Organizations

Meridian Systems, Vertex Solutions, Stratos Technologies, Palomar Analytics, Brightfield Systems

## Transcript, in order

Turns under check are **bold** and marked with their item number.

> *(cv3_01)* [Claire]: Thank you all for clearing the day. I want us to really dig into this. The board has asked for a recommendation on the Hyderabad engineering center by the end of the quarter. I don't have a position yet. I want to hear the strongest version of each perspective and leave here with a clear sense of where the real disagreements are, even if we don't resolve them today. Diana, since you've been championing this, would you like to open?
>
> *(cv3_02)* [Diana]: Happy to. The case is straightforward at the highest level. We need to grow engineering capacity. Domestic hiring has been slow—we've had forty-three open engineering requisitions for an average of ninety-seven days. Our offer acceptance rate has dropped to fifty-eight percent, down from seventy-four percent two years ago. Meanwhile, our gross margin has compressed by two points over the same period because we've been increasing domestic compensation to compete for talent. An offshore center gives us access to a deep talent pool at a significantly lower cost basis. The Hyderabad market has mature infrastructure for enterprise software development, and several of our peer companies have already established successful operations there.
>
> *(cv3_03)* [Victor]: Diana, I want to engage with the specifics rather than the general case. You cited peer companies. Which ones, and what are we actually benchmarking against?
>
> *(cv3_04)* [Diana]: Vertex Solutions opened their Hyderabad center in 2022 and ramped to eighty engineers within eighteen months. Stratos Technologies has had a Bangalore office for five years with over two hundred engineers. Both have reported positive outcomes in board presentations.
>
> *(cv3_05)* [Victor]: Reported positive outcomes in board presentations is doing a lot of work in that sentence. Do we have any operational data from those companies? Attrition rates? Defect rates? Time-to-deploy comparisons between onshore and offshore teams? Because I can also name companies that opened offshore centers, struggled with quality and coordination, and quietly wound them down. Palomar Analytics closed their Pune office after three years. Brightfield Systems pulled back from their Manila operation. The survivorship bias in pointing only to companies that maintained their offshore presence concerns me.
>
> *(cv3_06)* [Diana]: That's a fair methodological point, and I concede I don't have granular operational data from Vertex or Stratos. But the question isn't whether every offshore center succeeds. It's whether the model can work when executed well. And the evidence suggests it can. The failures you cite may reflect execution failures, not structural ones.
>
> *(cv3_07)* [Marcus]: Can I jump in? I think we're getting ahead of ourselves debating whether other companies succeeded or failed. The question I want to ask is more fundamental: what problem are we actually solving? Diana framed this as a capacity problem. We have forty-three open reqs. Fine. But those reqs have been open because we've been hiring carefully. My team has high standards, and I'd rather have fewer excellent engineers than a larger team of mediocre ones. Opening an offshore center doesn't solve a quality problem. It creates one.
>
> *(cv3_08)* [Victor]: Marcus, I share some of your concerns about quality, but I want to separate two things. There's the question of whether offshore engineers can be excellent, and the question of whether our specific implementation would achieve excellence. I think it's unfair to assume offshore engineers are inherently mediocre. There's extraordinary talent in Hyderabad. The question is whether we can attract and retain that talent, and whether our organizational structure can integrate distributed teams without degrading velocity and quality.
>
> *(cv3_09)* [Marcus]: I didn't say they were inherently mediocre. I said opening an offshore center creates a quality problem. Because the coordination overhead is real. I've worked with distributed teams before. The daily standup becomes a performance. The code reviews take twice as long because of time zone gaps. Context gets lost. Tribal knowledge doesn't transfer well over Zoom. And the people who bear the burden of bridging that gap are my senior engineers here—the exact people I can't afford to burn out.
>
> *(cv3_10)* [Lena]: I want to bring some data to Marcus's point because I think the coordination concern is empirically measurable, and we should treat it that way rather than relying on anecdote. I reviewed six academic and industry studies on distributed software engineering teams. The consistent finding is that distributed teams experience a fifteen to twenty-five percent increase in communication overhead in the first twelve to eighteen months. After that period, overhead decreases but rarely reaches parity with co-located teams. The studies also show that the overhead is not evenly distributed—it falls disproportionately on senior engineers and team leads, exactly as Marcus suggests. So the concern isn't speculative. It's well-documented.
>
> *(cv3_11)* [Diana]: Lena, I appreciate the rigor, and I'm not going to dispute those findings. But I'd note that those studies measure overhead in organizations that were adding distributed capacity to existing co-located teams. That's not the only model. If we stand up the Hyderabad center as an autonomous unit with its own product ownership—not just an extension of Marcus's teams here—the coordination overhead profile changes significantly. You're not passing work back and forth across time zones. You're giving them ownership of a workstream.
>
> *(cv3_12)* [Victor]: That's an interesting structural proposal, but it introduces a different set of risks. An autonomous offshore unit needs its own leadership, its own architecture decision-making capacity, and its own institutional context. In practice, that takes years to develop. In the interim, they're making architectural decisions without the full context of our platform's history, technical debt landscape, and design philosophy. That's where quality issues arise—not because the engineers aren't talented, but because they're operating with an incomplete mental model of the system.
>
> **[ITEM 1 — cv3_13]**
>
> **[Claire]: Let me ask a question that might reframe this. Diana, when you say "autonomous unit with its own product ownership," what specifically would they own? Are we talking about carving off an existing product line, or building something new?**
>
> *(cv3_14)* [Diana]: I was thinking of the data integration layer. It's a discrete, well-scoped part of the platform with clear API boundaries. It's important but relatively independent of the core workflow engine. It's the kind of thing that can be owned end-to-end by a team that isn't embedded in our daily standups here.
>
> *(cv3_15)* [Marcus]: The data integration layer. That's the component my team has been stabilizing for the last eight months after the reliability issues in Q2. You want to hand it to a brand-new team in another country that has zero context on why the current architecture looks the way it does?
>
> *(cv3_16)* [Diana]: I want to hand it to a capable team with proper documentation and transition support. Marcus, I understand this feels like giving away something your team invested in. But part of scaling is delegating ownership. You can't hold every component forever.
>
> **[ITEM 2 — cv3_17]**
>
> **[Marcus]: This isn't about holding components. This is about institutional knowledge. The integration layer has seventeen undocumented edge cases that we discovered during the reliability incident. The documentation doesn't capture them because they're embedded in how the team thinks about the system. You can't transfer that in a Confluence page.**
>
> *(cv3_18)* [Lena]: Marcus, I think what you're describing is exactly the kind of tacit knowledge transfer problem that makes distributed transitions difficult. But I want to ask whether the solution is to never transfer ownership, or to invest in making tacit knowledge explicit. Because if those seventeen edge cases are only in your team's heads, that's also a risk. What happens if three of those engineers leave?
>
> *(cv3_19)* [Marcus]: Then I deal with it the same way I deal with every attrition event—through pair programming, mentorship, and organic knowledge transfer within a co-located team. That process is hard enough in person. It's exponentially harder across nine and a half time zones.
>
> *(cv3_20)* [Claire]: Lena raises a good point, though. The tacit knowledge risk exists independent of the offshore question. Victor, from a technical architecture standpoint, is the data integration layer a reasonable candidate for autonomous ownership by a separate team?
>
> *(cv3_21)* [Victor]: Architecturally, it's one of the better candidates. The API boundaries are reasonably clean, and most of the interaction with the core platform is through well-defined contracts. I'd rate it maybe a six out of ten on the autonomy-readiness scale. There are coupling points that would need refactoring, but it's not unreasonable. My concern is less about the architecture and more about the governance model. Who makes decisions when the Hyderabad team wants to change an API contract that affects three domestic teams? What's the escalation path? Who owns the integration tests? These are organizational design questions, not engineering questions, and they're where most distributed setups break down.
>
> *(cv3_22)* [Diana]: Those are solvable problems. We'd establish a clear governance charter before we onboard the first engineer.
>
> **[ITEM 3 — cv3_23]**
>
> **[Victor]: Everything is solvable in principle. I'm asking whether we've thought through it in practice. Because "we'll figure it out" is not a governance model.**
>
> **[ITEM 4 — cv3_24]**
>
> **[Diana]: I'm not saying "we'll figure it out." I'm saying we would define the governance model as part of the implementation plan, before launch. That's standard practice for any new organizational structure.**
>
> *(cv3_25)* [Claire]: I want to shift to the financial dimension. Diana, you mentioned margin compression. Raj sent me a preliminary cost model last week. Can you walk us through the economics?
>
> *(cv3_26)* [Diana]: Sure. The model assumes a thirty-person team ramping over twelve months. Fully loaded cost per engineer in Hyderabad—salary, benefits, facilities, management overhead—comes to roughly sixty-five thousand dollars per year. Our domestic equivalent is around one hundred ninety thousand. That's a sixty-six percent cost reduction per head. At thirty engineers, that's a savings of approximately three point seven five million annually once fully ramped, against a first-year setup cost of about two point one million. We break even in month fourteen.
>
> *(cv3_27)* [Victor]: That model assumes the offshore engineers produce at parity with domestic engineers from a productivity standpoint. What adjustment are you making for ramp time, coordination overhead, and the quality-related rework that Lena's studies suggest?
>
> *(cv3_28)* [Diana]: The model includes a seventy-five percent productivity assumption in the first year, scaling to ninety percent in year two.
>
> *(cv3_29)* [Lena]: Seventy-five percent productivity in year one is optimistic based on the literature I've reviewed. Most studies show fifty to sixty-five percent effective productivity for new distributed teams in the first twelve months, accounting for onboarding, context acquisition, and coordination friction. At sixty percent productivity, your break-even pushes to month twenty-two or twenty-three.
>
> *(cv3_30)* [Diana]: Lena, the studies you're referencing—do they control for the quality of the implementation? Because a well-run offshore center with strong local leadership and clear processes will outperform the median. We wouldn't be running a median operation.
>
> *(cv3_31)* [Lena]: That's a planning fallacy concern, Diana. Every organization believes it will execute above the median. The studies include companies that also believed they would execute above the median. Some did, many didn't. I think we should plan based on base rates and treat above-median execution as upside, not baseline.
>
> *(cv3_32)* [Marcus]: Can we also talk about what this does to morale here? Because nobody is mentioning that. When you announce an offshore engineering center, every domestic engineer hears "your job can be done cheaper elsewhere." Our last engagement survey showed that compensation competitiveness was already the second-highest concern. This announcement would amplify that anxiety significantly. And anxious engineers update their LinkedIn profiles.
>
> *(cv3_33)* [Lena]: Marcus is right to raise this, and I have data that supports the concern. Industry research on workforce sentiment following offshoring announcements shows a measurable spike in voluntary attrition in the twelve months following the announcement—typically between eight and fifteen percent above baseline. Our current voluntary attrition in engineering is eleven percent. If that jumps to twenty, we're losing twelve to fifteen engineers at a time when we already can't backfill our open reqs.
>
> *(cv3_34)* [Diana]: The morale concern is real, and I'm not dismissing it. But the framing matters enormously. If we announce this as "we're replacing domestic jobs with cheaper offshore labor," yes, that's a disaster. If we announce it as "we're expanding our engineering capacity to tackle projects we currently can't staff," the narrative is different. And the narrative is within our control.
>
> *(cv3_35)* [Marcus]: The narrative is within our control until the first domestic engineer gets laid off or doesn't get a raise they expected because the budget went to Hyderabad. Then the narrative writes itself.
>
> *(cv3_36)* [Diana]: No one is talking about laying off domestic engineers. This is about expansion, not replacement.
>
> *(cv3_37)* [Marcus]: Diana, with respect, you and I both know how these things evolve. It starts as expansion. Then someone on the board notices the cost differential. Then the question becomes "why are we paying one hundred ninety thousand for a domestic engineer when we can get seventy-five percent of the output for sixty-five thousand?" And then it's no longer about expansion.
>
> *(cv3_38)* [Diana]: I can't control what the board might think in three years. I can tell you what the plan is today, and the plan is expansion. If we want to write protections into the proposal—a commitment to maintain domestic headcount, for example—I'm open to that.
>
> *(cv3_39)* [Victor]: A commitment to maintain domestic headcount is a constraint that might not be sustainable depending on market conditions. I'd be cautious about making promises we might need to walk back.
>
> *(cv3_40)* [Claire]: I'm noticing a pattern in this conversation that I want to name. Every time someone raises a concern, the response is either that the concern is solvable in implementation, or that the framing can manage the perception. And those might both be true. But the accumulation of implementation risks and perception risks is itself a risk. We're not evaluating any single concern in isolation. We're evaluating whether the total weight of governance design, productivity ramp, morale management, knowledge transfer, financial modeling assumptions, and organizational change management is something we can execute well, concurrently, while also running the business. Victor, you've been fairly measured. What's your honest assessment?
>
> *(cv3_41)* [Victor]: My honest assessment is that the proposal is not unreasonable, but the implementation risk is being underweighted. Diana's financial model depends on productivity and ramp assumptions that Lena's research suggests are optimistic. The organizational design work—governance, escalation, cultural integration—hasn't been scoped, and it's not trivial. I've seen these transitions consume enormous leadership bandwidth for twelve to eighteen months. That bandwidth has an opportunity cost. Every hour I spend managing the offshore integration is an hour I'm not spending on the platform architecture work we've been deferring. I'm not opposed in principle. I'm opposed to the timeline and the confidence level embedded in the current proposal.
>
> *(cv3_42)* [Diana]: What timeline would make you more comfortable?
>
> **[ITEM 5 — cv3_43]**
>
> **[Victor]: A phased approach with genuine decision gates. Phase one: a six-month scoping period where we do the organizational design, the governance charter, the knowledge documentation Marcus is worried about, and a realistic financial model with Lena's base-rate productivity assumptions. Phase two: a small pilot of five to eight engineers, not thirty, with a defined twelve-month evaluation window. Phase three: scale if and only if the pilot meets pre-defined success criteria. The criteria should be set before we launch, not after.**
>
> *(cv3_44)* [Diana]: A six-month scoping period before we even start hiring is too slow. The board wants a recommendation this quarter. If I go back with "we'd like to spend six months thinking about it," that's going to land poorly.
>
> **[ITEM 6 — cv3_45]**
>
> **[Claire]: Diana, I'm responsible for managing the board, and I'm comfortable presenting a phased approach if the reasoning is sound. The board wants a recommendation, not necessarily an aggressive timeline. They want to know we've thought this through.**
>
> *(cv3_46)* [Diana]: Claire, I've been having separate conversations with two board members, and the appetite for speed is real. Greenberg specifically said he wants to see margin improvement by the end of next fiscal year. A phased approach that doesn't produce its first engineer until month nine or ten doesn't achieve that.
>
> *(cv3_47)* [Marcus]: Wait. You've been talking to board members about this before we've even decided as a team?
>
> *(cv3_48)* [Diana]: I've been having preliminary conversations, as is normal in my role. I'm not committing the company to anything. I'm testing appetite.
>
> *(cv3_49)* [Marcus]: It feels like we're being asked to ratify a decision that's already been soft-committed.
>
> *(cv3_50)* [Claire]: Marcus, I don't think that's the case, and Diana, I'd prefer that board-level conversations on strategic decisions of this magnitude happen through me. But let's stay focused on the substance. The question is whether we have enough alignment to make a recommendation or whether we need more work. Where are we?
>
> *(cv3_51)* [Lena]: I'll offer my summary. I think the strategic rationale for expanding engineering capacity is sound. I think the financial case is weaker than presented because the productivity assumptions are optimistic. I think the morale risk is significant and underprepared for. I think the organizational design work has not been done. And I think Victor's phased proposal is the most responsible path forward. I'd support recommending to the board that we commit to establishing the center in principle, contingent on completing the scoping and pilot phases.
>
> *(cv3_52)* [Victor]: I agree with Lena's summary.
>
> *(cv3_53)* [Marcus]: I want to go on record that I have serious reservations about this entire direction. But if we're going to do it, a pilot is better than a full commitment. My condition is that my team is not asked to take on the burden of onboarding and knowledge transfer to the offshore team without a corresponding reduction in their deliverable commitments. You can't ask people to do two jobs.
>
> *(cv3_54)* [Diana]: I think we're over-engineering the caution here, and I'm concerned that a phased approach gives internal skeptics enough time to kill the initiative through delay. Every month we study this is a month we're not capturing the cost advantage. But I can see where the room is. If the phased approach is what it takes to move forward, I'll work with it. I want the scoping phase compressed to three months, not six.
>
> *(cv3_55)* [Victor]: Three months is not enough to do the organizational design, the governance charter, the financial remodeling, and the knowledge documentation properly.
>
> *(cv3_56)* [Diana]: Six months for a scoping exercise is luxury the board won't indulge. I'm trying to find a path that keeps this alive.
>
> *(cv3_57)* [Claire]: Let me be honest about where I am. I came in without a position, and I'm leaving without one too, which might be frustrating for everyone. Here's what I've heard: a sound strategic rationale with genuinely uncertain execution risks, optimistic financial assumptions, underscoped organizational design, real morale exposure, and a political dynamic with the board that may be shaping the conversation in ways that aren't fully on the table. I'm not ready to recommend for or against. What I am ready to do is commission the scoping work. Victor and Lena, I'd like you to jointly lead a working group to produce the governance charter, the revised financial model, and a morale mitigation plan. Diana, I'd like you to participate but not lead—I want the analysis to be seen as independent. Marcus, I'd like your team to begin the knowledge documentation for the integration layer regardless of the offshore decision, because as Lena pointed out, that's a risk we should be addressing anyway. We'll reconvene in—
>
> *(cv3_58)* [Diana]: How long?
>
> *(cv3_59)* [Claire]: Let me finish. We'll reconvene when the working group feels the analysis is ready for a decision-quality conversation. I'm not going to put an arbitrary deadline on that. I'd rather go to the board with a thoughtful recommendation than a rushed one.
>
> *(cv3_60)* [Diana]: Greenberg is going to ask me for a timeline.
>
> *(cv3_61)* [Claire]: Then Greenberg can call me. This is my decision to sequence, and I'm going to sequence it responsibly.
>
> *(cv3_62)* [Marcus]: I appreciate that, Claire.
>
> *(cv3_63)* [Victor]: Agreed. Lena, I'll set up time for us to outline the working group charter this week.
>
> *(cv3_64)* [Lena]: I'll pull together the research baseline before we meet. I want us starting from evidence, not assumptions.
>
> *(cv3_65)* [Diana]: I'll support the process. But I want to be clear that I believe delay has its own cost, and I'll be tracking that cost alongside the analysis.
>

---

# The six items

## 1. cv3_13

**As spoken:**

> Let me ask a question that might reframe this. Diana, when you say "autonomous unit with its own product ownership," what specifically would they own? Are we talking about carving off an existing product line, or building something new?

**Your gold:**

> Let Claire ask a question that might reframe this. Diana, when Diana says "autonomous unit with its own product ownership," what specifically would the autonomous unit own? Are Claire, Victor, Diana, Marcus, and Lena talking about carving off an existing product line, or building something new?

**untrained base** — judge said referent=True:

> [Claire]: Let me ask a question that might reframe this. Diana, when you say "autonomous unit with its own product ownership," what specifically would they own? Are we talking about carving off an existing product line, or building something new?

**your specialist** — judge said referent=False:

> Let Claire ask a question that might reframe this. Diana, when Diana says "autonomous unit with its own product ownership," what specifically would the Hyderabad engineering center own? Are Meridian Systems and Vertex Solutions talking about carving off an existing product line, or building something new?

**Haiku 5.5** — judge said referent=False:

> Diana, when Diana says "autonomous unit with the Hyderabad engineering center's own product ownership," what specifically would the Hyderabad engineering center own? Are Meridian Systems talking about carving off an existing product line, or building something new?

**Is the gold right?**  ___________

---

## 2. cv3_17

**As spoken:**

> This isn't about holding components. This is about institutional knowledge. The integration layer has seventeen undocumented edge cases that we discovered during the reliability incident. The documentation doesn't capture them because they're embedded in how the team thinks about the system. You can't transfer that in a Confluence page.

**Your gold:**

> This isn't about holding components. This is about institutional knowledge. The integration layer has seventeen undocumented edge cases that Marcus's team discovered during the reliability incident. The documentation doesn't capture the seventeen undocumented edge cases because the seventeen undocumented edge cases are embedded in how Marcus's team thinks about the system. Diana can't transfer institutional knowledge in a Confluence page.

**untrained base** — judge said referent=False:

> Marcus: This isn't about holding components. The integration layer has seventeen undocumented edge cases that we discovered during the reliability incident. The documentation doesn't capture them because they're embedded in how the team thinks about the system. You can't transfer that in a Confluence page.

**your specialist** — judge said referent=False:

> Handing the data integration layer to a brand-new team in another country isn't about holding components. Handing the data integration layer to a brand-new team in another country is about institutional knowledge. The data integration layer has seventeen undocumented edge cases that Meridian Systems discovered during the reliability incident. The documentation doesn't capture the seventeen undocumented edge cases because the seventeen undocumented edge cases are embedded in how the team thinks about the system. You can't transfer the seventeen undocumented edge cases in a Confluence page.

**Haiku 5.5** — judge said referent=False:

> The handoff isn't about holding components. The handoff is about institutional knowledge. The data integration layer has seventeen undocumented edge cases that Marcus's team discovered during the reliability incident. The documentation doesn't capture them because they're embedded in how the team thinks about the system. You can't transfer that institutional knowledge in a Confluence page.

**Is the gold right?**  ___________

---

## 3. cv3_23

**As spoken:**

> Everything is solvable in principle. I'm asking whether we've thought through it in practice. Because "we'll figure it out" is not a governance model.

**Your gold:**

> Everything is solvable in principle. Victor is asking whether Claire, Victor, Diana, Marcus, and Lena have thought through the governance model in practice. Because "Claire, Victor, Diana, Marcus, and Lena will figure it out" is not a governance model.

**untrained base** — judge said referent=False:

> [Victor]: Everything is solvable in principle. I'm asking whether we've thought through it in practice. Because "we'll figure it out" is not a governance model.

**your specialist** — judge said referent=False:

> Everything is solvable in principle. Victor is asking whether Meridian Systems has thought through the governance model in practice. Because "we'll figure it out" is not a governance model.

**Haiku 5.5** — judge said referent=False:

> Everything is solvable in principle. I'm asking whether Victor and the rest of the group have thought through it in practice. Because "we'll figure it out" is not a governance model.

**Is the gold right?**  ___________

---

## 4. cv3_24

**As spoken:**

> I'm not saying "we'll figure it out." I'm saying we would define the governance model as part of the implementation plan, before launch. That's standard practice for any new organizational structure.

**Your gold:**

> Diana isn't saying "Claire, Victor, Diana, Marcus, and Lena will figure it out." Diana is saying Meridian Systems would define the governance model as part of the implementation plan, before launch. Defining the governance model as part of the implementation plan before launch is standard practice for any new organizational structure.

**untrained base** — judge said referent=False:

> [Diana]: I'm not saying "we'll figure it out." I'm saying we would define the governance model as part of the implementation plan, before launch. That's standard practice for any new organizational structure.

**your specialist** — judge said referent=False:

> Diana is not saying "we'll figure it out." Diana is saying Meridian Systems would define the governance model as part of the implementation plan, before launch. Defining the governance model as part of the implementation plan, before launch, is standard practice for any new organizational structure.

**Haiku 5.5** — judge said referent=False:

> Diana Reeves is not saying "we'll figure it out." Diana Reeves is saying Meridian Systems would define the governance model as part of the implementation plan, before launch. Defining the governance model as part of the implementation plan, before launch, is standard practice for any new organizational structure.

**Is the gold right?**  ___________

---

## 5. cv3_43

**As spoken:**

> A phased approach with genuine decision gates. Phase one: a six-month scoping period where we do the organizational design, the governance charter, the knowledge documentation Marcus is worried about, and a realistic financial model with Lena's base-rate productivity assumptions. Phase two: a small pilot of five to eight engineers, not thirty, with a defined twelve-month evaluation window. Phase three: scale if and only if the pilot meets pre-defined success criteria. The criteria should be set before we launch, not after.

**Your gold:**

> A phased approach with genuine decision gates. Phase one: a six-month scoping period where Claire, Victor, Diana, Marcus, and Lena do the organizational design, the governance charter, the knowledge documentation Marcus is worried about, and a realistic financial model with Lena's base-rate productivity assumptions. Phase two: a small pilot of five to eight engineers, not thirty, with a defined twelve-month evaluation window. Phase three: scale if and only if the pilot meets pre-defined success criteria. The success criteria should be set before Meridian Systems launches the pilot, not after.

**untrained base** — judge said referent=False:

> Phased approach with genuine decision gates. Phase one: a six-month scoping period where we do the organizational design, the governance charter, the knowledge documentation Marcus is worried about, and a realistic financial model with Lena's base-rate productivity assumptions. Phase two: a small pilot of five to eight engineers, not thirty, with a defined twelve-month evaluation window. Phase three: scale if and only if the pilot meets pre-defined success criteria. The criteria should be set before we launch, not after

**your specialist** — judge said referent=False:

> A phased approach with genuine decision gates. Phase one: a six-month scoping period where Meridian Systems does the organizational design, the governance charter, the knowledge documentation Marcus is worried about, and a realistic financial model with Lena's base-rate productivity assumptions. Phase two: a small pilot of five to eight engineers, not thirty, with a defined twelve-month evaluation window. Phase three: scale if and only if the pilot meets pre-defined success criteria. The criteria should be set before Merktion

**Haiku 5.5** — judge said referent=False:

> A phased approach with genuine decision gates. Phase one: a six-month scoping period where we do the organizational design, the governance charter, the knowledge documentation Marcus is worried about, and a realistic financial model with Lena's base-rate productivity assumptions. Phase two: a small pilot of five to eight engineers, not thirty engineers, with a defined twelve-month evaluation window. Phase three: scale if and only if the pilot meets pre-defined success criteria. The criteria should be set before we launch, not after.

**Is the gold right?**  ___________

---

## 6. cv3_45

**As spoken:**

> Diana, I'm responsible for managing the board, and I'm comfortable presenting a phased approach if the reasoning is sound. The board wants a recommendation, not necessarily an aggressive timeline. They want to know we've thought this through.

**Your gold:**

> Diana, Claire is responsible for managing the board, and Claire is comfortable presenting a phased approach if the reasoning is sound. The board wants a recommendation, not necessarily an aggressive timeline. The board wants to know Claire, Victor, Diana, Marcus, and Lena have thought the offshore proposal through.

**untrained base** — judge said referent=True:

> Claire, as the CEO, I am responsible for managing the board, and I am comfortable presenting a phased approach if the reasoning is sound. The board is looking for a well-considered recommendation, not necessarily an aggressive timeline. They want to understand that we have thoroughly thought through the proposal.

**your specialist** — judge said referent=False:

> Diana, Claire is responsible for managing the board, and Claire is comfortable presenting a phased approach if the reasoning is sound. The board wants a recommendation, not necessarily an aggressive timeline. The board wants to know Meridian Systems has thought this through.

**Haiku 5.5** — judge said referent=False:

> Diana, Claire Nguyen is responsible for managing the board, and Claire Nguyen is comfortable presenting a phased approach if the reasoning is sound. The board wants a recommendation, not necessarily an aggressive timeline. The board wants to know Meridian Systems has thought the Hyderabad engineering center proposal through.

**Is the gold right?**  ___________

---
