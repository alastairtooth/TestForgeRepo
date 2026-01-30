# Baroness Pukk - 90-Day Prototype Roadmap

**Document Status:** FOR REVIEW
**Owner:** Baroness Moto Co
**Version:** 1.0
**Date:** 2026-01-10
**Related:** 00-MVP-overview.md

---

## Overview

This document outlines the 90-day plan to deliver a crowdfunding-ready prototype of the Baroness Pukk. The goal is a functional demonstration unit that shows the product vision, validates core functionality, and generates compelling video content for the campaign launch.

---

## 1. Success Criteria

### 1.1 Prototype Goals

By Day 90, the prototype must:

| Criteria | Target |
|----------|--------|
| **Functional demo** | Live speed, RPM, and alerts from test motorcycle |
| **Design validation** | UI matches approved neo-retro design language |
| **Hardware validation** | Prototype enclosure, display readable outdoors |
| **Crowdfunding ready** | Video-quality demo that sells the vision |

### 1.2 What the Prototype Is

- Functional breadboard or dev board setup
- Prototype enclosure (3D printed acceptable)
- Full UI running on target display
- Connected to real motorcycle for demo

### 1.3 What the Prototype Is Not

- Production-ready hardware
- IP67 rated
- Final CNC billet case
- Fully tested for all edge cases

---

## 2. Team and Roles

| Role | Responsibility | Allocation |
|------|----------------|------------|
| **Product (Lachlan)** | Requirements, decisions, coordination, campaign | Part-time |
| **Hardware Dev** | Firmware, MCU, sensor integration, PCB design | Primary focus |
| **Designer** | UI design, assets, colour themes, animation | Milestone-based |
| **External Contractor** | Case design (post-prototype) | As needed |

---

## 3. Phase Breakdown

### 3.1 Phase 1: Foundation (Days 1-30)

**Objective:** Lock down hardware platform, complete UI design, establish firmware architecture.

#### Week 1-2: Hardware Confirmation

| Task | Owner | Deliverable |
|------|-------|-------------|
| Confirm ESP32-S3 as MCU | Hardware Dev | Go/No-Go decision |
| Procure dev boards | Hardware Dev | 2× ESP32-S3 dev kits |
| Procure prototype display | Hardware Dev | Waveshare 3.49" LCD |
| Source Hall effect sensors | Hardware Dev | 5× sensors for testing |
| Set up development environment | Hardware Dev | ESP-IDF toolchain working |

#### Week 3-4: Design Sprint

| Task | Owner | Deliverable |
|------|-------|-------------|
| UI design kickoff meeting | Product + Designer | Shared vision |
| Primary dashboard layout | Designer | Figma mockup |
| Alert icons design | Designer | Icon set (SVG/PNG) |
| Colour theme palette | Designer | 4+ themes defined |
| Settings menu wireframes | Designer | Navigation flow |
| Typography selection | Designer | Font licensed and exported |
| Design review and approval | Product | Signed-off designs |

#### Week 3-4: Firmware Foundation

| Task | Owner | Deliverable |
|------|-------|-------------|
| Display driver working | Hardware Dev | Pixels on screen |
| Basic graphics library | Hardware Dev | Text, shapes, colours |
| GPIO setup for sensors | Hardware Dev | Interrupts configured |
| Speed sensor input (bench) | Hardware Dev | Pulse counting works |
| Tach sensor input (bench) | Hardware Dev | Ignition signal handled |
| Button input handling | Hardware Dev | Short/long press detected |

#### Phase 1 Exit Criteria

- [ ] MCU confirmed and dev environment stable
- [ ] Display shows custom graphics
- [ ] Sensor inputs read on bench (function generator)
- [ ] UI design approved
- [ ] All design assets delivered

---

### 3.2 Phase 2: Integration (Days 31-60)

**Objective:** Integrate sensors with display, implement full UI, test on motorcycle.

#### Week 5-6: Core Telemetry

| Task | Owner | Deliverable |
|------|-------|-------------|
| Speedometer display implementation | Hardware Dev | Live speed on screen |
| Speed calibration (wheel circ) | Hardware Dev | Configurable via code |
| Tachometer display implementation | Hardware Dev | Live RPM on screen |
| Tach configuration (cylinders) | Hardware Dev | Configurable via code |
| Odometer accumulation | Hardware Dev | Distance counting |
| Trip meter accumulation | Hardware Dev | Trip A/B counting |

