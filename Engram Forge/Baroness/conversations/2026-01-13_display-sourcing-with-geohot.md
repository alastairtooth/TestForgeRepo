# Display Sourcing Session with George Hotz Engram

**Date:** 2026-01-13
**Participants:** Saxon Tooth, George Hotz (engram)
**Topic:** Baroness Pukk display selection and MCU considerations

---

## Session Summary

Comprehensive review of the Baroness Pukk MVP requirements with focus on display sourcing for a motorcycle dashboard. Evaluated LCD vs OLED options, identified specific displays, and discussed MCU alternatives.

---

## Key Decisions & Findings

### Display Requirements Confirmed
- **Form factor:** Bar type, 80-90mm wide × 23-35mm tall
- **Brightness:** 900+ nits ideal, 700+ nits minimum with hood
- **Technology:** AMOLED preferred for aesthetic (true blacks, cyberpunk look), LCD as backup
- **Interface:** Must work with chosen MCU
- **Temperature:** -20°C to 70°C+ for Australian summer conditions (direct sunlight)

### Display Options Identified

#### LCD Option (Backup/Safe Choice)
| Display | Newhaven NHD-2.9-376960AF-ASXP |
|---------|-------------------------------|
| Active Area | 67.68mm × 26.51mm (rotated) |
| Resolution | 960 × 376 |
| Brightness | 1050 nits |
| Interface | 24-bit RGB parallel |
| Temp Range | -20°C to 70°C |
| Price | ~$25-40 |
| Verdict | Excellent sunlight readability, slightly narrower than ideal |

#### AMOLED Options (OSPTek - Primary Candidates)

| Spec | Option 2 (AM319Q262928RR) | Option 4 (ZB032K6V-T50-6DP0) |
|------|---------------------------|------------------------------|
| Active Area | 22.01 × 77.95mm | 22.01 × 77.95mm |
| Module Size | 23.81 × 81.05mm | 23.81 × 81.05mm |
| Thickness | 0.93mm | 0.63mm |
| Resolution | 262 × 928 | 262 × 928 |
| Interface | **QSPI** | MIPI |
| Temp Range | -20 to 60°C | **-20 to 70°C** |
| Brightness | ~700 nits (unconfirmed) | ~700 nits (unconfirmed) |
| ESP32-S3 Compatible | Yes (native) | No (needs bridge) |

**Key Trade-off:** Option 2 has QSPI (ESP32 compatible) but 60°C limit. Option 4 has 70°C rating but MIPI (needs bridge chip or different MCU).

#### Prototyping Display
| Display | Waveshare ESP32-S3-LCD-3.16 |
|---------|----------------------------|
| Resolution | 320 × 820 |
| Brightness | 550 nits |
| Interface | RGB565 |
| ESP32-S3 | Built-in |
| Price | $17.99 |
| Verdict | Perfect for rapid prototyping, same aspect ratio as production candidates |

### MCU Considerations

**Current Choice:** ESP32-S3
- Pros: Cheap, built-in BLE/WiFi for OTA, well-documented, Waveshare boards available
- Cons: No native MIPI-DSI support

**Alternative:** STM32F469/479
- Pros: Native MIPI-DSI, automotive-grade, excellent documentation
- Cons: No built-in wireless (need external module for OTA), different toolchain

**Recommendation:** Let the display choice drive the MCU choice. If QSPI+70°C AMOLED available, stay ESP32. If best display is MIPI-only, consider STM32.

---

## Geohot's Key Feedback on Pukk MVP

### What's Right
1. Real problem with clear market gap
2. ESP32-S3 is solid MCU choice (if display works)
3. Good scope discipline - knows what to cut
4. BOM target ($80 AUD) and pricing ($299-399) are realistic

### What Needs Attention
1. **Display sourcing is the blocker** - lock it down before starting 90-day clock
2. **Tach signal conditioning** - harder than documented, test on multiple bikes
3. **Bluetooth OTA should be MVP** - device is permanently mounted, need remote updates
4. **Wear leveling overkill** - use FRAM and delete complexity, or use LittleFS

### Critical Quote
> "Don't start your 90-day clock until you have the production display working on your dev board."

---

## Suppliers Identified

### Display Suppliers
| Supplier | Type | URL | Notes |
|----------|------|-----|-------|
| **OSPTek** | AMOLED manufacturer | osptek.com | Primary AMOLED source, Shenzhen |
| **Tailor Pixels** | AMOLED reseller | tailorpixels.com | Resells OSPTek, slightly higher price |
| **Newhaven Display** | LCD distributor | newhavendisplay.com | US-based, good support |
| **Waveshare** | Dev boards | waveshare.com | Good for prototyping |
| **Winstar** | Bar LCDs | winstar.com.tw | Largest bar display catalog |

### MCU/Dev Board Suppliers
| Item | Supplier | Price |
|------|----------|-------|
| Waveshare ESP32-S3-LCD-3.16 | Waveshare | $17.99 |
| STM32F469I-DISCO | Mouser/Digi-Key | ~$60 |
| ESP32-S3-DevKitC | Mouser/Core Electronics | ~$15 |

---

## Technical Specifications Reference

### Aspect Ratio Comparison
```
Target:           |==================| 80-90mm
                  |=====| 23-35mm

OSPTek AMOLED:    |=================| 81.05mm ✓
                  |====| 23.81mm ✓

Newhaven LCD:     |===============| 78.7mm
                  |======| 32.6mm
```

### Interface Compatibility Matrix
| Interface | ESP32-S3 | STM32F469 | Notes |
|-----------|----------|-----------|-------|
| QSPI | ✓ Native | ✓ Native | Fewer pins, moderate speed |
| RGB Parallel | ✓ Native | ✓ Native | Many pins, fast |
| MIPI-DSI | ❌ Need bridge | ✓ Native | Best for AMOLED |
| SPI | ✓ Native | ✓ Native | Slow, simple |

### Temperature Requirements
| Condition | Expected Temp | Display Requirement |
|-----------|---------------|---------------------|
| Normal riding | 30-50°C surface | 60°C OK |
| Hot day + direct sun + stopped | 60-70°C surface | 70°C needed |
| Extreme (40°C ambient, noon sun, stopped) | 70-80°C surface | 80°C ideal |

Mitigation: Light-colored case, small hood, airflow while riding.

---

## Email Templates Created

Two email templates drafted for OSPTek inquiry:
1. Comprehensive inquiry covering all models, asking about QSPI + 70°C combination
2. Questions about brightness specs and customisation options

Key questions to OSPTek:
- Is there a QSPI variant with 70°C rating?
- What is actual brightness (cd/m²)?
- Can they do custom specification?
- Sample lead time and MOQ?

---

## Deep Research Prompt

A comprehensive prompt was created for running AMOLED bar display research to either find alternatives or definitively rule out options. User indicated they would run this separately.

---

## Open Questions

1. OSPTek brightness confirmation - is it actually 700 nits?
2. Can OSPTek provide QSPI interface with 70°C temperature rating?
3. If MIPI required, is STM32 switch justified for better display?
4. What displays do premium motorcycle dashboards (Ducati, BMW) actually use?

---

## Session Outcome

Productive exploration that narrowed display options from "unknown" to three specific candidates. Clear next steps defined. MCU decision deferred pending display confirmation.

**Next session:** Review OSPTek response, finalise display selection, lock MCU choice.
