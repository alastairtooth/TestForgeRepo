# Baroness Pukk UI Design Brief

**Project:** Baroness Pukk MVP Dashboard
**Client:** Baroness Moto Co
**Date:** 2026-01-19
**Version:** 1.0

---

## 1. Project Overview

The Baroness Pukk is a compact motorcycle dashboard for vintage and custom bikes (pre-2008, no CAN bus). We need a UI that's instantly readable at speed, aesthetically distinctive, and positions Baroness as the premium-but-attainable choice in a market dominated by either cheap e-scooter aesthetics or expensive traditional round gauges.

**Target riders:** Custom bike owners (cafe racers, scramblers, bobbers) who've invested in their build's aesthetics and want instrumentation that matches.

---

## 2. Screen Specifications

| Specification | Value |
|---------------|-------|
| **Display** | Waveshare ESP32-S3-LCD-3.16 |
| **Resolution** | 320 × 820 pixels |
| **Orientation** | Portrait (tall, narrow bar format) |
| **Aspect Ratio** | ~1:2.56 |
| **Physical Size** | 3.16" diagonal (~80mm × 31mm active area) |
| **Colour Depth** | 16-bit (65K colours, RGB565) |
| **Pixel Density** | ~268 PPI |

**Design implication:** This is an unusual elongated vertical format - think smartwatch or car dashboard strip, not phone screen. The narrow width constrains horizontal layouts, so vertical stacking and efficient use of height is critical.

---

## 3. Design Language: Neo-Retro Cyberpunk

### 3.1 Core Aesthetic

| Element | Direction |
|---------|-----------|
| **Typography** | Monospace or geometric sans-serif, slightly condensed. Tabular (fixed-width) numerals mandatory for speed digits. |
| **Colour** | Duotone system - dark background + primary colour + accent. High contrast. |
| **Elements** | Clean lines, grid-aligned, subtle scanlines optional. No rounded-corner-everything mobile design. |
| **Motion** | Minimal and purposeful. No gratuitous animation. |
| **Feel** | High-tech industrial. Like it belongs in a spaceship or a bunker, not a consumer app store. |

### 3.2 Design References

| Reference | What to Take |
|-----------|--------------|
| **Dasai Mochi 3** | Typography treatment, layout structure, duotone palette approach |
| **Blade Runner (1982)** | Cyberpunk atmosphere, neon-on-dark, dense information displays |
| **Alien (1979)** | CRT-style text rendering, industrial/utilitarian feel, green-on-black |
| **Moon (2009)** | Clean isolated elements, negative space, clinical precision |

### 3.3 What We're NOT

- Consumer-friendly rounded corners and soft gradients
- Playful or whimsical
- Skeuomorphic fake chrome or fake needles
- Cluttered or information-dense (every element must earn its place)

---

## 4. Deliverable Structure

### 4.1 Three Unique Design Directions

We need **3 distinct design concepts**, each with **2-3 variations**. These should represent meaningfully different approaches to the brief - not just colour swaps.

| Concept | Variations | Purpose |
|---------|------------|---------|
| **Concept A** | 2-3 variations | Explore one interpretation of neo-retro cyberpunk |
| **Concept B** | 2-3 variations | Explore a different visual direction within the brief |
| **Concept C** | 2-3 variations | Push the aesthetic further or explore a hybrid approach |

**Variation examples:**
- Different tachometer styles (bar vs arc vs LED stack)
- Different typography weights or treatments
- Different zone proportions
- Different icon styles

### 4.2 Required Screens Per Concept

Each concept must include:

1. **Main Dashboard** - Primary riding view with all elements active
2. **Dashboard States** - Various alert combinations (turns flashing, temp warning, etc.)
3. **Widget Cycling** - Show each secondary widget (Odometer, Trip A, Trip B, Clock)
4. **Settings Menu** - At least top-level and one submenu
5. **Boot Sequence** - Brand reveal / startup animation (static frames or description)

---

## 5. Information Hierarchy

### 5.1 Zone Layout

Given the 320×820 portrait format, the layout should stack vertically:

```
┌────────────────┐
│   ALERT BAR    │  ← Zone 1: ~10-15% height
│  (status icons)│
├────────────────┤
│                │
│  SPEEDOMETER   │  ← Zone 2: ~50-60% height
│    (SPEED)     │
│                │
├────────────────┤
│   SECONDARY    │  ← Zone 3: ~30-35% height
│  WIDGET + TACHO│
└────────────────┘
```

**Note:** This layout is a starting point. Designer has freedom to explore alternatives that work with the unusual aspect ratio - but speed must remain dominant.

### 5.2 Priority Hierarchy

| Priority | Element | Requirement |
|----------|---------|-------------|
| **1 (Critical)** | Speed value | Largest element. Readable in <0.5 sec at a glance. |
| **2 (Important)** | Tachometer | Visible peripheral awareness of RPM. Redline prominent. |
| **3 (Secondary)** | Alert icons | Visible when active, hidden when inactive. |
| **4 (Tertiary)** | Secondary widget | Odometer/trip/clock. Readable but not competing. |

