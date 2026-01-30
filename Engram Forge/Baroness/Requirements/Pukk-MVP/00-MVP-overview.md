# Baroness Pukk - MVP Overview

**Document Status:** FOR REVIEW
**Owner:** Baroness Moto Co
**Version:** 1.0
**Date:** 2026-01-10

---

## Executive Summary

The Baroness Pukk is a slimmed-down, focused motorcycle dashboard designed for riders of pre-2008 motorcycles and custom builds. Named after the hockey puck (small but durable), the Pukk strips away the complexity of the full Baroness Alpha to deliver a shippable product within 90 days.

This document defines the MVP scope, target user, and boundaries between must-have and future features.

---

## Product Vision

### The Problem

Riders of vintage and custom motorcycles face a frustrating choice:
- **Keep the original dashboard:** Often broken, inaccurate, or missing features entirely
- **Cheap aftermarket units:** Look like they belong on an e-scooter, not a lovingly restored CB750
- **Premium units (e.g., Motogadget):** Expensive, often round/traditional form factors that don't suit all builds

There is no affordable, modern, *aesthetically distinctive* dashboard for the custom bike market.

### The Solution

The Baroness Pukk is a compact, rectangular dashboard with a neo-retro cyberpunk aesthetic that:
- Replaces unreliable stock instrumentation
- Looks like it belongs on a custom build
- Provides essential telemetry without unnecessary complexity
- Works with any bike that has a 12V electrical system (no CAN bus required)

### Product Name

| Name | Description |
|------|-------------|
| **Baroness Alpha** | Full-featured dashboard (Android-based, phone integration, maps, etc.) |
| **Baroness Pukk** | MVP version - small, durable, focused on core telemetry |

The "Pukk" name references the hockey puck: compact, tough, and purpose-built.

---

## Target User

### Primary Persona: The Custom Bike Owner

**Demographics:**
- Owns a motorcycle manufactured before 2008 (pre-CAN bus era)
- Has invested in customising the bike's appearance
- Values aesthetics alongside function
- Comfortable with basic wiring (or willing to learn)
- Age range: 25-55
- Markets: Australia, USA, UK, Europe

**Bike Examples:**
- Honda CB350/400/550/750
- Yamaha SR400/500, XS650
- Triumph Bonneville (pre-2008)
- Kawasaki W650/W800
- Suzuki GS series
- BMW R-series airheads
- Custom cafe racers, scramblers, trackers, bobbers

**Pain Points:**
- Stock dashboard is broken, ugly, or doesn't match the build aesthetic
- Aftermarket options look cheap or are prohibitively expensive
- Modern dashboards require CAN bus which older bikes don't have
- Wiring complexity is intimidating

**Jobs to Be Done:**
1. Know my speed accurately and at a glance
2. Monitor engine RPM
3. Track distance travelled (trip and total)
4. See critical alerts (neutral, high beam, temp warning, indicators)
5. Have a dashboard that looks as good as the rest of my build

---

## MVP Scope Definition

### In Scope (Must Have)

| Category | Features |
|----------|----------|
| **Hardware** | CNC billet aluminium case, 900+ nit display, 12V operation, weather resistant, -20 to +80°C, 2-button integrated control |
| **Telemetry** | Speedometer (Hall sensor), tachometer (12V pulse), odometer, dual trip meters |
| **Alerts** | High beam, neutral, engine temperature warning, indicator status |
| **UI** | Neo-retro cyberpunk design, duotone colour theming, always-on speed display, swappable secondary widgets |
| **Configuration** | In-device menu for units (km/h vs mph, °C vs °F), colour selection, time setting |
| **Data Persistence** | Odometer and trip values saved when bike is off |

### Out of Scope (Future / Could Have)