#### Week 5-6: UI Implementation

| Task | Owner | Deliverable |
|------|-------|-------------|
| Implement primary layout | Hardware Dev | Zones rendered |
| Speed display formatting | Hardware Dev | Large digits, units |
| Tachometer bar/arc rendering | Hardware Dev | Matches design |
| Secondary widget cycling | Hardware Dev | Button switches widget |
| Alert icons rendering | Hardware Dev | Icons appear on trigger |

#### Week 7-8: Persistence and Settings

| Task | Owner | Deliverable |
|------|-------|-------------|
| NVS settings storage | Hardware Dev | Settings survive reboot |
| Odometer persistence | Hardware Dev | Odo survives reboot |
| Settings menu implementation | Hardware Dev | Navigable menu |
| Theme selection | Hardware Dev | Can switch themes |
| Unit selection (km/mph) | Hardware Dev | Displays correct units |

#### Week 7-8: First Motorcycle Test

| Task | Owner | Deliverable |
|------|-------|-------------|
| Identify test motorcycle | Product | Bike available |
| Wire harness fabrication | Hardware Dev | Connectors made |
| Mount dev board to bike | Hardware Dev | Temporary mount |
| Speed sensor installation | Hardware Dev | Magnet + sensor fitted |
| Tach signal connection | Hardware Dev | Tap ignition coil |
| First live test ride | Hardware Dev + Product | Video of working unit |
| Bug list from test | Product | Prioritised issues |

#### Phase 2 Exit Criteria

- [ ] Unit displays live speed from motorcycle
- [ ] Unit displays live RPM from motorcycle
- [ ] Odometer and trip meters accumulate
- [ ] Settings configurable via menu
- [ ] Themes selectable
- [ ] First test ride video captured

---

### 3.3 Phase 3: Polish and Demo (Days 61-90)

**Objective:** Resolve bugs, polish UI, create prototype enclosure, produce crowdfunding demo.

#### Week 9-10: Bug Fixing and Refinement

| Task | Owner | Deliverable |
|------|-------|-------------|
| Address Phase 2 bug list | Hardware Dev | Bugs fixed |
| Speed accuracy calibration | Hardware Dev | Within ±2 km/h |
| RPM accuracy calibration | Hardware Dev | Within ±200 RPM |
| UI animation polish | Hardware Dev | Smooth transitions |
| Alert inputs testing | Hardware Dev | All alerts work |
| Power consumption measurement | Hardware Dev | Draw documented |
| Stability testing (long ride) | Hardware Dev | 2+ hour ride, no crashes |

#### Week 9-10: Prototype Enclosure

| Task | Owner | Deliverable |
|------|-------|-------------|
| 3D print enclosure design | Hardware Dev / External | STL files |
| Print prototype case | Hardware Dev | Physical case |
| Integrate display in case | Hardware Dev | Assembled unit |
| Add buttons to case | Hardware Dev | Functional buttons |
| Temporary mount solution | Hardware Dev | Attaches to bike |

#### Week 11-12: Demo and Content

| Task | Owner | Deliverable |
|------|-------|-------------|
| Final test motorcycle session | Team | High-quality footage |
| Crowdfunding video filming | Product + External | Raw footage |
| Video editing | External / Product | 2-3 minute video |
| Product photography | External / Product | Hero shots |
| Campaign page copy | Product | Written content |
| Price point finalisation | Product | Target retail price |
| Stretch goals definition | Product | Feature roadmap |

#### Week 11-12: Documentation

| Task | Owner | Deliverable |
|------|-------|-------------|
| Installation guide draft | Product | Basic wiring instructions |
| Spec sheet | Product | One-page technical summary |
| FAQ preparation | Product | Common questions answered |

#### Phase 3 Exit Criteria

- [ ] Prototype unit stable for 4+ hour ride
- [ ] Prototype enclosure looks presentable on camera
- [ ] Crowdfunding video complete
- [ ] Product photography complete
- [ ] Campaign page drafted

---

