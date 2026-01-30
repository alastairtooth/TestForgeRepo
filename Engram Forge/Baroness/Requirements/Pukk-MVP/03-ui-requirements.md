# Baroness Pukk - UI Requirements

**Document Status:** FOR REVIEW
**Owner:** Baroness Moto Co
**Version:** 1.0
**Date:** 2026-01-10
**Related:** 00-MVP-overview.md, 01-hardware-requirements.md

---

## Overview

This document specifies the user interface design requirements for the Baroness Pukk MVP. The UI must be instantly readable at a glance while riding, aesthetically distinctive, and aligned with the neo-retro cyberpunk design language that differentiates Baroness from competitors.

---

## 1. Design Philosophy

### 1.1 Core Principles

| Principle | Description |
|-----------|-------------|
| **Glanceability** | Critical information readable in < 0.5 seconds |
| **Hierarchy** | Speed is king; everything else is secondary |
| **Legibility** | Readable in direct sunlight and at night |
| **Aesthetics** | Premium, distinctive, conversation-starter |
| **Simplicity** | No clutter; every element earns its place |

### 1.2 Design References

| Reference | Inspiration |
|-----------|-------------|
| **Dasai Mochi 3** | Typography, layout structure, duotone aesthetic |
| **Blade Runner** | Cyberpunk atmosphere, neon-on-dark |
| **Alien (1979)** | CRT-style text, industrial feel |
| **Moon (2009)** | Clean interfaces, isolated elements |

### 1.3 Design Language: Neo-Retro Cyberpunk

- **Typography:** Monospace or geometric sans-serif, slightly condensed
- **Colour:** Duotone (primary + accent), high contrast
- **Elements:** Clean lines, subtle scanlines (optional), grid-aligned
- **Motion:** Minimal, purposeful transitions (no gratuitous animation)
- **Feel:** High-tech industrial, not consumer-friendly or playful

---

## 2. Display Layout

> **Note:** The layout presented below is preliminary and illustrative only. Final layout, zone proportions, and visual arrangement will be determined by the designer based on the confirmed display dimensions (approximately 80-90mm × 20-30mm bar format) and design exploration. The requirements in this section define the *information hierarchy* and *functional zones*, not the final visual implementation.

### 2.1 Screen Zones

The display is divided into functional zones:

```
┌─────────────────────────────────────┐
│           ALERT BAR                 │  <- Zone 1: Status icons
├─────────────────────────────────────┤
│                                     │
│         SPEEDOMETER                 │  <- Zone 2: Primary telemetry
│           (SPEED)                   │
│                                     │
├─────────────────────────────────────┤
│    SECONDARY     │   TACHOMETER     │  <- Zone 3: Secondary info
│     WIDGET       │                  │
└─────────────────────────────────────┘
```

### 2.2 Zone Specifications

| Zone | Content | Priority | Size (approx) |
|------|---------|----------|---------------|
| **Zone 1: Alert Bar** | High beam, neutral, turns, temp warning, time | Secondary | 10-15% of height |
| **Zone 2: Speedometer** | Current speed, units | Primary | 50-60% of height |
| **Zone 3: Secondary** | Swappable widget + tachometer | Tertiary | 30-35% of height |

### 2.3 Acceptance Criteria

- [ ] Speed value occupies dominant visual position
- [ ] Speed readable from 1 metre distance in daylight
- [ ] All zones clearly delineated (visually or spatially)
- [ ] Layout scales appropriately across target display resolutions
- [ ] No zone overlap or clipping at any resolution

---

## 3. Speedometer Display

### 3.1 Speed Value

| Requirement | Specification |
|-------------|---------------|
| **Font size** | Largest element on screen (40-60% of display height) |
| **Digits** | 1-3 digits (0-999) |
| **Leading zeros** | No (display "5" not "005") |
| **Font style** | Monospace or tabular figures (fixed width digits) |
| **Update rate** | 4 Hz minimum (smooth reading) |

### 3.2 Units Display

| Requirement | Specification |
|-------------|---------------|
| **Units** | km/h or mph (user configurable) |
| **Position** | Adjacent to speed value (typically right or below) |
| **Size** | Smaller than speed (15-25% of speed digit height) |
| **Visibility** | Always shown with speed |

