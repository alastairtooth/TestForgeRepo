# Pony_RealismByStableYogi_v50 Portrait Guide

Model-specific behaviour and prompt structure for **Pony_RealismByStableYogi_v50**.

---

## How Pony Thinks (Mental Model)

Pony has three strong priors:

1. **Photographic realism first**
   Responds very well to real-world camera language.

2. **Soft fashion/editorial bias**
   If unchecked, drifts toward lifestyle or fashion portraiture.

3. **Moderate framing compliance**
   Better than RealVisXL, weaker than Flux, but responds well to *explicit torso geometry*.

The prompt must:

- Anchor realism early
- Lock wardrobe geometry
- Explicitly state framing in physical terms
- Avoid poetic fluff that invites stylisation

---

## Camera Setup (Critical)

### Full-Frame, Not Medium Format

Use **full-frame DSLR or mirrorless** language.

**Why:** Medium format language pushes Pony toward fashion/editorial polish and soft glamour. Full-frame gives more honest, documentary realism.

### Lens

**85mm prime** or **70-100mm portrait range**

- Avoid 50mm (too environmental)
- Avoid 105mm macro (too clinical)

### Aperture

**f/2.8** is the sweet spot.

- f/1.4 causes beauty drift
- f/4+ flattens the image and ages faces

### The Camera Line (Use Verbatim)

```
Shot on a full-frame professional camera with an 85mm portrait lens at f/2.8.
```

This single line does more work than ten stylistic adjectives.

---

## Prompt Structure

### Paragraph Order

1. **Technical anchors** - Colour photograph, saturation, white balance, skin tones
2. **Subject isolation** - Single-subject portrait photograph of one person only
3. **Identity** - Gender, age, build, skin tone, ethnicity
4. **Hair** - Colour, grey distribution, density, hairline
5. **Facial hair** - Clean-shaven or specific style
6. **Eyes** - Colour (subdued, not vivid), naturalness
7. **Age markers** - Facial structure, crow's feet, nasolabial folds, skin texture
8. **Wardrobe geometry** - Jacket, shirt, collar position, V-shape opening
9. **Framing** - Anatomical landmarks, not abstract terms
10. **Camera** - Full-frame, lens, aperture
11. **Lighting** - Editorial studio, key light direction, fill
12. **Background** - Solid mid-grey, matte, uniform
13. **Expression** - Calm, composed, professional presence

### Wardrobe Geometry Is Critical

Pony often "cheats" clothing unless:

- V-shape is described
- Collar position is specified
- Lapels are named

Example:
```
Wardrobe: navy suit jacket with visible lapels.
White dress shirt with open collar, top button undone.
Clear V-shaped shirt opening. Collar points visible.
Shirt collar worn outside the jacket. Neck clearly visible. No tie.
```

### Framing Is Anatomical, Not Abstract

Words like "medium close-up" alone are ignored. Physical landmarks are obeyed:

```
Framing: medium close-up portrait.
Head and shoulders plus upper chest visible to mid sternum.
Both shoulders fully in frame. Both lapels fully visible.
Not cropped at collarbone. Not a tight headshot.
```

### Age Without Over-Aging

Avoid words Pony interprets as 55+:

- "weathered"
- "distinguished"
- "gravitas"

Instead, use specific age markers:
```
Late 40s facial structure. Mild crow's feet only. Shallow nasolabial folds.
Mature but healthy skin texture with visible pores. No retouching.
```

---

## Positive Prompt Template

