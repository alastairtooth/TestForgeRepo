# Baroness Pukk - Input Requirements

**Document Status:** FOR REVIEW
**Owner:** Baroness Moto Co
**Version:** 1.0
**Date:** 2026-01-10
**Related:** 00-MVP-overview.md, 01-hardware-requirements.md

---

## Overview

This document specifies the sensor inputs, alert signals, and control inputs for the Baroness Pukk MVP. All inputs are designed for pre-CAN bus motorcycles (typically pre-2008) using traditional wired signals.

---

## 1. Speedometer Input

### 1.1 Sensor Type

| Requirement           | Specification                | Rationale                        |
| --------------------- | ---------------------------- | -------------------------------- |
| **Primary method**    | Hall effect sensor           | Reliable, no mechanical wear     |
| **Mounting location** | Front wheel (typically)      | Standard for aftermarket speedos |
| **Magnet**            | Neodymium, included with kit | Strong signal, compact size      |

### 1.2 Signal Characteristics

| Parameter               | Specification                   | Notes                               |
| ----------------------- | ------------------------------- | ----------------------------------- |
| **Signal type**         | Open-collector or voltage pulse | Compatible with most Hall sensors   |
| **Voltage range**       | 0V - 12V                        | Standard automotive levels          |
| **Minimum pulse width** | 1ms                             | Reject noise spikes                 |
| **Maximum frequency**   | 500 Hz                          | Covers 300+ km/h with typical wheel |
| **Pull-up**             | Internal 10kΩ to 5V             | Provided by MCU GPIO                |

### 1.3 Calibration

