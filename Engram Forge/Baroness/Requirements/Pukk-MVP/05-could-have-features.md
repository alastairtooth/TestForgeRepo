# Baroness Pukk - Deferred Features (MoSCoW)

**Document Status:** FOR REVIEW
**Owner:** Baroness Moto Co
**Version:** 1.1
**Date:** 2026-01-11
**Related:** 00-MVP-overview.md

---

## Overview

This document catalogues features considered for the Baroness Pukk that are not part of the MVP "Must Have" scope. Features are prioritised using MoSCoW methodology:

| Priority | Definition |
|----------|------------|
| **Should Have** | High-value features to include if MVP is delivered ahead of schedule. Strong candidates for first firmware update. |
| **Could Have** | Nice-to-have features that add value but are not critical. May be added via post-launch firmware updates. |
| **Won't Have (this release)** | Explicitly out of scope for Pukk. Reserved for Baroness Alpha or future hardware revisions. |

Each feature includes rationale for its priority level and implementation complexity assessment.

---

# Should Have Features

These features should be prioritised if the MVP is delivered ahead of schedule, or included in the first firmware update post-launch.

---

## 1. Bluetooth OTA Firmware Updates

**MoSCoW Priority: SHOULD HAVE**

### 1.1 Feature Description

Enable firmware updates via Bluetooth Low Energy (BLE) from a companion app or web interface, eliminating the need to physically connect USB or remove the unit from the motorcycle.

### 1.2 Rationale for Priority

| Factor | Assessment |
|--------|------------|
| **Complexity** | Medium - BLE stack + OTA protocol |
| **Support burden** | Low - reduces support by enabling remote fixes |
| **Value to user** | High - device is permanently mounted, USB access difficult |
| **Hardware impact** | Low - ESP32-S3 has built-in BLE |

**Key Justification:** The Pukk will be permanently mounted to the motorcycle's triple tree. Requiring USB connection for firmware updates means the rider must either:
- Remove the unit (time-consuming, risks damage)
- Awkwardly connect USB cable while mounted (poor UX)

Bluetooth OTA solves this by allowing updates via phone, which riders always have with them. This significantly improves the post-sale support experience and enables rapid bug fixes.

### 1.3 Implementation Approach

| Component | Description |
|-----------|-------------|
| **BLE stack** | ESP-IDF BLE libraries (built into ESP32-S3) |
| **OTA protocol** | ESP-IDF OTA update mechanism over BLE |
| **Companion app** | Minimal app for iOS/Android - firmware update only (not full Alpha companion) |
| **Alternative** | Web Bluetooth API for browser-based updates (Chrome/Edge) |

### 1.4 Requirements (If Implemented)

- BLE pairing between Pukk and phone/computer
- Secure firmware verification (signed images)
- Progress indication on Pukk display during update
- Rollback capability if update fails
- Update time under 5 minutes for typical firmware
- Battery/power warning before starting update

### 1.5 Estimated Effort

| Aspect | Estimate |
|--------|----------|
| **Firmware (BLE + OTA)** | 2-3 weeks |
| **Companion app (minimal)** | 1-2 weeks |
| **Testing** | 1 week |
| **Documentation** | 2 days |

### 1.6 Note on Scope

This is **not** the full phone connectivity feature (notifications, music, navigation) which remains reserved for Baroness Alpha. This is specifically BLE for firmware updates only - a much simpler implementation that delivers high value for serviceability.

---

# Could Have Features

These features add value but are not critical. Include if time permits or via post-launch firmware updates.

---

## 2. Gear Position Indicator

### 1.1 Feature Description

Display current gear position (N, 1, 2, 3, 4, 5, 6) on the dashboard.

### 1.2 Rationale for Deferral

| Factor | Assessment |
|--------|------------|
| **Complexity** | High - requires per-bike calibration |
| **Support burden** | High - many edge cases, user confusion |
| **Value to user** | Medium - nice to have, not essential |
| **Hardware impact** | Low - uses existing tach/speed signals |

### 1.3 Implementation Approach (Future)

| Method | Description | Complexity |
|--------|-------------|------------|
| **Calculated (speed/RPM)** | Derive gear from speed/RPM ratio | Medium |
| **Direct sensor** | Tap into gearbox position sensor (if available) | Low |
| **Calibration wizard** | User rides through each gear to teach ratios | High UX effort |

### 1.4 Requirements (If Implemented)

