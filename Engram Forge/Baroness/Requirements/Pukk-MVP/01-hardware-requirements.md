# Baroness Pukk - Hardware Requirements

**Document Status:** FOR REVIEW
**Owner:** Baroness Moto Co
**Version:** 1.0
**Date:** 2026-01-10
**Related:** 00-MVP-overview.md

---

## Overview

This document specifies the hardware requirements for the Baroness Pukk MVP dashboard. All specifications are designed to meet the needs of motorcycle environments: vibration, weather exposure, temperature extremes, and direct sunlight visibility.

---

## 1. Enclosure

### 1.1 Material and Construction

| Requirement | Specification | Rationale |
|-------------|---------------|-----------|
| **Material** | CNC billet aluminium | Durability, vibration resistance, premium aesthetic |
| **Finish** | Anodised (colour TBD) | Corrosion resistance, scratch resistance |
| **Form factor** | Rectangular | Distinctive vs round competitors, suits custom builds |

#### Acceptance Criteria

- [ ] Case withstands drop test from 1m onto concrete without cracking or deformation
- [ ] Anodising shows no visible wear after 500-hour salt spray test (ASTM B117)
- [ ] All external surfaces free of sharp edges (radius >= 0.5mm)
- [ ] Weight does not exceed 350g (case only, excluding mount)

### 1.2 Dimensions

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| **Target footprint** | ~120mm x 70mm x 25mm | Subject to display selection |
| **Bezel width** | Minimal (< 8mm) | Maximise display area |
| **Button clearance** | Sufficient for gloved operation | Tactile feel through motorcycle gloves |

#### Acceptance Criteria

- [ ] Unit fits within a 130mm x 80mm x 30mm bounding box
- [ ] Display visible area is at least 75% of front face
- [ ] User can operate buttons while wearing winter motorcycle gloves (3mm+ thickness)

### 1.3 Mounting

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| **Mount type** | Triple-tree clamp (included) | Industry standard for aftermarket dashboards |
| **Bar compatibility** | 22mm and 25.4mm (7/8" and 1") | Covers most motorcycles |
| **Adjustability** | Angle-adjustable | Accommodate different riding positions |
| **Security** | Tamper-resistant fasteners | Deter theft |

#### Acceptance Criteria

- [ ] Mount clamps securely to both 22mm and 25.4mm bars using included adapters
- [ ] Unit can be angled ±30 degrees from horizontal
- [ ] Mount does not loosen after 100km of varied road conditions (lab vibration test)
- [ ] Fasteners require non-standard tool to remove (e.g., Torx, hex key)

---

## 2. Display

### 2.1 Display Specifications

| Requirement | Specification | Rationale |
|-------------|---------------|-----------|
| **Type** | TFT LCD or AMOLED | Colour capability for theming |
| **Brightness** | 900+ nits (production) | Mandatory for direct sunlight visibility |
| **Size** | 3.0" - 4.0" diagonal | Balance between readability and form factor |
| **Resolution** | >= 480 x 320 pixels | Sufficient for crisp text and graphics |
| **Viewing angle** | >= 160 degrees (H and V) | Readable from various riding positions |
| **Response time** | <= 25ms | Smooth UI transitions |
| **Touch** | Not required | 2-button control only (reduces complexity) |

#### Prototype vs Production

| Phase | Display | Brightness | Notes |
|-------|---------|------------|-------|
| **Prototype** | Waveshare ESP32-S3-Touch-LCD-3.49 | 350 nits | Acceptable for indoor demo, insufficient for real-world |
| **Production** | TBD | 900+ nits | Long lead time, sourcing priority |

#### Acceptance Criteria

- [ ] Speed reading legible in direct midday sun (measured at 100,000 lux)
- [ ] No visible colour shift at 45-degree viewing angle
- [ ] Refresh rate supports 30fps UI animation without tearing
- [ ] Display shows no burn-in after 500-hour static image test (if AMOLED)

### 2.2 Display Protection

| Requirement | Specification | Rationale |
|-------------|---------------|-----------|
| **Cover material** | Tempered glass or polycarbonate | Impact resistance |
| **Coating** | Anti-glare, oleophobic | Reduce reflections, repel fingerprints |
| **Hardness** | >= 7H | Resist scratches from debris |

#### Acceptance Criteria

- [ ] Cover survives impact from 10g steel ball dropped from 0.5m
- [ ] Glare reduction measurable vs uncoated panel (> 30% reduction)
- [ ] Water beads and rolls off at 30-degree tilt

---

## 3. Microcontroller Unit (MCU)

