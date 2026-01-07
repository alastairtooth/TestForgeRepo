# epicrealismXL

## Quirks, Failure Modes, and Workarounds

### Core Personality of the Model

epicrealismXL is:

* Very strong on **cinematic realism**
* Biased toward **attractiveness and polish**
* Aggressively tries to "improve" people unless restrained
* Excellent skin detail but prone to **beauty drift**

Think of it as a fashion photographer who cannot resist fixing things unless explicitly forbidden.

---

## 1. Age Drift (The Big Problem)

### Typical Failure

* 40 to 50 year olds rendered as 30 to 35
* Fine lines softened or removed
* "Healthy glow" creeping in even when undesired

### What Works

You must **anchor age using physical markers**, not numbers alone.

Bad:

```
41 years old
```

Good:

```
41 years old. Visible crow's feet at the outer corners of the eyes. Mild nasolabial folds. Subtle skin laxity around the jawline appropriate for early forties. No cosmetic enhancements.
```

Even better, stack cues:

```
Age is evident through skin texture, not exaggeration. Mature but healthy, clearly past early thirties.
```

### Negative Prompt Reinforcement

epicrealismXL responds well to:

```
youthful, baby face, flawless skin, cosmetic procedures, botox, fillers
```

---

## 2. Wardrobe Disobedience (The Tie Problem)

epicrealismXL loves:

* Ties
* Pocket squares
* "Executive polish"

### Workaround Pattern

Do not rely on "no tie" alone.

Use **positive exclusion**, not just negatives.

In positive prompt:

```
Open collar shirt with visible open neckline. Shirt collar relaxed and spread naturally. No neckwear present.
```

In negative prompt:

```
tie, necktie, cravat, bow tie, formal neckwear, buttoned collar
```

The "buttoned collar" exclusion matters more than you think.

---

## 3. Lighting Control

epicrealismXL defaults to:

* Beauty lighting
* Catchlights
* Soft fill everywhere

### To Get Analytical or Forensic Light

Positive:

```
Controlled studio lighting prioritising structure over flattery. Shadows allowed to remain. Texture preserved.
```

Negative:

```
beauty lighting, ring light, soft fill, glamour lighting, catchlights
```

If you do not explicitly ban catchlights, epicrealismXL will add them.

---

## 4. Colour vs Black and White

epicrealismXL almost never accidentally goes monochrome. If it does, it is usually because of:

* "Editorial" plus "low key" plus "cinematic"

To lock colour:

```
Colour photograph, natural colour reproduction, no monochrome treatment
```

---

## 5. Best CFG and Steps

For portraits:

* CFG: **3.5 to 5**
* Steps: **25 to 32**
* Euler or DPM++ both work, Euler gives slightly harder edges

At 512x512, err slightly higher CFG.

---

## 6. When to Use epicrealismXL

Use it when you want:

* Magazine realism
* Cinematic presence
* Controlled intensity

Avoid it when you want:

* Plain, documentary neutrality
* Bureaucratic or forensic faces without polish

---

*Guide developed for Engram Framework portrait generation. See also: REALVISXL-GUIDE.md, COPAX-TIMELESS-GUIDE.md*