- Calculate gear from speed and RPM ratio
- User calibrates gear ratios during setup wizard
- Display gear position in secondary widget area or dedicated zone
- Handle edge cases: clutch in, between gears, false neutrals
- Per-bike profiles (save calibration for different motorcycles)

### 1.5 Estimated Effort

| Aspect | Estimate |
|--------|----------|
| **Firmware** | 2 weeks |
| **UI design** | 2 days |
| **Testing** | 1 week (multiple bike types) |
| **Documentation** | 2 days |

---

## 2. Voltmeter

### 2.1 Feature Description

Display battery/charging system voltage on the dashboard.

### 2.2 Rationale for Deferral

| Factor | Assessment |
|--------|------------|
| **Complexity** | Low |
| **Support burden** | Low |
| **Value to user** | Medium - diagnostic use |
| **Hardware impact** | Low - voltage divider required |

### 2.3 Implementation Approach (Future)

| Aspect | Requirement |
|--------|-------------|
| **Hardware** | Voltage divider on power input to bring 12V down to ADC-safe level |
| **Firmware** | ADC reading, scaling, averaging |
| **UI** | Display as secondary widget: "12.4 V" |
| **Accuracy** | ±0.1V is sufficient |

### 2.4 Requirements (If Implemented)

- Display voltage in format "XX.X V"
- Range: 8.0V - 16.0V (clamped display)
- Update rate: 1 Hz (averaged)
- Warning indication if voltage below 11.5V or above 15.0V
- Add as optional secondary widget

### 2.5 Estimated Effort

| Aspect | Estimate |
|--------|----------|
| **Hardware** | Minimal (resistor divider, may already exist) |
| **Firmware** | 2 days |
| **UI design** | 0.5 days |
| **Testing** | 1 day |

### 2.6 Candidate for Firmware Update

**Yes** - if hardware includes voltage sensing, this can ship as a firmware update.

---

## 3. Tyre Pressure Monitoring (TPMS)

### 3.1 Feature Description

Display tyre pressure and temperature for front and rear tyres using wireless sensors mounted on valve stems.

### 3.2 Rationale for Deferral

| Factor | Assessment |
|--------|------------|
| **Complexity** | High - separate sensor ecosystem |
| **Support burden** | Medium - sensor pairing, battery replacement |
| **Value to user** | Medium-High - safety feature |
| **Hardware impact** | High - RF receiver required, BOM cost |

### 3.3 Implementation Approach (Future)

| Option | Description | Complexity |
|--------|-------------|------------|
| **Bluetooth TPMS sensors** | Off-the-shelf BLE sensors | Medium |
| **Proprietary RF sensors** | 433MHz sensors, custom receiver | High |
| **Integrate existing system** | Read from existing TPMS (if fitted) | Low (rare) |

### 3.4 Requirements (If Implemented)

- Display front and rear tyre pressure (PSI or bar, configurable)
- Display tyre temperature (°C or °F)
- Low pressure warning threshold (user-configurable)
- High temperature warning threshold
- Sensor pairing via settings menu
- Battery low warning for sensors
- Works with valve-stem sensors (most common aftermarket type)

### 3.5 UI Display Options

| Option | Layout |
|--------|--------|
| **Dedicated widget** | "F: 32 PSI / R: 36 PSI" |
| **Warning only** | Icon appears only when pressure low |
| **Dedicated screen** | Full tyre status on long-press |

### 3.6 Estimated Effort

| Aspect | Estimate |
|--------|----------|
| **Hardware** | PCB revision for RF or ensure BLE antenna |
| **Firmware** | 3-4 weeks (sensor protocol, pairing, display) |
| **UI design** | 1 week |
| **Testing** | 2 weeks (sensor compatibility, range) |

### 3.7 Candidate for Firmware Update

**Partial** - requires hardware BLE capability. If ESP32 BLE is exposed, could add via firmware. Otherwise requires hardware revision.

---

## 4. Lap Timer

### 4.1 Feature Description

Manual lap timer for track day or spirited riding timing.

### 4.2 Rationale for Deferral

| Factor | Assessment |
|--------|------------|
| **Complexity** | Low |
| **Support burden** | Low |
| **Value to user** | Low (niche use case) |
| **Hardware impact** | None |

### 4.3 Requirements (If Implemented)

- Start/stop timer with button combination
- Display current lap time
- Store best lap and last lap
- Reset function
- Add as secondary widget or dedicated mode

