# Juggernaut-XI-v11

## Practical Quirks & Prompting Guide (Portrait Edition)

---

## 1. Core Model Personality

Juggernaut-XI-v11 is:

* **Photographic-first**
* **Face-prioritising**
* **Conservative with composition**
* **Very literal with strong nouns, weaker with negations**

Think of it as: "A very competent commercial portrait photographer who has strong habits."

---

## 2. Core Model Biases

### 2.1 Headshot Prior (Very Strong)

Default behaviour:
* Tight crop, face dominant
* Chin and forehead close to frame edges
* Face filling 70-85% of frame

**Fix:** Use spatial anatomy language, not abstract framing terms.

### 2.2 Age Drift (Gender-Skewed)

* **Men:** Ages up aggressively (receding hair, weathering)
* **Women:** Ages down subtly (smoothing, youthful bias)

**Fix:** Age must be locked structurally, not just numerically.

### 2.3 Wardrobe Completion Bias

Juggernaut loves:
* Ties with suits
* Buttoned collars
* "Finished" corporate looks

**Fix:** Describe clothing as *geometry*, not semantics. Describe absence as physical state.

### 2.4 Background Drift

Once portraits become "editorially correct", background drifts to light/cream unless over-constrained.

**Fix:** Use relational constraints ("darker than skin tone") and explicit negatives.

### 2.5 Eye Colour Collapse

At low CFG (3-4), grey-blue eyes collapse to brown unless constrained.

**Fix:** Use negative constraints (brown eyes, hazel eyes) rather than positive reinforcement.

### 2.6 Skin Warmth

"Colour photograph, natural saturation" increases red channel weight, causing pink/flushed skin.

**Fix:** Add "cool-neutral undertone, minimal redness" and negative "pink skin, flushed skin, rosy cheeks".

---

## 3. Recommended Settings

For 512x512 portraits:

* **CFG:** 3.0-4.0 (higher causes stylisation and age exaggeration)
* **Steps:** 25-30
* **Sampler:** Euler or DPM++ 2M
* **Resolution:** 512x512 for batch identity sets, 768x768 for hero images

---

## 4. Prompt Block Structure

Juggernaut responds best to **layered blocks**, each doing one job. Order matters.

### Recommended Block Order

1. Colour & Medium Lock
2. Identity (single subject, nationality, age)
3. Physical Description (build, skin, eyes)
4. Age Realism Lock (structural constraints)
5. Hair & Grooming
6. Clothing (with geometry, not just names)
7. Composition (spatial anatomy)
8. Lighting
9. Background (with relational constraints)
10. Expression

---

## 5. Critical Fix Patterns

### 5.1 Collar Geometry (The Missing Piece)

**Bad:**
```
White shirt with open collar, top button undone.
```

**Good:**
```
White dress shirt clearly visible.
Open collar with both collar points visible.
V-shaped shirt opening below the neck.
White fabric visible at the base of the throat and upper chest.
No undershirt.
```

**Negative:**
```
crew neck, t-shirt, undershirt, jumper, polo shirt
```

### 5.2 Framing Override

**Use at least three phrasing variants:**
```
Head and shoulders portrait.
Both shoulders fully visible.
Upper chest visible to mid-sternum.
Jacket lapels fully visible.
Neck and collar area occupy lower third of the frame.
Camera distance set to include collarbones and upper chest, not a face crop.
```

**Negative:**
```
tight crop, face dominant, passport photo, chin cropped, forehead cropped
```

### 5.3 Background Lock

```
Background:
Mid-grey studio backdrop.
Cool neutral grey, RGB-balanced.
Flat matte surface, no texture, no gradient.
Background darker than skin tone.
```

**Negative:**
```
white background, cream background, off-white background, light grey background
```

### 5.4 Skin Tone Lock

**Positive:**
```
Pale skin with cool-neutral undertone, minimal redness, no flushed cheeks.
```

**Negative:**
```
pink skin, flushed skin, rosy cheeks, warm undertone
```

### 5.5 Eye Colour Lock

Use **negative constraints** at low CFG:
```
brown eyes, hazel eyes, warm eye tones
```

### 5.6 Hair Density (Men)

```
Full hair density with intact hairline.
No recession at temples, no thinning at crown.
```

**Negative:**
```
bald, balding, receding hairline, thinning hair, exposed scalp
```

---

## 6. Production-Stable Portrait Template

### Positive Prompt Structure

```
Colour photograph, natural colour saturation, true-to-life skin tones.

Single person portrait of a [NATIONALITY] [GENDER], [AGE] years old.
[BUILD] build, [SKIN TONE] skin with cool-neutral undertone, minimal redness, no flushed cheeks.
[FACIAL FEATURES].
[EYE COLOUR] eyes with [QUALITY], [EXPRESSION DETAIL].

[AGE DECADE] facial structure.
[AGE MARKERS - mild crow's feet, shallow nasolabial folds, etc.]
Skin texture mature but healthy.

Full hair density with intact hairline.
[HAIR COLOUR AND STYLE].
[GROOMING - clean shaven / stubble / beard].

[CLOTHING ITEM].
[SHIRT/TOP with geometry description].
[COLLAR GEOMETRY if applicable].
[VISIBLE FABRIC DETAILS].

Composition:
Head and shoulders portrait.
Both shoulders fully visible.
Upper chest visible to mid-sternum.
[SPECIFIC CLOTHING ELEMENTS] fully visible.
Neck and collar area occupy lower third of the frame.
Camera distance set to include collarbones and upper chest, not a face crop.

Neutral editorial lighting, soft but directional.

Background:
Mid-grey studio backdrop.
Cool neutral grey, RGB-balanced.
Flat matte surface, no texture, no gradient.
Background darker than skin tone.

Expression [QUALITY], [SPECIFIC DETAIL].
[MOOD carried where - eyes, mouth, etc.].
```

### Negative Prompt Structure

```
two people, multiple people,
[WRONG EYE COLOURS],
[UNWANTED FACIAL HAIR],
[HAIR PROBLEMS - receding, thinning, bald],
[UNWANTED CLOTHING - tie, wrong neckline types],
tight crop, face dominant, passport photo,
black and white, monochrome, desaturated,
beauty lighting, glamour, blurry,
white background, cream background, off-white background, light grey background,
pink skin, flushed skin, rosy cheeks, warm undertone
```

---

## 7. Common Failure Modes & Fixes

| Problem | Cause | Fix |
|---------|-------|-----|
| Too tight crop | Headshot prior | Multi-anchor framing + "lower third" cue |
| Tie appears | Wardrobe completion | Describe open collar as geometry |
| Wrong eye colour | Low CFG collapse | Use negative constraints |
| Pink/flushed skin | Colour realism default | Cool undertone + negatives |
| White/cream background | Editorial association | "Darker than skin tone" + negatives |
| Balding | Male age bias | Explicit hair density + negatives |
| Too old | Age exaggeration | Structural age lock, avoid "distinguished/gravitas" |

---

## 8. Mental Model

When prompting Juggernaut-XI-v11, think in **three layers**:

1. **Identity layer** (ethnicity, age bracket, hair density, eye tone)
2. **Constraint layer** (what aging looks like AND what it must not become)
3. **Spatial layer** (camera distance, anatomy visible, negative crop penalties)

If one layer is weak, Juggernaut defaults to its priors.

---

*Guide developed for Engram Framework portrait generation. Field-tested December 2025.*
