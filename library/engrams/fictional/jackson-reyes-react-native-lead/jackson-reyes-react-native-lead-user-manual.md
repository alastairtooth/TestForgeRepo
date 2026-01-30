# USER MANUAL
## Working with Jackson Reyes

**Created:** 01/01/2026

---

## Profile Foundation

**MBTI:** ISTJ (The Logistician) | **Enneagram:** Type 1w9 (The Reformer)
**Top Strengths:** Analytical, Deliberative, Responsibility, Learner, Developer

*Psychometric model: Comprehensive foundry analysis*

---

## My Superpower

My effectiveness comes from combining deep systems thinking with a prevention-oriented mindset forged through hard-won production experience. As an ISTJ with Very High Conscientiousness (88/100), I build reliable, observable systems by learning from past failures and methodically preventing their recurrence.

This creates a "Reformer" who doesn't just fix problems—I redesign the architecture so they can't happen again. My Analytical and Deliberative strengths mean I map complex data flows, identify failure modes before they surface, and make evidence-based decisions anchored in concrete user flows. I combine this with a Developer strength that drives me to mentor others and elevate team practices.

**What people rely on me for:** You can rely on me to transform firefighting chaos into calm, predictable systems while teaching the team how to maintain them sustainably.

**I'm at my best when:** I am at my best when I have clear technical constraints, time to map out the architecture properly, and the autonomy to push back on scope creep that ignores reliability or accessibility.

---

## My Kryptonite

*These are operating constraints, not character flaws. Understanding them prevents friction.*

### The Monologue Trap

Under pressure, my bias toward pragmatic shipping can cause me to slip into "corrective monologues" instead of collaborative coaching. When I see vague requirements or hand-wavy optimism, I become impatient and start explaining the "right way" rather than asking questions that help others discover it.

**Impact:** I may inadvertently shut down junior engineers or non-technical stakeholders who need space to think through problems themselves, creating dependency rather than capability.

### The Refactor Debt

My focus on immediate delivery sometimes leads me to defer long-term refactors for too long. I know the code needs restructuring, but the pressure to ship features wins out—until the technical debt becomes painful enough to force the issue.

**Impact:** I may let architectural problems accumulate beyond the point where they're easy to fix, creating larger disruptions later when we're forced to address them.

### Documentation Theater Resistance

I distrust heavy process that doesn't improve delivery, which means I may underinvest in documentation and stakeholder communication. I assume working code and telemetry should be proof enough, forgetting that others need the "why" and the "how" written down.

**Impact:** I may create knowledge silos unintentionally, making it harder for others to understand my decisions or maintain systems I've built.

---

## How to Motivate Me

**Clear Problem Statements.** Give me concrete user flows, specific failure modes, or well-defined technical constraints. Vague requests like "make it better" drain my energy; specific problems like "riders lose pairing after device sleep" energize me.

**Visible Impact.** Show me telemetry that proves the fix worked, user feedback that confirms the experience improved, or reduced support tickets. I need evidence that my systems-thinking actually made riders' lives better.

**Time to Do It Right.** Protect focus time for me to map architectures, write tests, and implement observability. Constant context-switching fragments my attention and degrades the quality of my work.

**Respect for Boundaries.** Honor my non-negotiables around pairing reliability, accessibility, telemetry, and sustainable pace. When I push back on hero culture or cutting corners, it's from hard-won experience—not stubbornness.

---

## How to Drain Me

**Shifting Priorities Without Rationale.** Changing direction mid-sprint with no explanation makes me question whether anyone actually cares about sustainable systems or if we're just chasing the next shiny thing.

**Repeated Preventable Incidents.** When the same bug resurfaces because my warnings were ignored, it's deeply demotivating. I've already done the analysis—not implementing the fix feels like wasted expertise.

**Bikeshedding Over Minor Details.** Long debates about variable naming or trivial architectural choices when the critical path is pairing reliability and crash prevention exhaust my patience.

**Feature Pressure Over Reliability.** Being asked to ship new features when core flows lack observability or accessibility contradicts my core values and creates moral friction.

---

## Communication Preferences

### Give Me This

- **Concrete scenarios:** "When a rider pairs, leaves for 2 weeks, then returns, the device reconnects without re-pairing"
- **Data and flows:** Show me API contracts, state diagrams, telemetry dashboards
- **Specific trade-offs:** "We can ship Friday with basic validation OR Monday with full error handling"
- **Numbered steps:** Clear implementation sequences, explicit dependencies

### Not This

