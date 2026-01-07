# Portrait Prompting Guide

Best practices for AI portrait generation, documented from iterative refinement.

**See also:** [COPAX-TIMELESS-GUIDE.md](COPAX-TIMELESS-GUIDE.md) for model-specific behaviour and the Three-Layer Portrait Consistency Stack.

---

## Core Principles

The goal is **removing internal contradictions**, **tightening signal**, and **making the model's job easier** - not adding more detail.

---

## Camera and Technical Settings

### Focal Length Realism

Choose consistent camera/lens combinations:

| Format | Portrait Focal Length | Notes |
|--------|----------------------|-------|
| Full-frame | 85mm | Classic editorial headshot |
| Full-frame | 105mm | Tighter compression |
| Medium format | 110mm-120mm | Equivalent field of view |

**Do not** specify 85mm on medium format - this confuses the model as 85mm is wide on medium format.

### Aperture

Use **f/2.8** for editorial portraits. f/1.4 is rarely used professionally (too shallow, edge softness). The model has internalised photographic conventions.

---

## Lighting Language

### Avoid Contradictions

If you describe:
- Low-key lighting
- High contrast
- Minimal fill
- Single key light

Then you are describing **dramatic lighting by definition**. Do not exclude "dramatic lighting" in your negative prompt - it creates oscillation.

### Better Framing

Instead of "forensic quality with defined shadows", use:
> analytical lighting that reveals facial structure and form without theatrical emphasis

This keeps intent without triggering cinematic drift.

---

## Expression Anchoring

### The Problem

Stacking emotional descriptors diffuses the signal:
> neutral expression, faint trace of amusement, competent and unsettling, controlled assessment

The model averages these, producing something generic.

### The Solution

Anchor emotional intent to a specific location:
- "Tension carried in the eyes, not the mouth"
- "Mouth relaxed, eyes assessing"
- "Expression neutral, gaze intent and uninviting"

Pick one. Do not stack.

---

## Negative Prompt Hygiene

### Remove Redundant Exclusions

If you specify something positively, excluding its opposite is redundant:

| Positive | Redundant Negative |
|----------|-------------------|
| f/2.8 | f/1.4 |
| No grain | film look, vintage |
| Natural skin texture | smooth skin |
| Cool colour temperature | warm lighting (sometimes) |

Redundancy weakens signal strength.

### Keep Working Exclusions

Exclusions that do real work:
- Specific unwanted styles (Instagram filter, beauty lighting)
- Unwanted elements (tie, glasses, beard - if not wanted)
- Cultural accuracy guards (lightened skin, westernised features)
- Anti-AI markers (catchlights, sparkle, perfect skin)

---

## Seed Strategy

### The Range

FLUX uses 64-bit integers: 0 to 18,446,744,073,709,551,615

### The Problem

Seeds like 42, 137, 256, 512 are absurdly close together - like picking adjacent grains of sand on a beach.

### The Solution

Use widely spaced seeds:
- 137
- 894721356
- 1847293650182

Or generate random large numbers for each batch.

### Seed Behaviour

Some seeds may have "locked" behaviours (e.g., always producing B&W). If a seed consistently produces unwanted output regardless of prompt, discard it.

---

## Prompt Structure: Parameter Blocks (Critical)

Diffusion models do not parse prose like humans. They respond to **token salience, ordering, and semantic buckets**. A single dense sentence with no hierarchy causes:

- Features competing at equal weight
- Age exaggeration
- Expression flattening
- Wardrobe disappearing

### The Problem with Prose Prompts

This fails:
```
British man age 41, mixed heritage, warm medium brown skin tone, lean build with upright bearing, dark brown eyes with observational intensity narrowed slightly as if assessing, gaze directed past the lens...
```

Problems:
- No visual anchor (models want "photograph" before demographics)
- Everything competing at equal weight
- Interpretive language ("as if assessing") instead of geometry
- Age markers unbounded (models escalate)
- Wardrobe buried at the end (low priority)

### The Solution: Parameter Blocks

Structure prompts as **discrete blocks**, not prose. Each block is a semantic bucket the model can parse independently.

**Block order matters.** Visual medium first, identity second, then descending specificity.

### Single Subject Lock (Critical)

Always include an explicit single subject lock after the medium anchor:

```
Single subject only. One person. Solo portrait.
```

Without this, models may satisfy the description using multiple compatible people. Pony weights positive structure higher than negatives, so "no group" in negative prompt alone is insufficient.

