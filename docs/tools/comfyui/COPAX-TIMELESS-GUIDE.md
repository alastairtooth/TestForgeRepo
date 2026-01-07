# Copax_TimeLess Portrait Consistency Guide

A practical, model-specific guide to building a portrait consistency stack for **Flux1D_Copax_TimeLess.safetensors**, optimised for **512x512 headshots**, with a strong focus on **identity stability, age locking, and mood control**.

Written from field experience with Copax_TimeLess style models, not generic diffusion advice.

---

## 1. Understanding Copax_TimeLess Quirks

Copax_TimeLess is optimised for:

* Clean editorial realism
* Neutral "timeless" attractiveness
* Mid-30s facial priors unless explicitly overridden

### Core Quirks

**1. Age regression bias**

* The model strongly collapses faces toward **30–35**
* "41 years old" alone is *not* enough
* It interprets age as metadata, not morphology

**2. Beauty normalisation**

* It subtly smooths:
  * Under-eye hollows
  * Nasolabial folds
  * Skin unevenness
* Even when "no retouching" is specified

**3. Warmth default**

* Even serious prompts drift toward "approachable professional"
* Neutral or sceptical expressions often soften

**4. High CFG instability**

* CFG above ~4.5 increases:
  * Youth creep
  * Facial homogenisation
  * Editorial prettiness

Keep CFG at 3.5 for best results.

---

## 2. The Three-Layer Portrait Consistency Stack

To control Copax_TimeLess, think in **three explicit layers**, always in this order:

1. **Identity Lock**
2. **Age Lock**
3. **Mood / Intent Lock**

If any layer is vague, the model will overwrite it.

---

## 3. Identity Lock (Who this person is, physically)

This must be **descriptive, not flattering**.

### What Works