### 3.3 Acceptance Criteria

- [ ] Speed is the most prominent element on screen
- [ ] Speed digits do not shift position as value changes (fixed-width)
- [ ] Units clearly associated with speed value
- [ ] Speed of "0" displayed when stationary (not blank)
- [ ] No flicker or jitter in speed display during constant velocity

---

## 4. Tachometer Display

### 4.1 Display Style Options

The tachometer can be displayed in multiple styles (designer to select):

| Style | Description | Pros | Cons |
|-------|-------------|------|------|
| **Bar graph** | Horizontal or vertical bar | Compact, easy to read | Less traditional |
| **Arc/Sweep** | Semi-circular gauge | Familiar, aesthetic | Takes more space |
| **Digital** | Numeric RPM value | Compact, precise | Less intuitive |
| **LED stack** | Segmented bar (like shift light) | Distinctive, quick read | Less precise |

### 4.2 Requirements

| Requirement | Specification |
|-------------|---------------|
| **Range** | 0 - configurable max (default 12,000 RPM) |
| **Redline** | Visual indication of redline zone (configurable) |
| **Resolution** | 100 RPM increments (visual smoothing acceptable) |
| **Update rate** | 10 Hz minimum |
| **Position** | Zone 3, right portion |

### 4.3 Acceptance Criteria

- [ ] Tachometer visible but not competing with speedometer
- [ ] Redline zone clearly distinguished (colour or marking)
- [ ] Smooth visual movement (no stepping or stuttering)
- [ ] User can set maximum RPM and redline position
- [ ] Works for engines from 1,000 to 20,000 RPM range

---

## 5. Alert Icons

### 5.1 Alert Icon Specifications

| Alert | Icon | Colour | Position |
|-------|------|--------|----------|
| **High Beam** | Stylised headlight / beam symbol | Blue | Alert bar |
| **Neutral** | "N" character | Green | Alert bar |
| **Left Turn** | Left-pointing arrow/chevron | Amber | Alert bar, left side |
| **Right Turn** | Right-pointing arrow/chevron | Amber | Alert bar, right side |
| **Temperature Warning** | Thermometer / engine icon | Red | Alert bar (prominent) |

### 5.2 Icon Behaviour

| State | Behaviour |
|-------|-----------|
| **Active** | Icon fully illuminated |
| **Inactive** | Icon hidden (not dimmed) |
| **Flashing** | Sync with external signal (turns) or 2 Hz (warnings) |

### 5.3 Acceptance Criteria

- [ ] Icons use universally recognised symbols
- [ ] Icon colours follow automotive conventions (blue=high beam, green=neutral, etc.)
- [ ] Icons visible in direct sunlight (high contrast against background)
- [ ] Temperature warning cannot be obscured by other elements
- [ ] Turn indicators flash in sync with external lights

---

## 6. Secondary Widget Area

### 6.1 Widget Rotation

The secondary widget area cycles through available widgets via button press:

| Widget | Content | Format |
|--------|---------|--------|
| **Odometer** | Total distance | "123456.7 km" |
| **Trip A** | Trip A distance | "A: 234.5 km" |
| **Trip B** | Trip B distance | "B: 56.7 km" |
| **Clock** | Current time | "14:32" (24h) or "2:32 PM" |
| **Voltage** | Battery voltage (if implemented) | "12.4 V" (Could Have) |

### 6.2 Widget Display Requirements

| Requirement | Specification |
|-------------|---------------|
| **Position** | Zone 3, left portion |
| **Size** | Secondary to speed and tacho |
| **Transition** | Immediate switch (no animation) or quick fade (< 200ms) |
| **Persistence** | Remember last selected widget across power cycles |
| **Labelling** | Clear indicator of which widget is displayed |

### 6.3 Acceptance Criteria

- [ ] Widget cycles in predictable order
- [ ] Current widget clearly labelled
- [ ] Widget values update in real-time
- [ ] Selected widget persists after restart
- [ ] All widget values fit within allocated space (no truncation)

---

## 7. Colour Theming

### 7.1 Duotone Colour System

The Pukk uses a duotone colour scheme:

