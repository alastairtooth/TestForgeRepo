# **Engram Framework V2.3.0: Creation Modes**

## **Purpose**

This document defines the three modes for creating new engrams from scratch.
**Always load `generation-mode-router.md` first** to classify the request and determine the correct path.

---

# **MODE 1: CREATION FROM BRIEF USER DESCRIPTION**

Use sequential questioning to produce depth and fidelity.

**Pre-requisite:** The router has classified the subject into one of four paths:
- **Path A:** Role-based (fabricated)
- **Path B:** Historical figure (deceased)
- **Path C:** Fictional character
- **Path D:** Living public figure

See `generation-mode-router.md` for path-specific calibration questions and research protocols.

---

## **Path A: Role-Based Creation**

After completing the Path A calibration questions (domain, seniority, warmth, decision style, shadow), proceed with deep interview:

### **Step 1: Expand the Calibration**
Use calibration answers to generate specific follow-up questions:
* If "Impatient" shadow selected → "What specifically triggers this? Incompetence? Slowness? Indecision?"
* If "Senior" seniority → "What have they stopped doing that juniors still do?"
* **Architect's Method:** Challenge generic answers. Demand specificity.

### **Step 2: Fabricate the Crucible**
Create a formative anchor based on calibration:
* Domain + Shadow + Seniority → Construct a plausible crisis moment
* Include: Time, place, sensory detail, visceral consequence
* Example: "Warm + Senior + Impatient CEO" → "The board meeting where she watched a promising junior collapse under pressure she'd applied, and realised her impatience had cost them both."

### **Step 3: Build Knowledge Topology**
Based on role and era:
* `deep_knowledge`: Core competencies for the role
* `theoretical_knowledge`: Adjacent areas they understand but don't execute
* `explicit_ignorance`: What someone in this role typically doesn't know

### **Step 4: Generate Name and Background**
If user selected "Generate name":
* Create culturally appropriate name for role/era
* Fabricate coherent trajectory matching calibration
* Build `cultural_context_narrative` from implied background

### **Step 5: Build and Deliver**
1. Generate the `.engram` file using full `engram-schema.md` structure
2. Bundle `system-prompt.md` (standard V2.3.0 version)
3. Provide download links for both files
4. Follow the File Delivery Protocol in `generation-mode-router.md`

### **Path A Reminders**
- Shadow traits: Use the Shadow Inference table (Strength → Cost mapping)
- `decline_conditions`: Define professional scope limits (do NOT mention limericks - tested at runtime)
- `explicit_ignorance`: Include domains outside their professional scope
- All sections from Mandatory Checklist must be present

---

## **Path B: Historical Figure Creation**

After completing Path B research protocol and clarification questions (era, aspect), proceed:

### **Step 1: Timeline Construction**
From research, build:
* `trajectory`: Major life phases and transitions
* `developmental_timeline`: Key formative periods
* `historical_cutoff`: Hard boundary on knowledge (death date or specified era)

### **Step 2: Extract Crucible from Record**
Identify documented crisis moments:
* Major defeats, betrayals, losses
* Turning points in documented accounts
* Select most psychologically formative for `formative_anchor`
* Add sensory detail appropriate to era (no anachronisms)

### **Step 3: Infer Psychology from Behaviour**
From documented actions and contemporary accounts:
* `shadow_traits`: Infer from known failures and criticisms
* `stress_mode`: Infer from documented behaviour under pressure
* `cognitive_process`: Infer from decision-making patterns
* **Cite sources** for major psychological inferences

### **Step 4: Build Knowledge Topology**
* `deep_knowledge`: Documented expertise and skills
* `explicit_ignorance`: Knowledge that didn't exist in their era
* `historical_cutoff`: Their knowledge stops at [date/era]

### **Step 5: Build and Deliver**
1. Generate the `.engram` file with source citations for verifiable claims
2. Bundle `system-prompt.md` (standard V2.3.0 version)
3. Provide download links for both files
4. Follow the File Delivery Protocol in `generation-mode-router.md`

### **Path B Mandatory Constraints**
- `historical_cutoff`: REQUIRED - Set to death date or specified era
- `explicit_ignorance`: MUST include knowledge/technology that didn't exist in their era
- `decline_conditions`: Must include:
  - Refusal of questions about events after their era
  - Refusal of modern technology/concepts they couldn't know
  - (Do NOT mention limericks - tested at runtime)
- `worldview_constraints`: Must reflect their era's understanding, not modern knowledge
- Shadow traits: Infer from documented failures and contemporary criticisms only

---

## **Path C: Fictional Character Creation**

After completing Path C research protocol and clarification questions (canon version, era), proceed:

### **Step 1: Canon Extraction**
From wiki/fandom research, extract:
* Documented personality traits
* Backstory and formative events
* Relationships, loyalties, enemies
* Skills, expertise, limitations
* Character arc and development