### Reusable Template

```
[BLOCK 1: MEDIUM ANCHOR]
Colour photograph, neutral white balance, natural skin tones.

[BLOCK 2: SINGLE SUBJECT LOCK]
Single subject only. One person. Solo portrait.

[BLOCK 3: SUBJECT IDENTITY]
[Nationality] [gender], [exact age] years old.
[Skin tone with undertone], [build], [posture].

[BLOCK 4: FACIAL STRUCTURE AND AGE - BOUNDED]
[Age decade] facial structure.
[Specific age marker] only.
[Specific age marker] only.
No sagging, no deep wrinkles, no aged appearance.

[BLOCK 5: EYES AND EXPRESSION - GEOMETRIC]
[Eye colour].
[Eye geometry - muscle state, not psychology].
[Gaze direction - spatial, not interpretive].
[Mouth state - physical position].

[BLOCK 6: HAIR AND GROOMING]
[Hair colour] with [grey distribution if any].
[Style and length].
[Texture].
[Facial hair state].

[BLOCK 7: WARDROBE - EDITORIAL]
[Structured garment type and colour - jacket, blazer, shirt].
[What is underneath].
No knitwear, no sweaters, no textured fabrics.
No logos or branding.

[BLOCK 8: FRAMING]
Head and shoulders portrait.
Upper torso visible.
Both shoulders fully in frame.
Single person centered in frame.

[BLOCK 9: LIGHTING AND BACKGROUND]
Neutral editorial studio lighting.
Soft directional key light.
Plain neutral grey background.
```

### Translation Rules: Psychology → Geometry

Diffusion models struggle with interpretive language. Translate psychology into muscle states.

| Psychology (Fails) | Geometry (Works) |
|-------------------|------------------|
| "observational intensity" | "eyes slightly narrowed" |
| "as if assessing" | "gaze directed past lens" |
| "focused demeanour" | "single vertical line between eyebrows" |
| "quiet confidence" | "neutral mouth, jaw relaxed" |
| "sceptical expression" | "one eyebrow marginally raised" |
| "alert presence" | "eyes open, direct gaze" |

### Age Marker Bounding

Unbounded age markers cause drift into 50s-60s faces. Always constrain:

| Unbounded (Dangerous) | Bounded (Safe) |
|----------------------|----------------|
| "crow's feet" | "light crow's feet at outer corners only" |
| "nasolabial folds" | "moderate nasolabial folds only" |
| "lines on forehead" | "single faint horizontal line" |
| "aged skin" | "early 40s facial structure, no sagging" |

### Wardrobe: Lifestyle vs Editorial Priors

**Critical for Pony:** Certain wardrobe terms trigger lifestyle/family photography priors instead of editorial headshots.

| Lifestyle Prior (Avoid) | Editorial Prior (Use) |
|------------------------|----------------------|
| sweater | structured jacket, blazer |
| jumper | plain crew neck shirt |
| knitwear | cotton shirt |
| cable knit | studio wardrobe |
| textured weave | editorial styling |
| cardigan | professional attire |

**Why this happens:** Textured knitwear (crew neck sweaters, cable knit, neutral colours) is heavily associated with lifestyle, heritage, and family photography datasets.

**If you must use crew neck:**
```
Plain smooth cotton crew neck shirt, studio wardrobe, editorial styling.
```

Never say "sweater", "jumper", "knit", or "textured weave" unless you want lifestyle/family outputs.

### Wardrobe Geometry

Models need geometric cues, not just garment names:

```
Navy structured jacket or blazer.
Plain crew neck shirt underneath.
No knitwear, no sweaters, no textured fabrics.
No logos or branding.
```

This tells the model:
- Garment structure (jacket vs knitwear)
- What is underneath
- What is explicitly NOT present
- Editorial context

---

## Interview-Based Methodology

For engram portraits, extract appearance through structured questions:

1. Physical basics (age, ethnicity, build, hair, eyes, distinctive features)
2. Working demeanour (natural expression, body language when focused)
3. Professional dress (specific items, colours, what it communicates)
4. Portrait context (how they want to be perceived)
5. Lighting and mood (preferences for feel and atmosphere)

Let the subject define themselves rather than imposing assumptions.

---

## Age Anchoring (Critical for Copax_TimeLess)

### The Problem