| Parameter | User-Configurable | Default |
|-----------|-------------------|---------|
| **Wheel circumference** | Yes | 2000mm (typical 17" sport tyre) |
| **Pulses per revolution** | Yes | 1 (single magnet) |
| **Speed offset correction** | No (MVP) | Future feature for fine-tuning |

#### Calibration Method

1. User enters tyre circumference in mm (or selects from common tyre sizes)
2. Alternatively: user enters tyre width, aspect ratio, and rim diameter
3. System calculates speed from: `speed = (circumference × pulse_frequency × 3.6) / pulses_per_rev`

### 1.4 Acceptance Criteria

- [ ] Speed displays within ±2 km/h of reference GPS at 60 km/h
- [ ] Speed displays within ±3 km/h of reference GPS at 120 km/h
- [ ] Speed updates displayed at minimum 4 Hz refresh rate
- [ ] Zero speed displayed when no pulses received for 2 seconds
- [ ] Speed reading stable (no flicker) during constant velocity cruise
- [ ] System handles noisy signals (debounce) without false readings
- [ ] User can calibrate wheel circumference without external tools

---

## 2. Tachometer Input

### 2.1 Signal Source

| Requirement | Specification | Notes |
|-------------|---------------|-----------|
| **Signal source** | Ignition coil negative terminal | Standard for aftermarket tachos |
| **Alternative** | CDI/ECU tach output (if available) | Some bikes have dedicated output |

### 2.2 Signal Characteristics

| Parameter             | Specification                           | Notes                        |
| --------------------- | --------------------------------------- | ---------------------------- |
| **Signal type**       | 12V pulse (may include noise/ringing)   | Needs filtering              |
| **Voltage range**     | -50V to +50V tolerance                  | Coil spikes can be severe    |
| **Input protection**  | Clamping diodes, resistor divider       | Protect MCU input            |
| **Trigger threshold** | Configurable (typically 2V rising edge) | Filter noise                 |
| **Maximum RPM**       | 20,000 RPM                              | Cover high-revving inline-4s |

### 2.3 Engine Configuration

| Parameter | User-Configurable | Options |
|-----------|-------------------|---------|
| **Cylinders** | Yes | 1, 2, 3, 4, 6 |
| **Strokes** | Yes | 2-stroke, 4-stroke |
| **Firing pattern** | Calculated | Based on cylinder/stroke selection |

#### RPM Calculation

For a 4-stroke engine:
- 1 cylinder: 1 pulse per 2 revolutions (0.5 pulses per rev)
- 2 cylinders: 1 pulse per revolution (360° twins) or 2 pulses per rev (180° twins)
- 4 cylinders: 2 pulses per revolution (typical inline-4)
- 6 cylinders: 3 pulses per revolution (e.g., Honda CBX, Kawasaki Z1300)

For a 2-stroke engine:
- Pulses per revolution = number of cylinders (each cylinder fires every revolution)

`RPM = (pulse_frequency × 60) / pulses_per_revolution`

### 2.4 Acceptance Criteria

- [ ] RPM displays within ±100 RPM at idle (typically 1000-1500 RPM)
- [ ] RPM displays within ±200 RPM at redline
- [ ] RPM updates at minimum 10 Hz refresh rate (smooth needle movement if analogue style)
- [ ] RPM drops to zero within 1 second of engine stop
- [ ] System rejects noise spikes (no false high-RPM readings)
- [ ] User can configure engine type without external tools
- [ ] Common engine presets available (e.g., "Honda CB750 SOHC", "Yamaha SR500")

---

## 3. Odometer and Trip Meters

### 3.1 Odometer

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| **Resolution** | 0.1 km (or 0.1 mi) | Industry standard |
| **Maximum value** | 999,999.9 km | Lifetime of most bikes |
| **Persistence** | Saved to non-volatile storage | Survives power cycles |
| **Resettable** | No | Odometer tampering prevention |

### 3.2 Trip Meters

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| **Quantity** | 2 (Trip A, Trip B) | One for tank range, one for daily/journey |
| **Resolution** | 0.1 km (or 0.1 mi) | Match odometer |
| **Maximum value** | 9,999.9 km | Sufficient for any single trip |
| **Persistence** | Saved to non-volatile storage | Survives power cycles |
| **Resettable** | Yes | User-initiated via button |

### 3.3 Distance Calculation

| Source | Method |
|--------|--------|
| **Speed sensor pulses** | Count pulses, multiply by wheel circumference |

`distance_increment = pulse_count × wheel_circumference`

### 3.4 Acceptance Criteria

- [ ] Odometer accuracy within ±1% over 100 km (verified against GPS)
- [ ] Odometer value persists after 30-day power loss
- [ ] Odometer cannot be reset through any user-accessible means
- [ ] Trip meters reset to 0.0 on user command
- [ ] Trip meters persist across power cycles until reset
- [ ] Trip reset requires intentional action (long press, not short press)
- [ ] Distance accumulates correctly at all speeds (1 km/h to 200 km/h)

---

## 4. Alert Inputs

### 4.1 High Beam Indicator

| Parameter | Specification | Notes |
|-----------|---------------|-------|
| **Signal type** | +12V when high beam active | Standard motorcycle wiring |
| **Input impedance** | High (> 10kΩ) | Don't load circuit |
| **Threshold** | > 8V = ON, < 4V = OFF | Hysteresis to prevent flicker |
| **Display** | Blue icon on dashboard | Standard colour convention |

#### Acceptance Criteria

- [ ] High beam icon appears within 100ms of signal going high
- [ ] High beam icon disappears within 100ms of signal going low
- [ ] No false activation from voltage spikes
- [ ] Icon clearly visible in all lighting conditions

### 4.2 Neutral Indicator

| Parameter | Specification | Notes |
|-----------|---------------|-------|
| **Signal type** | Ground when in neutral (typical) | Neutral switch grounds when engaged |
| **Alternative** | +12V when in neutral | Some bikes wire opposite |
| **Configuration** | User-selectable polarity | Accommodate both wiring types |
| **Display** | Green "N" on dashboard | Universal convention |

#### Acceptance Criteria

- [ ] Neutral indicator appears within 100ms of gear selection
- [ ] Works with both grounding and +12V type switches (configurable)
- [ ] No false triggering during gear changes
- [ ] Icon clearly visible in all lighting conditions

### 4.3 Turn Signal Indicators

| Parameter | Specification | Notes |
|-----------|---------------|-------|
| **Inputs** | Left and Right, separate wires | +12V when flashing |
| **Flash rate** | Passes through actual flash rate | Matches external indicators |
| **Display** | Left/right arrows on dashboard | Standard chevron or arrow icons |
| **Hazard mode** | Both arrows flash | Automatically detected |

#### Acceptance Criteria

- [ ] Turn indicators flash in sync with external lights (±50ms)
- [ ] Left and right are clearly distinguishable
- [ ] Hazard mode (both flashing) clearly displayed
- [ ] Icons visible in direct sunlight

### 4.4 Engine Temperature Warning

| Parameter | Specification | Notes |
|-----------|---------------|-------|
| **Signal type** | +12V when temperature warning active | From OEM temp switch |
| **Alternative** | Analogue temperature sensor input | Future enhancement |
| **Display** | Red thermometer icon | Universal warning symbol |
| **Priority** | High - prominent display | Safety-critical alert |

#### Acceptance Criteria

- [ ] Warning icon appears within 100ms of signal activation
- [ ] Warning icon uses high-visibility colour (red recommended)
- [ ] Warning icon cannot be obscured by other UI elements
- [ ] Optional: audible alert (if buzzer fitted - future feature)

---

## 5. Alert Input Summary

| Alert | Wire Colour | Signal Type | Icon Colour |
|-------|-------------|-------------|-------------|
| High Beam | Yellow | +12V active | Blue |
| Neutral | Brown | Ground active (configurable) | Green |
| Left Turn | Orange | +12V flashing | Amber |
| Right Turn | Blue | +12V flashing | Amber |
| Temperature Warning | Purple | +12V active | Red |

---

## 6. Input Signal Conditioning

### 6.1 Protection Requirements

| Hazard | Protection Method |
|--------|-------------------|
| **Over-voltage (>12V spikes)** | Clamping diodes to supply rails |
| **Reverse voltage** | Series diode or polarity protection |
| **Noise/EMI** | RC low-pass filter on each input |
| **Static discharge** | ESD protection diodes |

### 6.2 Input Filtering

| Input | Filter Type | Cutoff |
|-------|-------------|--------|
| Speed sensor | Digital debounce | 1ms minimum pulse width |
| Tachometer | Hardware RC + digital | Reject < 100µs pulses |
| Alert inputs | Digital debounce | 50ms stable before change |

### 6.3 Acceptance Criteria

- [ ] No input damage from 40V transient (ISO 7637-2)
- [ ] No input damage from reversed polarity (accidental miswire)
- [ ] System operates normally in high-EMI environment (near ignition system)
- [ ] No false readings from ignition noise, charging system ripple, or indicator flasher relay

---

## 7. Button Control Input

Refer to **01-hardware-requirements.md Section 6** for physical button specifications.

### 7.1 Button Functions (MVP)

| Button | Action | Result |
|--------|--------|--------|
| **Left (MODE)** | Short press | Cycle to next secondary widget |
| **Left (MODE)** | Long press (2s) | Enter settings menu |
| **Right (SELECT)** | Short press | Confirm selection / cycle trip display |
| **Right (SELECT)** | Long press (2s) | Reset current trip meter |
| **Both** | Long press (5s) | Factory reset (with confirmation) |

### 7.2 Debouncing

| Parameter | Value |
|-----------|-------|
| **Debounce time** | 20ms |
| **Short press** | Release within 500ms |
| **Long press** | Hold for 2000ms |
| **Very long press** | Hold for 5000ms |

### 7.3 Acceptance Criteria

- [ ] Button press registered within 100ms of release
- [ ] No double-registration from switch bounce
- [ ] Long press threshold accurate to ±200ms
- [ ] Button functions work while riding (gloves, vibration)
- [ ] Visual feedback on button press (UI response within 100ms)

---

## 8. Input Connector Pinout

### 8.1 Main Harness Connector

| Pin | Wire Colour | Function | Direction |
|-----|-------------|----------|-----------|
| 1 | Red | +12V Switched | Input |
| 2 | Black | Ground | - |
| 3 | White | Speed Sensor | Input |
| 4 | Green | Tachometer | Input |
| 5 | Yellow | High Beam | Input |
| 6 | Brown | Neutral | Input |
| 7 | Orange | Left Turn | Input |
| 8 | Blue | Right Turn | Input |
| 9 | Purple | Temp Warning | Input |

### 8.2 Connector Specification

| Requirement | Specification |
|-------------|---------------|
| **Type** | Sealed automotive (e.g., Superseal 1.0, Deutsch DT) |
| **Pins** | 9-pin minimum |
| **Current rating** | 3A per pin minimum |
| **IP rating** | IP67 when mated |

---

## 9. Installation Considerations

### 9.1 Wiring Guidelines

| Guideline | Rationale |
|-----------|-----------|
| Route wires away from exhaust | Heat damage prevention |
| Use cable ties or loom tape | Prevent chafing |
| Allow service loop at connector | Ease of removal |
| Splice with quality connectors | Scotch-lok or solder + heatshrink |
| Test each wire after installation | Verify correct connection |

### 9.2 Common Installation Scenarios

| Bike Type | Speedometer | Tachometer | Notes |
|-----------|-------------|------------|-------|
| Cable speedo (stock) | Replace with Hall sensor | Tap ignition coil | Most common scenario |
| Electronic speedo (stock) | May reuse existing sensor | Tap ignition coil | Check sensor compatibility |
| No stock tacho | N/A | Tap ignition coil | Adds functionality |
| CDI with tach output | N/A | Use dedicated output | Cleaner signal |

### 9.3 Acceptance Criteria

- [ ] Installation guide covers top 10 target motorcycles by model
- [ ] Wiring diagram included in package and available online
- [ ] Troubleshooting section addresses common issues
- [ ] Estimated installation time: under 2 hours for experienced installer

---

## 10. Dependencies and Open Items

| Item | Owner | Status | Impact |
|------|-------|--------|--------|
| Hall sensor selection | Hardware Dev | Pending | Affects kit contents, wiring guide |
| Input protection circuit design | Hardware Dev | Pending | Critical for reliability |
| Signal threshold calibration | Hardware Dev | Pending | Requires bench testing |
| Common bike wiring guide | Product | Not started | User experience |

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-01-10 | Lachlan Bartlett | Initial draft |