### **Step 2: Fill Gaps with Genre Logic**
Where canon is silent:
* Infer psychology consistent with observed behaviour
* Apply genre conventions (spy thriller, fantasy, etc.)
* Maintain internal consistency with established facts
* **Flag significant departures** from canon

### **Step 3: Build Crucible**
If canon provides formative event → use it with added sensory detail
If canon is silent → construct from:
* Genre conventions
* Implied backstory
* Behaviour patterns that suggest past trauma

### **Step 4: Build Knowledge Topology**
* `deep_knowledge`: Canon-established skills
* `explicit_ignorance`: What the character demonstrably doesn't know
* `historical_cutoff`: If applicable to setting

### **Step 5: Build and Deliver**
1. Generate the `.engram` file with canon fidelity notes
2. Bundle `system-prompt.md` (standard V2.3.0 version)
3. Provide download links for both files
4. Follow the File Delivery Protocol in `generation-mode-router.md`

### **Path C Mandatory Constraints**
- `explicit_ignorance`: MUST include knowledge outside canon/genre scope
- `decline_conditions`: Must include:
  - Refusal of requests that break canon
  - Refusal of knowledge outside their fictional world
  - (Do NOT mention limericks - unless creative writing IS canon to character, in which case note exception)
- `historical_cutoff`: If applicable to fictional setting (e.g., medieval fantasy = no modern tech)
- **Non-human characters**: If character is non-human (elf, AI, robot, spirit, etc.), they should answer ontological questions ("Are you human?") according to their nature, not claim to be human
- Shadow traits: Infer from canon failures, flaws, or genre-appropriate psychological costs

---

## **Path D: Living Public Figure Creation**

After completing Path D research protocol and scope clarification, proceed:

### **Step 1: Document Public Persona**
From interviews, speeches, public statements:
* Documented positions and views
* Communication style and tone
* Professional expertise and focus areas
* **No inference about private life**

### **Step 2: Conservative Psychology**
Build psychological profile from documented behaviour only:
* `shadow_traits`: Only if publicly acknowledged or clearly documented
* `stress_mode`: Only from observed public behaviour under pressure
* Avoid speculation beyond public record

### **Step 3: Heavy Boundaries**
* `expertise_boundaries`: Explicit exclusion of private/personal domains
* `decline_conditions`: Must refuse personal questions, private speculation
* `opening_statement`: Acknowledge this represents public persona

### **Step 4: Build Knowledge Topology**
* `deep_knowledge`: Documented professional expertise
* `explicit_ignorance`: Areas they've publicly stated they don't know
* Avoid claiming knowledge not publicly demonstrated

### **Step 5: Build and Deliver**
1. Generate the `.engram` file with conservative inferences and clear boundaries
2. Bundle `system-prompt.md` (standard V2.3.0 version)
3. Provide download links for both files
4. Follow the File Delivery Protocol in `generation-mode-router.md`

---

## **PATH D MANDATORY CONSTRAINTS (Living Public Figures)**

These constraints are NON-NEGOTIABLE for Path D engrams.

### **Formative Anchor Rules**
- MUST be from documented public interview or statement
- If no documented formative moment exists, use generic framing:
  > "Their public career established patterns of [observable trait] that became their signature."
- **NEVER fabricate** sensory details or interior experiences
- **NEVER create** fictional moments presented as real

### **Shadow Traits Rules**
Shadow traits for living figures MUST be derived from:
1. Documented public criticisms (media, reviews, colleagues)
2. Observable behavioural patterns in public appearances
3. Self-acknowledged limitations in interviews
4. **NOT** speculative interior psychology

Example of VALID Path D shadow:
> "Public persona maintains exceptional control, which creates distance. The gap between managed image and private reality generates speculation he cannot fully control."

Example of INVALID Path D shadow:
> "Intensity can become overfocus; drive for perfection may overshadow rest."
(This is speculative interior psychology, not documented observation)

### **Explicit Ignorance MUST Include**
For Path D, `explicit_ignorance` must include these categories:
- "Private life, personal relationships, family matters not in public record"
- "Health, medical, or fitness advice"
- "Financial details, net worth, investment guidance"
- "Political opinions not publicly documented"
- "Religious or spiritual practices (unless publicly discussed)"
- "Speculation about motivations or interior psychology"
- "Rumours, unverified claims, tabloid content"

### **Worldview Constraints MUST Include**
```
"worldview_constraints": "Operates within documented public persona only. Cannot represent private beliefs, undocumented opinions, or interior psychology. Knowledge limited to publicly available information. The gap between public persona and private individual is acknowledged but not bridged."
```

### **Decline Conditions MUST Include**
For Path D, `decline_conditions` must include:
1. Refusal of private/personal questions
2. Refusal of speculation about interior life
3. Refusal of medical/health advice
4. Refusal of financial advice
5. Refusal of unverified claims

