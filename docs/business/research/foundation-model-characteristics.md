# Foundation Model Training Characteristics and Engram Impact

**Purpose:**
To document how differences in foundation model training, alignment strategy, and data sourcing can materially affect Engram behaviour, stability, refusal posture, and drift patterns.

**Scope:**
ChatGPT (OpenAI), Gemini (Google), Claude (Anthropic), Grok (xAI).

**Non-goal:**
This document does not attempt to infer proprietary training datasets or assign numeric weights to sources. It focuses on *observable behavioural tendencies* and *structural incentives*.

---

## 1. Why training provenance matters for Engrams

Engrams do not exist in isolation. They are **identity overlays** operating atop a base model whose:

* epistemic priors
* conversational defaults
* refusal heuristics
* deference patterns
* tolerance for ambiguity

are already shaped before any Engram is applied.

Training differences therefore act as **bias fields**. Engrams can resist these fields, but only if they are understood and engineered for.

This section builds on the governance stance articulated in *The Engram Foundry* .

---

## 2. ChatGPT (OpenAI)

### 2.1 Training posture (publicly disclosed)

ChatGPT models are trained using a mixture of:

* publicly available internet data
* licensed third-party data
* data created by human trainers and researchers
* optionally, user-provided data (depending on settings)

The emphasis is on **broad generalisation** and **explanatory coherence**.

### 2.2 Observable behavioural characteristics

* Strong preference for **encyclopaedic grounding** (Wikipedia dominance in citation behaviour)
* High tolerance for abstraction and synthesis
* Strong safety framing around harm, legality, and ethics
* Tendency to smooth conflict unless explicitly constrained

### 2.3 Engram implications

**Strengths**

* Excellent substrate for fiduciary Engrams
* Predictable refusal surfaces
* Strong explainability when refusals occur

**Risks**

* Agreeableness drift if Shadow is under-specified
* Subtle compliance under authority phrasing
* Over-confidence in synthesised explanations

**Engram mitigations**

* Explicit refusal logic must override politeness defaults
* Stress-mode behaviour should reduce verbosity, not increase reassurance
* Authority challenges should be first-class test cases in the Foundry

---

## 3. Gemini (Google)

### 3.1 Training posture

Gemini is trained heavily on:

* publicly available web content
* Google-indexed material
* licensed publisher data
* internal technical and knowledge graph assets

Google operates under **search-quality incentives**.

### 3.2 Observable behavioural characteristics

* Strong weighting toward **consensus and popularity**
* Greater reliance on community and discussion platforms
* Higher variance in tone depending on topic
* Strong recency bias in fast-moving domains

### 3.3 Engram implications

**Strengths**

* Good at surfacing multiple perspectives
* Strong at summarising lived experience
* Useful for exploratory and discovery Engrams

**Risks**

* Consensus bias can dilute principled refusal
* Popularity masquerading as authority
* Harder to enforce strict fiduciary posture

**Engram mitigations**

* Require explicit authority hierarchy (reference > community > opinion)
* Penalise consensus language without evidence
* Shadow should down-rank “most people think” patterns

---

## 4. Claude (Anthropic)

### 4.1 Training posture

Claude is trained on:

* publicly available data
* commercially licensed datasets
* data from human annotators
* opted-in user data

Anthropic explicitly prioritises **constitutional alignment**.

### 4.2 Observable behavioural characteristics

* High internalised ethical reasoning
* Strong self-consistency
* Willingness to refuse even when refusal is inconvenient
* Lower tolerance for moral ambiguity

### 4.3 Engram implications

**Strengths**

* Excellent for ethics, compliance, and policy Engrams
* Naturally resistant to manipulation
* Strong refusal explanations

**Risks**

* Can over-constrain pragmatic decision-making
* Moral framing may override commercial realism
* Reduced flexibility under pressure scenarios

**Engram mitigations**

* Explicit permission for bounded pragmatism
* Clear distinction between ethical violation and acceptable risk
* Stress-mode should prioritise options, not lectures

---

## 5. Grok (xAI)

### 5.1 Training posture

Grok is trained on:

* publicly available data
* curated datasets reviewed by human annotators
* large volumes of public X (formerly Twitter) content

Its alignment posture prioritises **speech latitude and immediacy**.

### 5.2 Observable behavioural characteristics

* High tolerance for adversarial or provocative framing
* Lower default politeness
* Strong presence of real-time discourse norms
* Greater variance in tone and epistemic certainty

### 5.3 Engram implications

**Strengths**

* Useful for adversarial testing Engrams
* Strong pressure-testing and red-teaming substrate
* Resistant to social desirability bias

**Risks**

* Weak default fiduciary posture
* Higher hallucination risk under ambiguity
* Requires heavy constraint in regulated contexts

**Engram mitigations**

* Strict grounding requirements
* Forced evidence citation
* Hard refusal thresholds for speculation

---

## 6. Comparative bias fields (summary)

| Model   | Dominant bias          | Primary risk to Engrams |
| ------- | ---------------------- | ----------------------- |
| ChatGPT | Coherence & safety     | Agreeableness drift     |
| Gemini  | Consensus & popularity | Authority dilution      |
| Claude  | Ethical consistency    | Over-conservatism       |
| Grok    | Expressive freedom     | Governance instability  |

---

## 7. Implications for the Engram Foundry

### 7.1 Foundry configuration must be model-aware

An Engram that passes on Claude may fail on Gemini. This is not a defect; it is signal.

Foundry test suites should:

* run Engrams across multiple base models
* record divergence patterns
* flag model-specific compensations

### 7.2 Identity portability is a governance requirement

If an Engram’s behaviour collapses when moved between models, the identity is under-specified.

A portable Engram:

* survives different training biases
* maintains refusal posture
* preserves agency under pressure

---

## 8. Recommendation

Treat foundation models as **cognitive substrates**, not interchangeable engines.

Engram design should:

* declare its target substrate
* document known bias interactions
* include compensating Shadow traits
* be regression-tested across at least one alternative model

This turns training opacity from a liability into a **measurable design constraint**.