| Colour Role | Usage |
|-------------|-------|
| **Background** | Screen background (typically dark/black) |
| **Primary** | Speed, main text, primary elements |
| **Accent** | Tachometer bar, highlights, active widget |
| **Alert colours** | Fixed: blue, green, amber, red for standard alerts |

### 7.2 Preset Colour Themes

| Theme Name | Primary | Accent | Background |
|------------|---------|--------|------------|
| **Neon Mint** | #00FF88 | #00FFFF | #0A0A0A |
| **Amber Classic** | #FFAA00 | #FF6600 | #0A0A0A |
| **Ice White** | #FFFFFF | #00AAFF | #0A0A0A |
| **Hot Pink** | #FF0080 | #FF00FF | #0A0A0A |
| **Toxic Green** | #00FF00 | #88FF00 | #0A0A0A |

### 7.3 Acceptance Criteria

- [ ] Minimum 4 preset themes available at launch
- [ ] User can select theme via settings menu
- [ ] Selected theme persists across power cycles
- [ ] All text remains legible in all themes (contrast ratio >= 4.5:1)
- [ ] Alert colours remain consistent across themes (safety-critical)

---

## 8. Settings Menu

### 8.1 Menu Access

| Action | Result |
|--------|--------|
| **Long press MODE (2s)** | Enter settings menu |
| **Short press MODE** | Navigate to next menu item |
| **Short press SELECT** | Enter submenu / toggle value |
| **Long press SELECT (2s)** | Save and exit current level |
| **10s inactivity** | Exit menu, return to dashboard |

### 8.2 Menu Structure

```
Settings
├── Units
│   ├── Speed: km/h / mph
│   ├── Distance: km / miles
│   └── Temperature: °C / °F
├── Display
│   ├── Theme: [preset list]
│   ├── Brightness: Auto / 25% / 50% / 75% / 100%
│   └── Screen orientation: Normal / Inverted
├── Vehicle
│   ├── Wheel circumference: [value] mm
│   ├── Pulses per revolution: 1 / 2 / 4
│   ├── Engine cylinders: 1 / 2 / 3 / 4 / 6
│   ├── Engine type: 2-stroke / 4-stroke
│   └── Tachometer max RPM: [value]
├── Alerts
│   ├── Neutral polarity: Ground / +12V
│   └── Redline RPM: [value]
├── Clock
│   ├── Set time: [HH:MM]
│   └── Format: 24-hour / 12-hour
└── System
    ├── Firmware version: [display only]
    └── Factory reset: [confirm required]
```

### 8.3 Acceptance Criteria

- [ ] Menu accessible via documented button combination
- [ ] All configurable parameters reachable via menu
- [ ] Current value clearly displayed for each setting
- [ ] Changes saved automatically on exit (or prompt for save)
- [ ] Factory reset requires confirmation (prevent accidental reset)
- [ ] Menu timeout exits gracefully without losing unsaved changes

---

## 9. Typography

### 9.1 Font Requirements

| Use Case | Requirements |
|----------|--------------|
| **Speed digits** | Large, tabular/monospace, high legibility |
| **Secondary text** | Smaller, same family or complementary |
| **Labels** | Condensed, all-caps acceptable |
| **Icons** | Symbol font or vector graphics |

### 9.2 Font Selection Criteria

- Geometric or industrial sans-serif preferred
- Must include full ASCII character set
- Tabular (fixed-width) numerals required
- Open source or licensed for embedded use
- Clear distinction between similar characters (0/O, 1/I/l)

### 9.3 Candidate Fonts

| Font | Style | License |
|------|-------|---------|
| **Roboto Mono** | Monospace, clean | Apache 2.0 |
| **Share Tech Mono** | Tech/industrial | OFL |
| **Orbitron** | Geometric, futuristic | OFL |
| **Rajdhani** | Condensed, modern | OFL |
| **Custom** | Designer-created | TBD |

### 9.4 Acceptance Criteria

- [ ] Primary font selected and licensed for embedded use
- [ ] Speed digits legible from 1m distance
- [ ] No character ambiguity in any text element
- [ ] Font renders crisply at all sizes used
- [ ] Font subset generated for memory efficiency

---

## 10. Animation and Transitions

### 10.1 Motion Principles

