# RealVisXL

## Quirks, Failure Modes, and Workarounds

### Core Personality of the Model

RealVisXL is:

* More literal
* Less glamorous
* Better at **documentary realism**
* Slightly flatter, but more obedient

Think passport office photographer who studied lighting properly.

---

## 1. Age Handling (The Aggressive Ageing Problem)

RealVisXL has a strong, opinionated prior about "realism". For men in their late 30s to 50s it **over-indexes on age markers** unless explicitly constrained.

### Why It Happens

RealVisXL was trained with a heavy bias toward:

* Stock photography
* Documentary realism
* Unflattering but "truthful" facial variance

For men, age ≥ late 30s strongly correlates with:

* Receding hairlines
* Thinning crowns
* Deeper nasolabial folds
* Forehead dominance
* Lower facial fat

The model treats "41-year-old man" as: "This person should visibly read as older even at a glance."

### The Core Mistake

People say:

```
41 years old, realistic, no retouching
```

To RealVisXL, this means maximum age markers, zero aesthetic restraint.

### The Fix: Age Framing, Not Age Declaration

Instead of only stating age, you must contextualise how the age presents.

Add one of these phrases verbatim:

* "age is present but not dominant"
* "appears early 40s rather than late 40s"
* "well-maintained appearance appropriate for early 40s"
* "no exaggerated age markers"

### Explicitly Down-Weight Ageing Features

Add to positive prompt:

```
subtle age lines only, no deep wrinkles, no sagging skin, no heavy jowls
```

Add to negative prompt:

```
deep wrinkles, pronounced nasolabial folds, heavy brow, sagging cheeks
```

---

## 2. The Baldness Problem (RealVisXL's Biggest Quirk)

RealVisXL treats "male" + "40s" + "realistic" as a strong hair-loss prior, especially when:

* Hair description is brief
* Lighting is low-key
* Expression is serious

If hair is not actively anchored, the model defaults to receding temples, thinning crown, higher forehead.

### The Fix: Anchor Hair Structurally, Not Stylistically

Bad:

```
dark brown hair, neatly styled
```

Good:

```
full head of hair, intact hairline, no recession, even density across crown
```

Better:

```
full head of dark brown hair, intact hairline with no recession, even density at temples and crown, hair thickness consistent with early 40s
```

Add to negative prompt:

```
receding hairline, thinning hair, bald spot, widow's peaks, high forehead
```

---

## 3. Tiredness vs Ageing

RealVisXL can also make people look tired instead of aged.

Use:

```
Age visible through natural skin detail, not fatigue. Healthy, well-rested appearance appropriate for age.
```

Avoid:

```
weathered, worn, tired
```

Those push it into misery instead of maturity.

---

## RealVisXL Age-Control Micro-Template (Reusable)

Paste this block into any RealVisXL portrait prompt and adapt the numbers.

### Positive Prompt Insert (Age + Hair Lock)

```
Age is visible but restrained. Appears early 40s rather than late 40s.
Subtle age lines only, no exaggerated ageing features.
Well-maintained appearance appropriate for a professional in their early 40s.

Full head of hair with intact hairline, no recession.
Even hair density at temples and crown.
Hair thickness consistent with early 40s, not thinning.
```

### Negative Prompt Insert (Age Drift Control)

```
aggressively aged, older than stated age, late 40s, 50s appearance,
deep wrinkles, heavy nasolabial folds, sagging skin, heavy brow,
receding hairline, thinning hair, bald spot, high forehead
```

This alone fixes about 80 percent of age and hair issues.

---

## 2. Wardrobe Compliance (Much Better)

RealVisXL obeys negatives well.

To stop ties:

```
tie, neckwear, formal accessories
```

is usually enough.

But you can reinforce positively:

```
Casual formal attire without traditional business accessories
```

---

## 3. Lighting Discipline

RealVisXL defaults to:

* Neutral
* Slightly flat
* Naturalistic

This is good for:

* Identity stacks
* Age consistency
* Dataset-style generation

If you want more structure:

```
Single key light, minimal fill, shadows retained
```

Do not over-specify lighting. It will either ignore or flatten it.

---

## 4. Colour Behaviour

RealVisXL can drift to desaturated if you stack:

* "Serious"
* "Editorial"
* "Neutral"

Lock colour explicitly:

```
Colour photograph with natural saturation. No monochrome or desaturation.
```

---

## 5. Best CFG and Steps

* CFG: **3 to 4**
* Steps: **24 to 30**
* Euler preferred for consistency

RealVisXL becomes brittle above CFG 5.

---

## 6. When to Use RealVisXL

Use it when you want:

* Consistency across many identities
* Age progression sets
* Dataset-style headshots
* Fewer surprises

Avoid it when you want:

* Cinematic drama
* Psychological intensity
* Fashion editorial presence

---

## Quick Comparison with epicrealismXL

| Feature                     | epicrealismXL          | RealVisXL |
| --------------------------- | ---------------------- | --------- |
| Age accuracy                | Medium without control | High      |
| Glamour bias                | High                   | Low       |
| Wardrobe obedience          | Medium                 | High      |
| Lighting obedience          | Medium                 | High      |
| Best for consistency stacks | No                     | Yes       |
| Best for standout portraits | Yes                    | Sometimes |

---

## Recommendation

Given needs for:

* Many ages
* Consistency
* Age fidelity
* Wardrobe compliance

Use:

* **RealVisXL for base identity and age sets**
* **epicrealismXL only for selected "hero" portraits**

---

*Guide developed for Engram Framework portrait generation. See also: EPICREALISM-XL-GUIDE.md, COPAX-TIMELESS-GUIDE.md*
