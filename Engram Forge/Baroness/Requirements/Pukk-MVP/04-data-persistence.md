# Baroness Pukk - Data Persistence Requirements

**Document Status:** FOR REVIEW
**Owner:** Baroness Moto Co
**Version:** 1.0
**Date:** 2026-01-10
**Related:** 00-MVP-overview.md, 02-input-requirements.md

---

## Overview

This document specifies how the Baroness Pukk stores and retrieves persistent data across power cycles. Data persistence is critical for odometer accuracy, trip tracking, and user settings. The system must survive extended power loss, unexpected power cuts, and the harsh electrical environment of a motorcycle.

---

## 1. Persistence Requirements

### 1.1 Data Categories

| Category | Data | Persistence | Volatility |
|----------|------|-------------|------------|
| **Odometer** | Total distance travelled | Non-volatile | Never lost |
| **Trip meters** | Trip A and Trip B distances | Non-volatile | User-resettable |
| **Settings** | All user configuration | Non-volatile | User-resettable |
| **Runtime** | Current speed, RPM, alerts | Volatile (RAM) | Lost on power off |
| **Session** | Last selected widget | Non-volatile | Low priority |

### 1.2 Retention Requirements

| Data Type | Retention Period | Notes |
|-----------|------------------|-------|
| **Odometer** | 10 years minimum | Must exceed motorcycle lifetime |
| **Trip meters** | Indefinite until reset | Same as odometer |
| **Settings** | Indefinite until changed | Same as odometer |
| **Widget selection** | Best effort | Not critical if lost |

---

## 2. Storage Technology

### 2.1 ESP32-S3 Storage Options

| Technology | Capacity | Write Cycles | Notes |
|------------|----------|--------------|-------|
| **NVS (Flash)** | ~16KB usable | 100,000 | Built-in ESP-IDF library |
| **SPIFFS/LittleFS** | Configurable | 100,000 | Filesystem on flash |
| **External EEPROM** | 32KB - 128KB | 1,000,000 | Additional component |
| **External FRAM** | 32KB - 512KB | 10^12 (unlimited) | Best for frequent writes |

### 2.2 Recommended Architecture

| Data Type | Storage Technology | Rationale |
|-----------|-------------------|-----------|
| **Odometer** | External FRAM or EEPROM | Frequent writes, critical data |
| **Trip meters** | External FRAM or EEPROM | Frequent writes |
| **Settings** | NVS (internal flash) | Infrequent writes |
| **Widget selection** | NVS (internal flash) | Infrequent writes |

### 2.3 Acceptance Criteria

- [ ] Storage technology selected survives 10-year product life
- [ ] Write endurance exceeds expected write frequency (see Section 4)
- [ ] Data survives complete power loss without corruption
- [ ] Data survives battery disconnection for 30+ days

---

## 3. Odometer Storage

### 3.1 Odometer Specifications

| Requirement | Specification |
|-------------|---------------|
| **Resolution** | 0.1 km (100 metres) |
| **Maximum value** | 999,999.9 km |
| **Data type** | 32-bit unsigned integer (tenths of km) |
| **Storage size** | 4 bytes |

### 3.2 Write Strategy

The odometer must be updated frequently to minimise data loss on unexpected power failure.

| Strategy | Approach |
|----------|----------|
| **Distance threshold** | Write every 1 km (10 increments) |
| **Time threshold** | Write every 60 seconds if distance changed |
| **Power-down write** | Immediate write on shutdown signal (if available) |

### 3.3 Wear Levelling

To prevent flash wear-out, implement wear levelling:

| Technique | Description |
|-----------|-------------|
| **Multi-slot rotation** | Rotate between N storage locations |
| **Sequence number** | Track latest write with incrementing counter |
| **Checksum** | Validate data integrity on read |

Example: 8 slots × 5 bytes (4 data + 1 sequence) = 40 bytes total

### 3.4 Data Integrity

| Mechanism | Implementation |
|-----------|----------------|
| **CRC/Checksum** | CRC-8 or CRC-16 for each data block |
| **Redundancy** | Store same value in 2+ locations |
| **Validation** | Compare redundant copies on read |
| **Recovery** | Use newest valid value if mismatch |

### 3.5 Acceptance Criteria

- [ ] Odometer survives 30-day power loss without value change
- [ ] Odometer accurate within 0.1 km over 1000 km test
- [ ] Maximum data loss on unexpected power cut: 1 km
- [ ] Odometer cannot be reset by any user action
- [ ] Odometer cannot be modified via firmware update
- [ ] Storage survives 100,000 write cycles (10 years at 1 write/km, 10,000 km/year)