| Feature | Rationale for Deferral |
|---------|------------------------|
| **Gear indicator** | Requires per-bike calibration, adds support burden |
| **Voltmeter** | Nice-to-have, not essential for core value prop |
| **Tyre pressure monitoring (TPMS)** | Separate sensor ecosystem, adds BOM complexity |
| **Phone connectivity** | Adds BLE complexity, reserved for Alpha |
| **Navigation/Maps** | Requires phone integration, reserved for Alpha |
| **Lap timer** | Niche use case, can be added via firmware update |
| **Data logging** | Requires storage strategy, post-MVP |

### Explicitly Removed from Alpha Spec

The following Alpha features are **not** in the Pukk:
- Android OS (Pukk runs bare-metal or RTOS on ESP32)
- Touchscreen interaction (Pukk uses 2-button control only)
- Phone pairing and companion app
- GPS integration
- Music control
- Turn-by-turn navigation

---

## Success Criteria

### 90-Day Prototype Goals

| Milestone | Criteria |
|-----------|----------|
| **Functional Demo** | Unit displays live speed, RPM, and alerts from a test motorcycle |
| **Design Validation** | UI matches approved neo-retro design language |
| **Hardware Validation** | Case design finalised, display sourced, button input working |
| **Crowdfunding Ready** | Video-quality demo unit that shows the product vision |

### MVP Product Goals (Post-Crowdfunding)

| Metric | Target |
|--------|--------|
| **Accuracy** | Speed within ±2 km/h at all legal speeds |
| **Reliability** | No crashes or freezes during 8+ hour ride |
| **Durability** | Survives rain, dust, vibration, temperature extremes |
| **Usability** | First-time setup completed in under 30 minutes |
| **Aesthetics** | 80%+ of survey respondents rate design as "premium" or "very good" |

---

## Technical Constraints

### Hardware Platform

| Component | Current Direction | Notes |
|-----------|-------------------|-------|
| **MCU** | ESP32-S3 | Subject to hardware dev confirmation |
| **Display** | TFT LCD or AMOLED, 900+ nits | Prototype: Waveshare 3.49" (350 nits). Production panel TBD. |
| **Case** | CNC billet aluminium | Outsourced to design contractor |
| **Power** | 12V DC input | Must not drain battery when bike is off |

### Development Constraints

| Constraint | Detail |
|------------|--------|
| **Firmware** | Starting fresh (existing C++ expects serial, not raw signals) |
| **Timeline** | 90 days to crowdfunding-ready prototype |
| **Team** | Hardware dev (firmware), UI designer, product (you + me) |
| **Budget** | Bootstrap - must be cost-conscious on BOM |

### Installation Constraints

| Constraint | Detail |
|------------|--------|
| **Mounting** | Triple-tree mount (standard for aftermarket dashboards) |
| **Wiring** | Rider splices into existing loom (9+ connections) |
| **Instructions** | Must be comprehensive to compensate for DIY install |

---

## Dependencies

| Dependency | Owner | Status | Risk |
|------------|-------|--------|------|
| MCU confirmation | Hardware Dev | Pending | Medium - affects firmware architecture |
| Display sourcing (production) | TBD | Not started | High - long lead times |
| Case design | External contractor | Not started | Medium - timing |
| UI design assets | Designer | Meeting this week | Medium - blocks firmware UI work |
| Firmware development | Hardware Dev | Not started | Medium - core deliverable |

---

## Document Index

| Document | Description |
|----------|-------------|
| `00-MVP-overview.md` | This document - product vision and scope |
| `01-hardware-requirements.md` | Case, display, MCU, environmental specifications |
| `02-input-requirements.md` | Speedometer, tachometer, alerts, button controls |
| `03-ui-requirements.md` | Layout, theming, design style, menu system |
| `04-data-persistence.md` | Odometer, trip, and settings storage |
| `05-could-have-features.md` | Deferred features for post-MVP consideration |
| `06-prototype-roadmap.md` | 90-day plan to crowdfunding prototype |

---

## Revision History

| Version | Date       | Author           | Changes       |
| ------- | ---------- | ---------------- | ------------- |
| 1.0     | 2026-01-10 | Lachlan Bartlett | Initial draft |