---

## 6. UI Elements Specification

### 6.1 Speedometer (MUST HAVE)

| Requirement | Specification |
|-------------|---------------|
| **Size** | 40-60% of display height |
| **Digits** | 1-3 digits (0-999), no leading zeros |
| **Font** | Monospace/tabular figures (digits don't shift as value changes) |
| **Units** | "km/h" or "mph" shown adjacent to speed |
| **Legibility** | Readable from 1 metre in daylight |

### 6.2 Tachometer (MUST HAVE)

Designer to select style that best fits each concept:

| Style Option | Description |
|--------------|-------------|
| **Bar graph** | Horizontal or vertical segmented bar |
| **Arc/Sweep** | Semi-circular or partial arc |
| **LED stack** | Segmented blocks like a shift light |
| **Digital** | Numeric RPM (compact option) |

**Requirements:**
- Range: 0-12,000 RPM (configurable)
- Redline zone visually distinct (colour change or marking)
- Smooth visual movement

### 6.3 Alert Icons (MUST HAVE)

| Alert | Colour | Behaviour |
|-------|--------|-----------|
| **High Beam** | Blue | On when active, hidden when off |
| **Neutral** | Green | On when in neutral, hidden otherwise |
| **Left Turn** | Amber | Flashes in sync with indicator |
| **Right Turn** | Amber | Flashes in sync with indicator |
| **Temp Warning** | Red | On when triggered, cannot be obscured |

**Icon style:** Universal/recognisable symbols. Can be custom-designed but must be unambiguous.

### 6.4 Secondary Widget Area (MUST HAVE)

Cycles through:
- **Odometer:** "123456.7 km"
- **Trip A:** "A: 234.5 km"
- **Trip B:** "B: 56.7 km"
- **Clock:** "14:32" (24h) or "2:32 PM" (12h)

Each widget needs clear labelling of what's displayed.

### 6.5 Settings Menu (MUST HAVE)

Two-button navigation (MODE cycles, SELECT confirms). Menu structure provided in requirements doc - designer to style consistently with dashboard aesthetic.

---

## 7. Colour Theming

### 7.1 Duotone System

| Role | Usage |
|------|-------|
| **Background** | Dark (typically near-black #0A0A0A) |
| **Primary** | Speed, main text, primary elements |
| **Accent** | Tachometer, highlights, active states |
| **Alert colours** | Fixed: Blue, Green, Amber, Red (safety-critical, don't theme) |

### 7.2 Preset Themes (SHOULD HAVE - minimum 4)

| Theme | Primary | Accent |
|-------|---------|--------|
| **Neon Mint** | #00FF88 | #00FFFF |
| **Amber Classic** | #FFAA00 | #FF6600 |
| **Ice White** | #FFFFFF | #00AAFF |
| **Hot Pink** | #FF0080 | #FF00FF |
| **Toxic Green** | #00FF00 | #88FF00 |

Designer may propose alternatives or additional themes.

---

## 8. Requirements Summary

### 8.1 MUST HAVE

- [ ] Speed as dominant visual element (40-60% of screen)
- [ ] Speed readable from 1m distance
- [ ] Fixed-width digits (no position shift as numbers change)
- [ ] Tachometer with clear redline indication
- [ ] All 5 alert icons (high beam, neutral, L/R turn, temp)
- [ ] Alert colours follow automotive convention
- [ ] Secondary widget area with clear labelling
- [ ] Settings menu styled consistently
- [ ] Minimum 4 colour theme presets
- [ ] All text legible (contrast ratio >= 4.5:1)
- [ ] Works at 320×820 resolution, 16-bit colour

### 8.2 SHOULD HAVE

- [ ] Boot animation/sequence concept
- [ ] Subtle scanline or CRT texture option
- [ ] Smooth widget transitions (<200ms)
- [ ] Error state display ("---" when no signal)
- [ ] Voltage display widget (Could Have feature, include in design)

---

## 9. Deliverables

| Deliverable | Format | Notes |
|-------------|--------|-------|
| **Design concepts** | Figma (preferred) or PDF | 3 concepts × 2-3 variations each |
| **Asset export** | PNG at 320×820 | All screens at target resolution |
| **Icon set** | SVG + PNG | All alert icons |
| **Font recommendation** | TTF/OTF + licence info | Must be embeddable |
| **Colour spec** | Hex codes | All theme colours documented |
| **Animation notes** | Written description | Timing, transitions, boot sequence |

---

## 10. Timeline & Process

| Phase | Deliverable |
|-------|-------------|
| **Round 1** | 3 concepts (main dashboard only) for direction selection |
| **Round 2** | Selected concept developed with all screens + variations |
| **Round 3** | Refinements based on feedback |
| **Final** | Production assets exported |

---

## 11. Reference Files

- Full requirements: `/Engram Forge/Baroness/Requirements/Pukk-MVP/`
- UI Requirements: `03-ui-requirements.md`
- Hardware context: `01-hardware-requirements.md`

---

**Questions?** Reach out before starting - better to clarify upfront than discover misalignment at Round 1.