---

## 4. Trip Meter Storage

### 4.1 Trip Meter Specifications

| Requirement | Specification |
|-------------|---------------|
| **Quantity** | 2 (Trip A, Trip B) |
| **Resolution** | 0.1 km (100 metres) |
| **Maximum value** | 9,999.9 km |
| **Data type** | 24-bit unsigned integer (tenths of km) |
| **Storage size** | 3 bytes each (6 bytes total) |

### 4.2 Write Strategy

Same as odometer, but trips are user-resettable:

| Event | Action |
|-------|--------|
| **Distance threshold** | Write every 1 km |
| **Time threshold** | Write every 60 seconds if changed |
| **User reset** | Immediate write of zero value |
| **Power-down** | Immediate write if available |

### 4.3 Acceptance Criteria

- [ ] Trip values persist across power cycles
- [ ] Trip reset takes effect immediately (no stale data)
- [ ] Maximum data loss on unexpected power cut: 1 km
- [ ] Both trips independent (resetting A doesn't affect B)

---

## 5. Settings Storage

### 5.1 Settings Data Structure

| Setting | Data Type | Size | Default |
|---------|-----------|------|---------|
| **speed_units** | enum | 1 byte | km/h |
| **distance_units** | enum | 1 byte | km |
| **temp_units** | enum | 1 byte | °C |
| **time_format** | enum | 1 byte | 24h |
| **theme_id** | uint8 | 1 byte | 0 (default) |
| **brightness** | uint8 | 1 byte | 100 (%) |
| **wheel_circumference** | uint16 | 2 bytes | 2000 (mm) |
| **pulses_per_rev** | uint8 | 1 byte | 1 |
| **engine_cylinders** | uint8 | 1 byte | 4 |
| **engine_strokes** | uint8 | 1 byte | 4 |
| **tach_max_rpm** | uint16 | 2 bytes | 12000 |
| **redline_rpm** | uint16 | 2 bytes | 10000 |
| **neutral_polarity** | enum | 1 byte | ground |
| **hour** | uint8 | 1 byte | 12 |
| **minute** | uint8 | 1 byte | 0 |
| **last_widget** | uint8 | 1 byte | 0 (odo) |
| **checksum** | uint16 | 2 bytes | calculated |
| **Total** | | ~22 bytes | |

### 5.2 Write Strategy

| Event | Action |
|-------|--------|
| **Settings change** | Write immediately after user confirms |
| **Menu exit** | Ensure all pending changes written |
| **Factory reset** | Write default values |

### 5.3 Settings Validation

| Check | Action if Failed |
|-------|------------------|
| **Checksum mismatch** | Load defaults, warn user |
| **Out-of-range value** | Clamp to valid range or use default |
| **Version mismatch** | Migrate or reset (firmware update scenario) |

### 5.4 Acceptance Criteria

- [ ] All settings persist across power cycles
- [ ] Invalid settings detected and handled gracefully
- [ ] Factory reset restores all defaults
- [ ] Settings fit within available storage
- [ ] Write frequency low (typical: < 1 per ride)

---

## 6. Clock/Time Persistence

### 6.1 Time Keeping

| Requirement | Specification |
|-------------|---------------|
| **RTC** | External RTC module with battery backup (recommended) |
| **Fallback** | Software RTC (counts from last set time) |
| **Accuracy** | ±2 minutes per month (with RTC) |
| **Battery** | CR2032 or similar coin cell |

### 6.2 Implementation Options

| Option | Pros | Cons |
|--------|------|------|
| **Hardware RTC (e.g., DS3231)** | Accurate, maintains time when off | Additional component, cost |
| **ESP32 internal RTC** | No extra parts | Requires power to maintain |
| **Saved timestamp** | Simplest | Time wrong after power loss |

### 6.3 MVP Approach

For MVP, use software RTC with saved time:
- Store time on each write (with odometer)
- On boot, load last saved time and start counting
- User may need to reset time after extended power loss

### 6.4 Acceptance Criteria

- [ ] Time displayed correctly after normal power cycle
- [ ] Time can be set by user via settings menu
- [ ] Graceful handling if time is unknown (display "- -:- -" or hide)
- [ ] If hardware RTC used, battery lasts 5+ years

---

## 7. Data Initialisation

### 7.1 First Boot

| Condition | Action |
|-----------|--------|
| **No data found** | Initialise all values to defaults |
| **Corrupted data** | Reset to defaults, log error |
| **Valid data** | Load normally |

### 7.2 Factory Reset

| Data Type | Action |
|-----------|--------|
| **Odometer** | **Not reset** (permanent) |
| **Trip meters** | Reset to 0.0 |
| **Settings** | Reset to defaults |
| **Time** | Reset to 12:00 |
| **Widget selection** | Reset to odometer |

### 7.3 Acceptance Criteria

- [ ] First boot completes without user intervention
- [ ] Factory reset accessible but requires confirmation
- [ ] Factory reset does not affect odometer
- [ ] System recovers gracefully from corrupted storage

---

## 8. Data Security

### 8.1 Odometer Integrity

The odometer must not be tampered with (legal requirement in many jurisdictions):

| Protection | Implementation |
|------------|----------------|
| **No user reset** | No menu option, no button combination |
| **Firmware protection** | Odometer value not modifiable via OTA |
| **Signed storage** | Cryptographic signature (optional, post-MVP) |

### 8.2 Acceptance Criteria

- [ ] No user-accessible method to reset or modify odometer
- [ ] Odometer manipulation requires hardware access (acceptable)
- [ ] Firmware update does not reset or corrupt odometer

---

## 9. Power Failure Handling

### 9.1 Unexpected Power Loss

| Scenario | Risk | Mitigation |
|----------|------|------------|
| **Battery disconnect** | Data loss since last write | Frequent periodic writes |
| **Ignition off** | Expected, time for shutdown | Detect and perform final write |
| **Voltage brown-out** | MCU reset mid-write | Atomic writes, redundancy |

### 9.2 Voltage Monitoring

| Threshold | Action |
|-----------|--------|
| **< 9V for 100ms** | Trigger emergency data save |
| **< 7V** | Graceful shutdown, stop UI updates |

### 9.3 Acceptance Criteria

- [ ] Data survives ignition-off power cut
- [ ] Data survives quick battery disconnect (< 1 second)
- [ ] Maximum data loss on hard power cut: 1 km distance
- [ ] No data corruption on any power failure scenario

---

## 10. Storage Map

### 10.1 Example Memory Layout (FRAM)

| Address | Size | Content |
|---------|------|---------|
| 0x0000 | 4 bytes | Magic number (identifies valid data) |
| 0x0004 | 2 bytes | Data version (for migration) |
| 0x0006 | 40 bytes | Odometer slots (8 × 5 bytes) |
| 0x002E | 12 bytes | Trip A slots (2 × 6 bytes) |
| 0x003A | 12 bytes | Trip B slots (2 × 6 bytes) |
| 0x0046 | 6 bytes | Last write timestamp |
| 0x004C | ... | Reserved for future use |

### 10.2 NVS Keys (Internal Flash)

| Key | Type | Content |
|-----|------|---------|
| `settings` | blob | All user settings (22 bytes) |
| `last_widget` | uint8 | Selected widget index |
| `boot_count` | uint32 | Diagnostics (optional) |

---

## 11. Testing Requirements

### 11.1 Test Scenarios

| Test | Procedure | Pass Criteria |
|------|-----------|---------------|
| **Power cycle retention** | Write data, power off, power on | Data unchanged |
| **Extended power loss** | Power off for 30 days | Data unchanged |
| **Rapid power cycling** | 100 on/off cycles in 1 hour | No data corruption |
| **Brown-out simulation** | Drop voltage to 7V for 500ms | Data saved or unchanged |
| **Write endurance** | Simulate 100,000 writes | All writes successful |
| **Corruption recovery** | Corrupt storage, boot | Defaults loaded, error logged |

### 11.2 Acceptance Criteria

- [ ] All test scenarios pass
- [ ] Test results documented
- [ ] Automated tests implemented in firmware test suite

---

## 12. Dependencies and Open Items

| Item | Owner | Status | Impact |
|------|-------|--------|--------|
| Storage IC selection | Hardware Dev | Pending | Affects firmware architecture |
| Hardware RTC decision | Hardware Dev | Pending | Affects BOM and time accuracy |
| Voltage monitoring circuit | Hardware Dev | Pending | Affects power-fail handling |
| Storage library selection | Hardware Dev | Pending | ESP-IDF NVS vs custom |

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-01-10 | Lachlan Bartlett | Initial draft |