### 3.1 MCU Selection

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| **Candidate** | ESP32-S3 | Subject to hardware dev confirmation |
| **Clock speed** | >= 240MHz | Adequate for UI and sensor processing |
| **RAM** | >= 512KB SRAM | Support display framebuffer |
| **Flash** | >= 8MB | Firmware, UI assets, settings |
| **GPIO** | >= 12 available | Sensors, buttons, display, alerts |

#### Acceptance Criteria

- [ ] MCU drives display at 30fps while reading all sensor inputs
- [ ] CPU utilisation does not exceed 70% during normal operation
- [ ] Firmware fits within 4MB (leaving 4MB for OTA updates)
- [ ] Boot time from power-on to UI displayed <= 2 seconds

### 3.2 Connectivity (MVP)

| Feature | Required | Notes |
|---------|----------|-------|
| **USB** | Yes | Firmware updates during development |
| **Bluetooth** | No | Reserved for Alpha |
| **WiFi** | No | Reserved for Alpha |
| **CAN bus** | No | Target market is pre-CAN bikes |

#### Acceptance Criteria

- [ ] Firmware can be flashed via USB without disassembly
- [ ] No wireless features active in MVP firmware (reduces attack surface)

---

## 4. Power System

### 4.1 Power Input

| Requirement | Specification | Rationale |
|-------------|---------------|-----------|
| **Input voltage** | 12V DC nominal | Standard motorcycle electrical system |
| **Operating range** | 9V - 16V DC | Handle cranking dips and charging spikes |
| **Transient protection** | >= 40V for 100ms | Load dump protection |
| **Reverse polarity** | Protected | Prevent damage from incorrect wiring |

#### Acceptance Criteria

- [ ] Unit operates normally across 9V - 16V input range
- [ ] Unit survives 40V spike for 400ms without damage (ISO 7637-2 pulse 5a)
- [ ] Reverse polarity connection does not damage unit (fuse blows or self-protection)
- [ ] No visible flicker or reset during 8V cranking dip (500ms duration)

### 4.2 Power Consumption

| State | Max Draw | Notes |
|-------|----------|-------|
| **Operating** | <= 500mA at 12V (6W) | Display at full brightness |
| **Dimmed** | <= 200mA at 12V | Night mode or standby |
| **Off** | <= 1mA | Quiescent draw when bike is off |

#### Acceptance Criteria

- [ ] Unit does not drain battery when bike is off for 30 days (assuming 10Ah battery)
- [ ] Power consumption measured and documented at each brightness level
- [ ] Graceful shutdown when voltage drops below 9V (saves data first)

### 4.3 Power Connection

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| **Connector** | Sealed automotive connector (e.g., Superseal 1.0) | Weather resistance |
| **Wire gauge** | 18 AWG minimum | Handle current draw plus headroom |
| **Fusing** | 2A fuse in harness | Protect motorcycle and unit |

#### Acceptance Criteria

- [ ] Connector maintains seal after 100 mate/de-mate cycles
- [ ] Connector passes IP67 while mated
- [ ] Wiring harness includes inline blade fuse with spare

---

## 5. Environmental Protection

### 5.1 Ingress Protection

| Requirement | Specification | Test Standard |
|-------------|---------------|---------------|
| **Water resistance** | IP65 minimum, IP67 target | IEC 60529 |
| **Dust resistance** | IP6X | IEC 60529 |

#### IP Rating Definitions

| Rating | Water Protection |
|--------|------------------|
| IP65 | Water jets from any direction |
| IP66 | Powerful water jets |
| IP67 | Immersion up to 1m for 30 minutes |

#### Acceptance Criteria

- [ ] Unit operates normally after 30-minute water jet test (IP65)
- [ ] No water ingress visible after 30-minute immersion at 0.5m (IP67 target)
- [ ] All seams and cable entries sealed with appropriate gaskets
- [ ] Unit operates after exposure to fine dust for 8 hours (IP6X)

### 5.2 Temperature

| Condition | Specification | Notes |
|-----------|---------------|-------|
| **Operating temperature** | -20°C to +80°C | Extreme winter to engine heat soak |
| **Storage temperature** | -40°C to +85°C | Warehouse and shipping conditions |
| **Thermal management** | Passive (no fans) | Reliability, simplicity |

#### Acceptance Criteria

- [ ] Display readable at -20°C (cold start)
- [ ] Unit operates for 8 hours at 80°C ambient
- [ ] Case temperature does not exceed 60°C in 40°C ambient (comfort for incidental touch)
- [ ] No condensation-related failures after 50 thermal shock cycles (-20°C to +60°C)

### 5.3 Vibration

| Requirement | Specification | Standard |
|-------------|---------------|----------|
| **Vibration resistance** | Motorcycle-rated | Based on SAE J1455 |
| **Frequency range** | 5 Hz - 2000 Hz | Cover engine and road-induced vibration |
| **Duration** | 8 hours minimum | Simulate extended touring ride |