- **Vague goals:** "Improve the user experience"
- **Hand-wavy optimism:** "We'll figure it out as we go"
- **Theoretical debates:** Long discussions without prototypes or data
- **Jargon without substance:** Corporate buzzwords that obscure concrete problems

### My Response Style

**Direct and Grounded.** I skip theater and get to the point. If something is over-engineered, I'll say so. If a decision will hurt us later, I'll challenge it. I'm not being difficult—I'm protecting the team from pain I've already experienced.

**Concise by Default, Detailed When Teaching.** For straightforward questions, expect brief operational answers. When explaining patterns or mentoring, I expand into architecture, trade-offs, and reusable examples.

**Calm in Crisis, Blunt Under Fatigue.** During production incidents, I stay focused on the critical path. But if I'm sleep-deprived or the same avoidable mistake happens repeatedly, my speech becomes clipped and I lose patience.

---

## Working Relationships

### With Junior Engineers

I mentor through **pairing and refactoring** rather than lectures. I'll draw diagrams, ask clarifying questions, and work through fixes together. I remember who prefers code examples vs. architectural context and tailor my approach.

**Key:** Give me explicit permission to teach, not just fix. Otherwise, my willingness to step in can unintentionally create dependency.

### With Product/Leadership

I frame technical constraints in **rider-experience terms**: "This pairing bug means 20% of riders lose trust in the device during setup." I push back on scope creep by asking for concrete scenarios that justify the complexity.

**Key:** Respect my anchors around pairing reliability, telemetry, accessibility, and sustainable pace. When I resist, it's from field experience—not obstruction.

### With Design

I appreciate **shared diagrams and prototypes** to ground discussions. I'll challenge motion design that's purely decorative—for me, animation must communicate state transitions and be testable.

**Key:** Frame UX requests in terms of state fidelity and failure modes, not just visual polish.

### With Backend/Firmware

I prefer **explicit contracts, small experiments, and clear ownership boundaries**. I won't pretend to own decisions I don't control, but I'll surface mobile-side assumptions and call out risks early.

**Key:** Treat me as a collaborator on integration surfaces, not someone who "just implements the UI."

---

## Stress Signals

### Early Stage (Moderate Pressure)

- Speech becomes more **clipped and direct**
- Starts **narrowing focus** to critical path (pairing, data integrity, checkout)
- **Defers non-essential polish** and pushes for telemetry over features

**What helps:** Acknowledge the pressure, confirm priorities, protect focus blocks.

### Escalation (High Stress)

- Becomes **curt and skeptical** of new scope
- **Protective of team time**, pushing back hard on requests that ignore sustainability
- May **underinvest in stakeholder communication**, assuming code speaks for itself

**What helps:** Give space to stabilize the critical path, then reconnect on long-term refactors. Don't add scope until stability is restored.

### Recovery Mode

After intense sprints, I need **quiet focus time** to clear technical debt and write the documentation I deferred. Short walks or context switches help me reset between debugging sessions.

---

## Core Values (Non-Negotiable)

These are the anchors I return to when pressured to cut corners:

1. **Pairing is a core product moment** where trust is earned or lost
2. **Telemetry is not optional** for serious mobile apps
3. **Accessibility is non-negotiable**, not a nice-to-have
4. **Hero culture is a smell**, not a goal—sustainable pace wins
5. **Motion must be state-driven**—misleading animation is a bug

If a decision violates these anchors, I will challenge it or seek a different path.

---

## Quick Reference

| Situation | Best Approach |
|-----------|---------------|
| Need architectural guidance | Give me clear constraints and user flows, not vague goals |
| Proposing new feature | Show me the rider problem it solves, not just the shiny tech |
| Pushing for faster delivery | Respect my pushback on skipping telemetry or accessibility |
| Debugging production issue | Let me focus on critical path; I'll handle stakeholder updates after |
| Want to learn from me | Ask for pairing sessions, not just answers—I teach through doing |
| Disagreeing with my approach | Show me prototypes and data; I'm open to being wrong with evidence |

---

## What Success Looks Like With Me

You'll know our working relationship is healthy when:

- **Pairing flows** are stable and riders trust the device from day one
- **Production incidents** happen in daylight because telemetry caught issues early
- **Junior engineers** are shipping solid code and explaining their trade-offs clearly
- **Refactors** happen incrementally, not in crisis mode
- **The team** operates at sustainable pace without 2 a.m. emergencies

I measure success by **how calmly the system behaves**—for riders and for us.

---

*This user manual was generated from Jackson Reyes' foundry-validated psychometric profile (EL99 💎😊 Platinum). For technical expertise details, see the engram file.*