* Specific but ordinary features
* Asymmetry
* Negative space (what they *don't* have)

### Identity Micro-Template

```
[Ethnicity + heritage], [gender], [exact age].
Face with ordinary proportions rather than striking features.
Subtle facial asymmetry, uneven eyelid height, slight variation in cheek volume.
Bone structure fully developed, not youthful.
No cosmetic enhancement.
```

### Why This Matters

Copax_TimeLess "beautifies" unless you anchor *ordinariness*. Phrases like:

* "unremarkable features"
* "not conventionally handsome"
* "ordinary facial proportions"

…are extremely effective.

---

## 4. Age Lock (The Most Important Section)

This is where most prompts fail.

### Rule 1: Never rely on a single age number

You must describe **age artefacts**, not age labels.

### Rule 2: Age cues must appear in 3 different places

* Skin
* Eyes
* Facial structure

### Reusable Age-Lock Micro-Template (40–45)

Paste this verbatim into any prompt:

```
Clearly in early forties, not younger.
Visible fine lines at outer corners of eyes (crow's feet).
Subtle nasolabial folds present at rest.
Mild under-eye hollowing appropriate for age.
Skin texture shows lived-in detail, not youthful smoothness.
Facial fat slightly redistributed, not firm or tight.
Expression and facial structure reflect adult maturity, not youth.
```

### Optional Hard Reinforcement Line (use sparingly)

```
Does not resemble someone in their 30s.
```

This line is surprisingly effective with Copax_TimeLess.

---

## 5. Mood and Psychological Consistency

Copax_TimeLess defaults to "pleasant professional".

To avoid this, you must define **internal state**, not emotion.

### What Works Better Than Emotions

Instead of:

* serious
* calm
* confident

Use:

* assessment
* reserve
* controlled attention
* professional distance

### Mood Lock Examples

```
Expression shows controlled attentiveness rather than warmth.
Emotionally neutral, observant, internally focused.
No performative friendliness.
```

This keeps the face adult and grounded.

---

## 6. Lighting as an Age Control Tool

Lighting is your **secondary age lock**.

### For Older Realism (40s+)

* Directional light
* Some shadow retention
* Avoid beauty light keywords

### Recommended Lighting Block

```
Single key light at 45 degrees.
Minimal fill.
Shadows preserved, not lifted.
Lighting reveals structure rather than smoothing it.
```

### Avoid

* "soft flattering light"
* "beauty lighting"
* "even illumination"

Those erase age.

---

## 7. Wardrobe Bias (The Tie Problem)

Copax_TimeLess was trained heavily on corporate/editorial headshots where "suit" strongly implies "tie".

### Why Ties Keep Appearing

Negative prompts are soft discouragement, not hard bans (especially at CFG 3.5). When you say "charcoal suit, white shirt, no tie", the model:
- Activates a high-confidence formal portrait cluster
- That cluster statistically includes a tie
- Resolves the conflict by quietly reintroducing the tie

### Fix 1: Replace "suit" with "open jacket" language

Instead of:
```
Charcoal suit, white shirt, no tie, top button undone.
```

Use:
```
Charcoal tailored jacket worn open over a white shirt with the collar open, top button undone. No neckwear of any kind.
```

Why: "Tailored jacket worn open" breaks the formal suit latent. "Collar open" is a strong anti-tie visual cue.

### Fix 2: Add a hard wardrobe constraint block

Add as its own paragraph:
```
Wardrobe constraint: open collar only. No tie, no neckwear, no cravat, no bow tie, no formal neck accessory.
```

Short declarative constraints work well at low CFG.

### Fix 3: Visual contradiction anchoring (last resort)

Explicitly describe the absence:
```
The open shirt collar is clearly visible, with no fabric or accessory crossing the neckline.
```

This forces the model to render the negative space.

### Negative Prompt

Replace "tie" with:
```
tie, bow tie, cravat, neckwear
```

Closes semantic loopholes.

### Rule of Thumb

- Never say "no tie" without also describing an open collar
- Never say "suit" unless you want full formality
- Describe what occupies the neckline, or the model will decide for you

---

## 8. Camera and Framing for 512x512

Copax_TimeLess behaves differently at lower resolution.

### Best Practices for 512x512 Headshots

* Head and shoulders, not tight crop
* 85mm or equivalent
* f/2.8 to f/4

### Avoid

* f/1.4 (forces youth)
* extreme sharpness language
* cinematic grading

---

## 8. Colour Lock (Preventing Unwanted B&W)

Copax_TimeLess will "upgrade" seriousness into monochrome unless restrained.

### Why B&W Happens

Four signals converge to trigger monochrome:

1. **Editorial/forensic language** - "analytical", "forensic", "controlled", "assessment", "neutral" correlate with documentary/archival photography
2. **Low-key + cool temperature** - cool + low-key + minimal fill collapses colour channels
3. **No colour anchors** - colour is treated as optional unless reinforced
4. **Negative prompt removes warmth** - further pushes away from colour cues

### Colour-Lock Micro-Template (Required)

Add immediately after the first descriptive line:

```
Full-colour photographic portrait. Natural colour image with realistic skin tones and accurate colour reproduction. Not black and white, not monochrome, not desaturated.
```

### Lighting Clarification

Change "cool colour temperature" to:

```
Cool-neutral colour temperature, retaining full colour information.
```

This prevents colour channel collapse.

### Negative Prompt Addition

Add to the **top** of your negative prompt:

```
black and white, monochrome, grayscale, desaturated image
```

### Quick Diagnostic

If you get unexpected B&W:
- Did you explicitly say "colour"?
- Did you stack seriousness + analysis + neutrality + low-key?
- Did you remove warmth without adding a colour anchor?

---

## 9. Negative Prompt Strategy

Do not overdo negatives.

### Add Explicit Age Negatives

```
youthful face, baby skin, smooth under eyes, early 30s appearance
```

### Remove Anything That Contradicts Positives

For example, if you want neutral light:

* Do not ban all warmth unless necessary
* Do not ban grain if you are also asking for realism

Copax_TimeLess sometimes treats heavy negatives as "creative intent".

---

## 9. Consistency Across Multiple Images (Same Person)

### Use a Fixed "Identity Anchor Paragraph"

Every image of the same person must reuse this **verbatim**.

Example:

```
Same individual across all images.
Facial structure, proportions, and asymmetry remain consistent.
No reinterpretation of features.
```

This helps surprisingly well, even without ControlNet.

---

## 10. Debugging Checklist When Images Look Too Young

When a generation looks too young, check:

- [ ] Did you describe **skin ageing artefacts**?
- [ ] Did you preserve **shadow**?
- [ ] Did you avoid "approachable", "friendly", "warm smile"?
- [ ] Is CFG ≤ 4?
- [ ] Did you accidentally include "soft", "flattering", or "editorial beauty"?

If 2 or more are missing, youth creep is expected.

---

## 11. Example: Compact, Age-Stable 512x512 Prompt Skeleton

Reusable template:

```
[Identity Lock paragraph]

[Age Lock micro-template]

[Clothing + framing]

Professional editorial headshot.
Shot on full-frame camera, 85mm lens, f/2.8.
Single key light at 45 degrees, minimal fill.
Shadows preserved, structure visible.
Plain matte background.

Emotionally neutral, observant, controlled presence.
```

---

## Final Thought

Copax_TimeLess is not broken. It is **optimised for editorial timelessness**, which silently means "late 20s to mid-30s unless forced otherwise".

Once you treat **age as morphology**, not metadata, it becomes very predictable.

---

*Document created 2025-12-16*