| Principle | Application |
|-----------|-------------|
| **Purposeful** | Animation conveys meaning, not decoration |
| **Subtle** | No distracting motion during riding |
| **Quick** | Transitions complete in < 300ms |
| **Interruptible** | Animation cancels if input received |

### 10.2 Permitted Animations

| Animation | Duration | Notes |
|-----------|----------|-------|
| **Boot sequence** | 1-2 seconds | Brand reveal, self-test |
| **Widget transition** | < 200ms | Fade or slide |
| **Tachometer needle** | Continuous | Smooth interpolation |
| **Alert flash** | 500ms on/off | Turn signals, warnings |
| **Menu highlight** | Immediate | No animation |

### 10.3 Acceptance Criteria

- [ ] No animation while speedometer is updating (distraction)
- [ ] Boot animation complete within 2 seconds of power-on
- [ ] All transitions feel responsive (no perceptible lag)
- [ ] Animations disabled if CPU load is high (prioritise data)

---

## 11. Brightness and Visibility

### 11.1 Brightness Modes

| Mode | Setting | Use Case |
|------|---------|----------|
| **Maximum** | 100% | Direct sunlight |
| **High** | 75% | Overcast day |
| **Medium** | 50% | Shade or dusk |
| **Low** | 25% | Night riding |
| **Auto** | Ambient sensor (future) | Automatic adjustment |

### 11.2 Manual Brightness (MVP)

MVP does not include ambient light sensor. User sets brightness manually via settings menu.

### 11.3 Acceptance Criteria

- [ ] Maximum brightness sufficient for direct sunlight (900+ nits)
- [ ] Minimum brightness not blinding at night
- [ ] Brightness adjustable from settings menu
- [ ] Brightness setting persists across power cycles

---

## 12. Localisation

### 12.1 MVP Language

| Requirement | Specification |
|-------------|---------------|
| **Primary language** | English only |
| **Future** | Localisation architecture prepared |

### 12.2 Regional Settings

| Setting | Options |
|---------|---------|
| **Speed units** | km/h, mph |
| **Distance units** | km, miles |
| **Temperature units** | °C, °F |
| **Time format** | 24-hour, 12-hour |

### 12.3 Acceptance Criteria

- [ ] All user-facing text in English
- [ ] Unit preferences applied consistently throughout UI
- [ ] No hardcoded unit strings (prepared for localisation)

---

## 13. Error States

### 13.1 Sensor Error Display

| Error Condition | Display |
|-----------------|---------|
| **No speed signal** | "---" or "- - -" in speed area |
| **No tach signal** | Tachometer at zero / empty |
| **Invalid configuration** | Warning icon + message |

### 13.2 Acceptance Criteria

- [ ] Clear visual indication when sensor data unavailable
- [ ] Errors do not crash or freeze the UI
- [ ] Partial data displayed (e.g., tacho works even if speed fails)
- [ ] Error states documented in user manual

---

## 14. Design Deliverables

### 14.1 Required from Designer

| Deliverable | Format | Notes |
|-------------|--------|-------|
| **UI mockups** | Figma / PNG / PDF | All screens and states |
| **Asset export** | PNG / SVG | Icons, graphics at target resolution |
| **Font selection** | TTF / OTF | With licence documentation |
| **Colour specification** | Hex codes | All theme colours |
| **Animation spec** | Written | Timing, easing, descriptions |
| **Style guide** | PDF / Figma | Spacing, typography scale |

### 14.2 Acceptance Criteria

- [ ] All primary screens designed and approved
- [ ] All alert icons designed and exported
- [ ] All menu screens designed
- [ ] Assets exported at target resolution
- [ ] Colour palette finalised and documented

---

## 15. Dependencies and Open Items

| Item | Owner | Status | Impact |
|------|-------|--------|--------|
| Display resolution confirmation | Hardware Dev | Pending | Affects layout proportions |
| Font selection and licensing | Designer | Pending | Blocks asset export |
| Icon design | Designer | Not started | Blocks UI implementation |
| Theme colour finalisation | Designer | In progress | Low impact |
| Boot animation design | Designer | Not started | Nice to have for demo |

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-01-10 | Lachlan Bartlett | Initial draft |