### 4.4 Estimated Effort

| Aspect | Estimate |
|--------|----------|
| **Firmware** | 2-3 days |
| **UI design** | 0.5 days |
| **Testing** | 0.5 days |

### 4.5 Candidate for Firmware Update

**Yes** - pure firmware feature.

---

## 5. Data Logging

### 5.1 Feature Description

Record telemetry data (speed, RPM, alerts) for later analysis.

### 5.2 Rationale for Deferral

| Factor | Assessment |
|--------|------------|
| **Complexity** | Medium-High |
| **Support burden** | Medium - data retrieval, format support |
| **Value to user** | Medium (enthusiasts, tuners) |
| **Hardware impact** | Medium - storage capacity |

### 5.3 Implementation Approach (Future)

| Approach | Description |
|----------|-------------|
| **Internal flash** | Log to spare flash space, retrieve via USB |
| **SD card** | Add SD card slot for unlimited storage |
| **Bluetooth transfer** | Send logs to phone app (requires BLE) |

### 5.4 Requirements (If Implemented)

- Log speed, RPM, timestamp at configurable rate (1-10 Hz)
- Log duration: at least 4 hours at 1 Hz
- Data format: CSV or binary (documented format)
- Retrieval via USB or (future) phone app
- Auto-start logging on power-on (configurable)
- Ring buffer or session-based storage

### 5.5 Estimated Effort

| Aspect | Estimate |
|--------|----------|
| **Firmware** | 2-3 weeks |
| **Hardware** | None (internal) or SD card slot (revision) |
| **Tools** | Data extraction utility |
| **Documentation** | Data format spec |

### 5.6 Candidate for Firmware Update

**Partial** - basic logging to internal flash possible. Full-featured requires hardware (SD slot, BLE for transfer).

---

# Won't Have (This Release)

These features are explicitly out of scope for the Pukk MVP. Reserved for Baroness Alpha or future products.

---

## 7. Full Phone Connectivity

**MoSCoW Priority: WON'T HAVE (this release)**

### 7.1 Feature Description

Connect to rider's phone for notifications, music control, navigation, or companion app.

### 7.2 Rationale for Exclusion

| Factor | Assessment |
|--------|------------|
| **Complexity** | Very High |
| **Support burden** | Very High - phone OS updates, device compatibility |
| **Value to user** | High |
| **Hardware impact** | Medium - ensure BLE antenna works |

### 7.3 Reserved For

This feature is explicitly reserved for the **Baroness Alpha** product line.

**Note:** Basic BLE for OTA firmware updates (Section 1) is separate and may be included as a Should Have. Full phone connectivity includes notifications, music control, navigation display, and companion app features - a significantly larger scope.

### 6.4 Requirements (Alpha)

- Bluetooth LE 5.0 connectivity
- Companion app for iOS and Android
- Incoming call/message notification
- Music playback control (play/pause, skip)
- Turn-by-turn navigation display
- Ride logging with GPS (via phone)
- Remote configuration via app

---

## 7. Ambient Light Sensor

### 7.1 Feature Description

Automatically adjust display brightness based on ambient light conditions.

### 7.2 Rationale for Deferral

| Factor | Assessment |
|--------|------------|
| **Complexity** | Low |
| **Support burden** | Low |
| **Value to user** | Medium - convenience |
| **Hardware impact** | Medium - sensor placement, PCB revision |

### 7.3 Requirements (If Implemented)

- Photoresistor or dedicated light sensor
- Smooth brightness transitions (not jarring)
- User can override to manual mode
- Sensor placement visible to ambient light, not blocked

### 7.4 Estimated Effort

| Aspect | Estimate |
|--------|----------|
| **Hardware** | PCB revision, sensor sourcing |
| **Firmware** | 1-2 days |
| **Calibration** | 0.5 days |

### 7.5 Candidate for Firmware Update

**No** - requires hardware sensor.

---

## 8. Service Reminders

### 8.1 Feature Description

Track distance since last service, remind user when service is due.

### 8.2 Rationale for Deferral

| Factor | Assessment |
|--------|------------|
| **Complexity** | Low |
| **Support burden** | Low |
| **Value to user** | Low-Medium |
| **Hardware impact** | None |

### 8.3 Requirements (If Implemented)

- User sets service interval (e.g., every 5,000 km)
- User can reset service counter after performing service
- Warning icon or message when service is due
- Store in persistent settings