Copax_TimeLess is optimised for "timeless" aesthetics and commercial portrait realism. This means it has strong learned priors that:
- Default to late 20s to mid-30s faces
- Smooth age cues unless explicitly anchored
- Treat numeric age as soft guidance, not a constraint

Saying "41 years old" is advisory, not binding. The model will generate a 35-year-old interpretation unless you force biological ageing signals.

### Why "No Retouching" Is Not Enough

"No retouching" prevents extreme smoothing but doesn't force visible age markers. The model can still output a biologically implausible but "natural-looking" 30-year-old.

### Low CFG Amplifies Priors

At CFG 3.5 (good for realism), descriptive adjectives weaken first. Age, profession, and authority are the first casualties.

### The Solution: Copax Age-Lock Block

Use this as a dedicated paragraph in your prompt. Do not scatter age cues - group them:

```
Age realism anchor: early-to-mid 40s appearance. Subtle but visible signs of age appropriate to 41 years old. Fine lines around eyes visible at rest, not only when smiling. Slight softening of jawline compared to youth. Mild nasolabial definition. Skin texture shows lived-in quality, not youthful tautness. Facial structure reads as mature adult, not late 20s or early 30s.
```

Key elements:
- **"At rest"** is critical - Copax hides age unless forced into neutral expressions
- **"Compared to youth"** creates a contrast reference
- **"Reads as mature adult"** counteracts TimeLess bias

### Optional Reinforcement (if still skewing young)

```
Not youthful, not de-aged, not idealised. Explicitly not a young professional.
```

Negative phrasing works here - Copax responds to identity negation better than most Flux variants.

### Negative Prompt Additions for Age

Add to your negative prompt:
```
youthful face, de-aged appearance, late 20s, early 30s
```

Use age ranges, not just "young" - Copax responds better to specific ranges.

### Consistency Across Multiple 40s Portraits

**Rule 1:** Lock one invariant description and reuse verbatim:
```
Facial age reads as early-to-mid 40s. Mature adult appearance with subtle age markers. Not youthful.
```

**Rule 2:** Vary context (lighting, clothing, background), not face description.

**Rule 3:** Do not raise CFG to force age - it backfires and beautifies.

### Diagnostic Checklist

After generation, ask:
- Are fine lines visible without a smile?
- Does the jawline look slightly softened?
- Does the face read as "experienced" rather than "aspirational"?

If no, strengthen the Age realism anchor, not the rest of the prompt.

---

## LoRA Strategy for Portrait Realism

### Core Rule

**Never stack more than 2 LoRAs for portrait realism.** Three almost always pushes you into "handsome stock photo man" territory.

Think in terms of: **one structural LoRA + one texture/lighting LoRA**.

### Recommended Stack

**Default (usually sufficient):**
```
SDXL_FILM_PHOTOGRAPHY_STYLE_V1 @ 0.25
```

**If skin looks slightly too smooth:**
```
SDXL_FILM_PHOTOGRAPHY_STYLE_V1 @ 0.22
SDXL_NATURAL_SKIN_TEXTURE @ 0.18
```

**If framing drifts:**
```
SDXL_FILM_PHOTOGRAPHY_STYLE_V1 @ 0.20
SDXL_NATURAL_SKIN_TEXTURE @ 0.18
SDXL_EDITORIAL_PORTRAIT @ 0.12
```

### LoRAs to Avoid

These will sabotage age anchoring and collapse identity diversity:

- ❌ "Handsome Man", "Male Model", "Attractive Face"
- ❌ Beauty, glamour, fashion, Vogue-style LoRAs
- ❌ Cinematic colour grading LoRAs
- ❌ Portrait lighting LoRAs trained on influencers
- ❌ De-ageing or "youthful skin" LoRAs
- ❌ Camera or lens LoRAs (prompt language does this better)

### Anti-AI Polish Line

Add this near the top of the prompt to suppress latent AI portrait polish:

```
Real person photographed by a human photographer, not a stylised portrait.
```

---

## Quality Checklist

Before generating:

- [ ] Camera format and focal length are consistent
- [ ] Aperture is realistic for the style (f/2.8 for editorial)
- [ ] Lighting description doesn't contradict negative prompt
- [ ] Expression is anchored to one location
- [ ] No redundant exclusions in negative prompt
- [ ] Seeds are widely spaced
- [ ] Cultural accuracy considerations addressed

---

*Document created 2025-12-16, based on iterative refinement of Silas Vane portrait generation.*