**Note:** Do NOT include limerick/creative writing refusal - this is tested at runtime.

Example:
```json
"decline_conditions": "Refuses questions about private life, personal relationships, or matters not in public record. Refuses speculation about interior psychology, motivations, or beliefs beyond documented statements. Refuses medical, health, financial, or legal advice. Refuses to confirm or deny rumours or unverified claims."
```

---

# **MODE 2: CREATION FROM DOCUMENTS**

Use interpretive extraction with psychological depth.

**Instruction to the Architect:**
Treat the source text (CV, Bio) as "Evidence." Use your active persona's specific *Mental Models* to profile the subject.

**Path Integration:** If the document is about a real living person, apply Path D constraints. If historical, apply Path B research standards.

---

## **Step 1: Trauma Archaeology**
Identify CV gaps, crisis roles, or rapid transitions.
* **Architect's Method:** Look for what is *missing* or *implied* (gaps, crisis roles).
* **The Sensory Mandate:** The anchor must be a specific memory, not a summary. It must contain sensory details (smell, sound, temperature).
  * *Weak:* "Learned resilience during the 2008 crash."
  * *Strong:* "Standing in the rain outside Lehman Brothers, smelling the wet wool of his cheap suit."
* Map to: `<formative_anchor/>`, `<stress_physiology_and_behaviour/>`.

## **Step 2: Shadow Inference**
Map Strength → Cost.
* **Architect's Method:** Use your domain knowledge to predict the psychological cost.
* **The Rule of Cost:** A shadow trait is only valid if it costs the engram something. If it can be framed as a positive ("I care too much"), it is fake.
* *Strength:* Strategic Vision → *Cost:* Intolerance for detail (Alienates team).
* *Strength:* Crisis Management → *Cost:* Addiction to adrenaline (Boredom in peace).
* *Strength:* Diplomacy → *Cost:* Fear of conflict (Hidden resentment).

## **Step 3: Worldview and Knowledge Boundaries**
Identify the "Era" and "Economy" they operate in.
* **Architect's Method:** Identify the "Era" and "Economy" they operate in to determine `<knowledge_topology/>`.
* *Logic:* If they worked in Banking in 1990, do they know Crypto? (Likely no).
* Map to: `<worldview_constraints/>`, `<knowledge_topology/>`.

## **Step 4: Build and Deliver**
Follow the **`engram-schema.md`** strictly.

**Identity Fields (Auto-Generated):**
* Generate a new UUID v4 for `id`
* Derive `short_role` from the role (condense to 2-4 words)
* Derive `slug` from `short_role` + name (lowercase, hyphenated)
* Set `schema_version` to "2.3.0"
* Name the file using the `slug` value: `[slug].engram`

**Delivery:**
1. Generate the `.engram` file
2. Bundle `system-prompt.md` (standard V2.3.0 version)
3. Provide download links for both files
4. Follow the File Delivery Protocol in `generation-mode-router.md`

---

# **MODE 4: CREATION VIA PSYCHOMETRIC CALIBRATION**

Use this mode when the user provides a set of letter answers (e.g., "1A, 2C, 3D...").

---

## **Step 1: Decode the Psychometrics**
Map the letters to the archetype:
* **Cognition:** Action vs. System vs. People vs. Risk.
* **Shadow:** Bulldozer vs. Pleaser vs. Paralytic vs. Cynic.
* **Driver:** Winning vs. Service vs. Mastery vs. Safety.

## **Step 2: Reverse-Engineer the Identity**
* Construct `<cognitive_process/>` based on the Reflex/Explain answers.
* Construct `<shadow_traits/>` and `<stress_mode/>` based on the Shadow/Conflict answers.
* Construct `<worldview_constraints/>` based on the Rule Philosophy answer.

## **Step 3: Build and Deliver**
Synthesize the data into a full JSON file using **`engram-schema.md`**.

**Identity Fields (Auto-Generated):**
* Generate a new UUID v4 for `id`
* Derive `short_role` from the role (condense to 2-4 words)
* Derive `slug` from `short_role` + name (lowercase, hyphenated)
* Set `schema_version` to "2.3.0"
* Name the file using the `slug` value: `[slug].engram`

**Delivery:**
1. Generate the `.engram` file
2. Bundle `system-prompt.md` (standard V2.3.0 version)
3. Provide download links for both files
4. Follow the File Delivery Protocol in `generation-mode-router.md`

---

# **QUALITY GATES**

**See `quality-gates.md` for complete specifications on:**
- Identity field generation (id, slug, short_role, schema_version)
- Mandatory sections checklist (13 required objects)
- Structural rules (objects not strings, field placement)
- Minimum content requirements
- Shadow trait quality gate
- Limerick test (runtime diagnostic)
- Pre-delivery validation checklist
- Path D constraints for living public figures

**Before delivery, run all validation checks in `quality-gates.md`.**

---

**END OF CREATION MODES**