### 8.4 Estimated Effort

| Aspect | Estimate |
|--------|----------|
| **Firmware** | 2-3 days |
| **UI** | 1 day |
| **Testing** | 0.5 days |

### 8.5 Candidate for Firmware Update

**Yes** - pure firmware feature.

---

## 9. Customisable Alert Thresholds

### 9.1 Feature Description

User-configurable thresholds for warnings beyond the standard alerts.

### 9.2 Examples

| Alert | Threshold |
|-------|-----------|
| **Speed warning** | Flash at 100 km/h (school zone reminder) |
| **RPM shift light** | Flash at 8,500 RPM |
| **Engine temp** | Already provided via OEM sensor |

### 9.3 Rationale for Deferral

| Factor | Assessment |
|--------|------------|
| **Complexity** | Low |
| **Support burden** | Low |
| **Value to user** | Medium |
| **Hardware impact** | None |

### 9.4 Candidate for Firmware Update

**Yes** - pure firmware feature.

---

## 10. Additional Colour Themes

### 10.1 Feature Description

Expanded selection of colour themes beyond the initial 4-5 presets.

### 10.2 Rationale for Deferral

| Factor | Assessment |
|--------|------------|
| **Complexity** | Very Low |
| **Support burden** | Very Low |
| **Value to user** | Low |
| **Hardware impact** | None |

### 10.3 Implementation

Add more preset themes or allow custom RGB input.

### 10.4 Candidate for Firmware Update

**Yes** - can be added trivially.

---

## 11. Multi-Language Support

### 11.1 Feature Description

UI text in languages other than English.

### 11.2 Rationale for Deferral

| Factor | Assessment |
|--------|------------|
| **Complexity** | Medium |
| **Support burden** | Medium - translation accuracy |
| **Value to user** | Medium (non-English markets) |
| **Hardware impact** | None |

### 11.3 Priority Markets

1. German (DE)
2. French (FR)
3. Spanish (ES)
4. Italian (IT)
5. Japanese (JP)

### 11.4 Candidate for Firmware Update

**Yes** - localisation can be added if architecture supports it.

---

## 13. Summary Prioritisation (MoSCoW)

### 13.1 Should Have (First Priority After MVP)

| Feature | Firmware-Only? | Effort | Rationale |
|---------|----------------|--------|-----------|
| **Bluetooth OTA Updates** | Yes (ESP32 BLE) | Medium | Critical for serviceability - device is mounted |
| **Voltmeter** | Yes (if HW ready) | Low | High value, low effort |
| **Alert thresholds** | Yes | Low | Speed/RPM warnings, easy win |

### 13.2 Could Have (Second Priority)

| Feature | Firmware-Only? | Effort | Rationale |
|---------|----------------|--------|-----------|
| Service reminders | Yes | Low | Useful, low effort |
| Additional themes | Yes | Very Low | Customer requests, trivial |
| Gear indicator | Yes | Medium | Popular request, complex calibration |
| Multi-language | Yes | Medium | Market expansion |
| Lap timer | Yes | Low | Niche but easy |
| TPMS | Partial (needs BLE) | High | Valuable but complex |
| Data logging | Partial | Medium | Enthusiast feature |
| Ambient light sensor | No (hardware) | Medium | Requires PCB revision |

### 13.3 Won't Have (This Release)

| Feature | Rationale |
|---------|-----------|
| Full phone connectivity | Reserved for Baroness Alpha |

### 13.4 Recommended First Firmware Update

1. **Bluetooth OTA** (enables all future updates to be simple)
2. Voltmeter display (if hardware ready)
3. Speed/RPM warning thresholds
4. 2-3 additional colour themes

---

## 14. Dependencies

| Feature | Hardware Dependency |
|---------|---------------------|
| Bluetooth OTA | ESP32-S3 BLE (built-in) |
| Voltmeter | Voltage divider on ADC input |
| TPMS | BLE antenna / receiver |
| Ambient light | Photosensor |
| Data logging | Storage capacity / SD slot |
| Phone connectivity | BLE stack, antenna |
| Gear indicator | None (uses existing sensors) |
| Lap timer | None |
| Service reminders | None |

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-01-10 | Lachlan Bartlett | Initial draft |
| 1.1 | 2026-01-11 | Lachlan Bartlett | Applied MoSCoW prioritisation; added Bluetooth OTA as Should Have; restructured document with priority sections |