#### Acceptance Criteria

- [ ] No display damage or artifacts after 8-hour vibration test
- [ ] All connectors remain seated after vibration test
- [ ] No audible rattles from case or internals
- [ ] Mount maintains position after vibration test

---

## 6. Button Controls

### 6.1 Button Specifications

| Requirement | Specification | Rationale |
|-------------|---------------|-----------|
| **Quantity** | 2 buttons | Simple UI navigation |
| **Location** | Integrated into case | No separate handlebar controls |
| **Actuation force** | 1.5N - 3.0N | Detectable through gloves, no accidental press |
| **Travel** | 0.5mm - 1.5mm | Tactile feedback |
| **Type** | Sealed momentary switch | Weather resistance |
| **Labelling** | Icon or embossed marking | Indicate function |

#### Acceptance Criteria

- [ ] Buttons operable while wearing winter motorcycle gloves
- [ ] Buttons provide clear tactile click feedback
- [ ] Buttons function after 100,000 actuation cycles
- [ ] No water ingress at button seals after IP testing

### 6.2 Button Functions

| Button | Short Press | Long Press (2s) |
|--------|-------------|-----------------|
| **Left (MODE)** | Cycle secondary widget | Enter settings menu |
| **Right (SELECT)** | Confirm / cycle trip | Reset trip (when in trip display) |

#### Acceptance Criteria

- [ ] Short press registered within 100ms of release
- [ ] Long press registered after 2000ms ± 200ms of hold
- [ ] Button debouncing prevents double-registration
- [ ] Button functions documented in user manual

---

## 7. Wiring Harness

### 7.1 Harness Design

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| **Length** | 1.5m from unit to splice points | Reach most common installations |
| **Wire labelling** | Colour-coded and printed labels | Reduce installation errors |
| **Splice method** | User splices into existing loom | Scotch-lok or solder options |
| **Connector at unit** | Sealed multi-pin connector | Quick disconnect for removal |

#### Wire Assignments (MVP)

| Wire Colour | Function | Notes |
|-------------|----------|-------|
| Red | +12V switched | Power via ignition |
| Black | Ground | Chassis ground |
| White | Speed sensor signal | From Hall sensor |
| Green | Tachometer signal | From ignition coil |
| Yellow | High beam indicator | +12V when active |
| Brown | Neutral indicator | +12V when in neutral |
| Orange | Left turn indicator | +12V when flashing |
| Blue | Right turn indicator | +12V when flashing |
| Purple | Temperature warning | +12V when triggered |

#### Acceptance Criteria

- [ ] All wires clearly labelled at both ends
- [ ] Harness includes installation guide with wiring diagram
- [ ] Wires use automotive-grade insulation (125°C rated)
- [ ] Connector at unit can be disconnected single-handed for theft deterrence

---

## 8. Bill of Materials Considerations

### 8.1 Cost Constraints

| Target | Notes |
|--------|-------|
| **BOM cost** | < $80 AUD (volume 1000) | Bootstrap budget, must be cost-conscious |
| **Retail target** | $299 - $399 AUD | Competitive with Motogadget entry-level |

### 8.2 Sourcing Strategy

| Component | Strategy | Risk |
|-----------|----------|------|
| **Display** | Multiple suppliers evaluated | High - long lead times |
| **MCU** | ESP32-S3 common, multiple distributors | Low |
| **Case** | Outsourced to CNC contractor | Medium - quality control |
| **Harness** | Custom assembly | Low |
| **Buttons** | Off-the-shelf sealed switches | Low |

---

## 9. Prototype vs Production Differences

| Aspect | Prototype | Production |
|--------|-----------|------------|
| **Display** | Waveshare 3.49" (350 nits) | TBD high-brightness panel (900+ nits) |
| **Case** | 3D printed or dev board enclosure | CNC billet aluminium |
| **Mount** | Temporary clamp solution | Engineered triple-tree mount |
| **Harness** | Hand-wired with labels | Production harness with sealed connector |
| **IP rating** | Not tested | IP65/IP67 certified |

---

## 10. Dependencies and Open Items

| Item | Owner | Status | Impact |
|------|-------|--------|--------|
| MCU confirmation | Hardware Dev | Pending | Affects GPIO allocation, firmware architecture |
| Production display sourcing | TBD | Not started | Long lead time, critical path |
| Case contractor selection | Product | Not started | Affects timeline |
| Button component selection | Hardware Dev | Not started | Affects case design |
| Final wire colour assignments | Hardware Dev | Pending | Affects harness manufacturing |

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-01-10 | Lachlan Bartlett | Initial draft |