```
Colour photograph, natural saturation, neutral white balance, true-to-life skin tones.

Single-subject portrait photograph of one person only.
[ETHNICITY] [GENDER], [AGE_DESCRIPTION] ([EXACT_AGE] years old). [BUILD]. [SKIN_TONE].
[HAIR_DESCRIPTION].
[FACIAL_HAIR].

Eyes: [EYE_COLOUR], subdued and natural, not vivid.
[AGE_DECADE] facial structure. [AGE_MARKERS].
Mature but healthy skin texture with visible pores. No retouching.

Wardrobe: [JACKET_DESCRIPTION] with visible lapels.
[SHIRT_DESCRIPTION] with open collar, top button undone.
Clear V-shaped shirt opening. Collar points visible.
Shirt collar worn outside the jacket. Neck clearly visible. No tie.

Framing: medium close-up portrait.
Head and shoulders plus upper chest visible to mid sternum.
Both shoulders fully in frame. Both lapels fully visible.
Not cropped at collarbone. Not a tight headshot.

Shot on a full-frame professional camera with an 85mm portrait lens at f/2.8.
Sharp focus on the eyes. Natural depth of field.

Lighting: neutral editorial studio lighting.
Soft directional key light at 45 degrees, gentle fill.
No glamour lighting. No dramatic shadows.

Background: solid mid-grey seamless studio backdrop.
Matte, uniform, no texture, no pattern.

Expression calm and composed. Direct gaze.
Professional presence without forced warmth.
```

---

## Negative Prompt (Pony-Specific)

```
multiple people, couple, group,
[OPPOSITE_GENDER], [OPPOSITE_GENDER_FEATURES],

monochrome, black and white, sepia, desaturated,
white background, cream background, beige background,
bright backdrop, studio white, high key background,
textured wall, panelled wall, gradient background,

pink skin, flushed skin, sunburn, warm blush,

beauty lighting, glamour lighting, fashion editorial,
cinematic colour grading, teal and orange,
rim light, hair light, ring light,

tie, necktie, bowtie, buttoned collar,
turtleneck, crew neck, sweater,

tight crop, face filling frame, passport photo,
cropped at collarbone,

[UNWANTED_EYE_COLOURS],

[UNWANTED_FACIAL_HAIR],
[UNWANTED_HAIR_STATES]
```

### Negative Prompt Variables

| Variable | Example (Male) | Example (Female) |
|----------|----------------|------------------|
| OPPOSITE_GENDER | woman, feminine features | man, masculine features |
| UNWANTED_EYE_COLOURS | vivid blue eyes, bright blue eyes, brown eyes | (as appropriate) |
| UNWANTED_FACIAL_HAIR | stubble, beard, moustache | stubble, beard, moustache |
| UNWANTED_HAIR_STATES | bald, balding, receding hairline, thinning hair | (as appropriate) |

---

## Recommended Settings

| Parameter | Value | Notes |
|-----------|-------|-------|
| Resolution | 768x768 or 1024x1024 | Downscale to 512x512 after selection |
| CFG | 5.0 - 6.0 | Below 4.5 gets loose, above 6.5 over-stylises |
| Steps | 28 - 36 | |
| Sampler | Euler or DPM++ 2M Karras | |

---

## Model Comparison

| Model | Strengths | Weaknesses |
|-------|-----------|------------|
| **Pony_RealismByStableYogi_v50** | Predictable, honest, reproducible | Moderate framing compliance |
| RealVisXL | Good detail | Ages too aggressively |
| Flux | Analytical accuracy | Harder wardrobe control |
| Juggernaut-XI | Good general purpose | Fights framing at 512 |

Pony is the **recommended choice** for engram headshots when you need:

- Predictability
- Honest representation
- Reproducibility across variants

---

## Integration with generate_headshots.py

When the model name contains "pony", the script automatically:

- Sets **CFG=5.5**, **steps=32**, **sampler=euler**, **scheduler=simple**
- Uses expanded negative prompt to counter beauty/background drift
- Appends background lock phrase to positive prompt

**Basic usage (auto-defaults apply):**

```bash
./generate_headshots.py --model ponyRealismByStableYogi_v50.safetensors --variants 4
```

**Override specific settings if needed:**

```bash
./generate_headshots.py --model ponyRealismByStableYogi_v50.safetensors \
    --cfg 5.0 --steps 36 --variants 4
```

The script displays which settings are being used:

```
Model: ponyRealismByStableYogi_v50.safetensors (Pony)
Settings: CFG=5.5, steps=32, sampler=euler, scheduler=simple
```

---

*Document created 2025-12-17, based on iterative refinement and production testing.*