## 4. Risk Register

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Display sourcing delay | Medium | High | Order prototype display immediately; production panel separate track |
| ESP32-S3 not suitable | Low | High | Evaluate alternatives early (STM32, RP2040) |
| UI design delayed | Medium | Medium | Clear brief, time-boxed design sprint |
| Tach signal issues | Medium | Medium | Research common bike wiring early |
| Weather delays test riding | Low | Low | Indoor bench testing as backup |
| Scope creep | High | High | Strict MVP definition; defer features aggressively |
| Hardware dev availability | Medium | High | Align on commitment; milestone payments |

---

## 5. Key Dependencies

| Dependency | Impact | Owner | Status |
|------------|--------|-------|--------|
| MCU confirmation | Blocks firmware architecture | Hardware Dev | Pending |
| Prototype display delivery | Blocks UI implementation | Hardware Dev | Order ASAP |
| Design assets delivery | Blocks UI polish | Designer | Week 4 deadline |
| Test motorcycle availability | Blocks live testing | Product | Identified |
| Crowdfunding platform selection | Blocks campaign prep | Product | Kickstarter assumed |

---

## 6. Milestones Summary

| Milestone | Day | Deliverable |
|-----------|-----|-------------|
| **M1: Hardware Confirmed** | 7 | MCU selected, dev kits procured |
| **M2: First Pixels** | 14 | Display showing custom graphics |
| **M3: Design Approved** | 28 | All UI designs signed off |
| **M4: Bench Demo** | 35 | Speed + tacho from function generator |
| **M5: First Ride** | 50 | Live data from motorcycle |
| **M6: Feature Complete** | 70 | All MVP features working |
| **M7: Prototype Enclosure** | 80 | Assembled prototype unit |
| **M8: Video Complete** | 88 | Crowdfunding video ready |
| **M9: Launch Ready** | 90 | Campaign page complete |

---

## 7. Budget Considerations

| Category | Estimate | Notes |
|----------|----------|-------|
| **Dev boards and components** | $200-300 | ESP32 kits, sensors, connectors |
| **Prototype display** | $100-150 | Waveshare or similar |
| **3D printing** | $50-100 | Prototype enclosure |
| **Designer fees** | TBD | Milestone-based |
| **Video production** | $0-500 | DIY vs professional |
| **Test motorcycle expenses** | Minimal | Existing bike |
| **Contingency** | 20% | Unexpected costs |

---

## 8. Post-90-Day Outlook

### 8.1 Crowdfunding Campaign

| Phase | Duration | Goal |
|-------|----------|------|
| **Campaign live** | 30-45 days | Funding target reached |
| **Production preparation** | During campaign | Final display sourcing, CNC contractor |
| **Production** | 90-120 days post-campaign | First units manufactured |
| **Fulfilment** | 30-60 days | Units shipped to backers |

### 8.2 From Prototype to Production

| Item | Prototype | Production |
|------|-----------|------------|
| Case | 3D printed | CNC aluminium |
| Display | 350 nit dev kit | 900+ nit panel |
| PCB | Dev board + wires | Custom PCB |
| Mount | Temporary | Engineered mount |
| Harness | Hand-wired | Manufactured harness |
| IP rating | None | IP65/67 |

---

## 9. Communication Cadence

| Meeting | Frequency | Attendees | Purpose |
|---------|-----------|-----------|---------|
| **Daily standup** | Daily (async) | All | Progress, blockers |
| **Weekly sync** | Weekly | All | Demo, planning |
| **Design review** | Milestone | Product + Designer | Approve designs |
| **Milestone review** | Per milestone | All | Go/No-Go decision |

---

## 10. Definition of Done (Prototype)

The prototype is complete when:

- [ ] Unit powers on and displays UI within 2 seconds
- [ ] Unit reads live speed from Hall sensor on motorcycle
- [ ] Unit reads live RPM from ignition coil signal
- [ ] Unit displays odometer and trip values
- [ ] Unit saves data across power cycles
- [ ] All 5 alerts display correctly when triggered
- [ ] User can navigate settings menu and change values
- [ ] Prototype enclosure assembled and presentable
- [ ] Unit survives 2-hour test ride without crash or freeze
- [ ] Crowdfunding video filmed and edited
- [ ] Campaign page content drafted

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-01-10 | Lachlan Bartlett | Initial draft |

