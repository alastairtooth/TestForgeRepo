# Baroness Pukk - Display Sourcing Action Items

**Created:** 2026-01-13
**Status:** Active
**Priority:** High - blocks 90-day prototype timeline

---

## Immediate Actions (This Week)

### Orders to Place

- [ ] **Order Waveshare ESP32-S3-LCD-3.16** - $17.99
  - Purpose: Rapid prototyping
  - URL: https://www.waveshare.com/product/esp32-s3-lcd-3.16.htm
  - Priority: TODAY

- [ ] **Order Newhaven NHD-2.9-376960AF-ASXP sample** - ~$30
  - Purpose: LCD production candidate validation
  - URL: https://newhavendisplay.com/2-9-bar-type-tft-376x960px-ips-display/
  - Priority: TODAY

- [ ] **Order OSPTek AMOLED samples** (pending email response)
  - Option 2: AM319Q262928RR (QSPI) - ~$30
  - Option 4: ZB032K6V-T50-6DP0 (70°C) - ~$30
  - URL: https://www.osptek.com/products/2/5/516 and /225
  - Priority: After email response

- [ ] **Order STM32F469I-DISCO board** - ~$60
  - Purpose: Hedge bet, MIPI-DSI prototyping
  - Source: Mouser or Digi-Key
  - Priority: This week (optional but recommended)

### Communications

- [ ] **Send email to OSPTek**
  - Combined inquiry for all models
  - Key questions:
    - Brightness specification (cd/m²)?
    - QSPI variant with 70°C rating available?
    - Extended temperature on AM319Q262928RR?
    - Sample pricing and lead time?
    - MOQ for production?
  - Template: See conversation transcript
  - Priority: TODAY

- [ ] **Run AMOLED deep research prompt**
  - Purpose: Exhaustively confirm no better options exist
  - Tool: Claude/Gemini Deep Research
  - Prompt: See conversation transcript
  - Priority: This week
  - Status: User indicated in progress

---

## Short-Term Actions (Next 2 Weeks)

### Display Validation

- [ ] **Test Waveshare indoors**
  - Get pixels on screen
  - Validate UI layout at 2.56:1 aspect ratio
  - Test button navigation flow
  - Benchmark frame rate

- [ ] **Test Newhaven outdoors**
  - Wire to ESP32-S3 devkit (needs 24-bit RGB, many wires)
  - Sunlight readability test
  - Compare to Waveshare

- [ ] **Test OSPTek AMOLED outdoors** (when samples arrive)
  - Compare brightness to Newhaven
  - Validate aesthetic (true blacks)
  - Assess sunlight readability with/without hood

- [ ] **Document display comparison**
  - Side-by-side photos in various lighting
  - Quantitative brightness comparison if possible
  - Recommendation for production

### MCU Decision

- [ ] **Evaluate MCU based on display choice**
  - If QSPI AMOLED works: Stay ESP32-S3
  - If MIPI required: Consider STM32F469
  - Document decision rationale

- [ ] **If STM32 chosen: Prototype on STM32F469I-DISCO**
  - Get basic display working
  - Assess toolchain complexity
  - Estimate porting effort

---

## Medium-Term Actions (Before 90-Day Clock Starts)

### Display Lock-Down

- [ ] **Select production display**
  - Confirm supplier
  - Lock specifications
  - Understand lead times
  - Get production pricing at 500/1000/5000 qty

- [ ] **Order production display samples** (10-20 units)
  - For prototype builds
  - For reliability testing

### Hardware Design Input

- [ ] **Confirm display dimensions for case design**
  - Active area
  - Module outline
  - Mounting requirements
  - Connector position

- [ ] **Confirm interface for PCB design**
  - Pin count and assignment
  - Connector type
  - Signal routing requirements

- [ ] **Document thermal considerations**
  - Case color recommendation
  - Hood/visor requirement
  - Thermal pad to case?

---

## Decisions Pending

| Decision | Blocker | Expected Resolution |
|----------|---------|---------------------|
| AMOLED vs LCD | OSPTek response, sample testing | 2 weeks |
| ESP32-S3 vs STM32 | Display interface requirement | 2 weeks |
| Hood/visor required? | AMOLED brightness validation | 2 weeks |
| Final display model | All testing complete | 3 weeks |

---

## Reference Links

### Display Products
- Waveshare 3.16": https://www.waveshare.com/product/esp32-s3-lcd-3.16.htm
- Newhaven 2.9": https://newhavendisplay.com/2-9-bar-type-tft-376x960px-ips-display/
- OSPTek QSPI (Option 2): https://www.osptek.com/products/2/5/516
- OSPTek 70°C (Option 4): https://www.osptek.com/products/2/5/225
- OSPTek MIPI thick (Option 1): https://www.osptek.com/products/2/5/528
- OSPTek MIPI thin (Option 3): https://www.osptek.com/products/2/5/517

### Dev Boards
- STM32F469I-DISCO: Search Mouser/Digi-Key
- ESP32-S3-DevKitC: Core Electronics (AU) or Mouser

### Documentation
- Conversation transcript: `2026-01-13_display-sourcing-with-geohot.md`
- MVP Requirements: `Pukk-MVP/00-MVP-overview.md` through `06-prototype-roadmap.md`

---

## Success Criteria

Display sourcing is complete when:
- [ ] Production display selected and validated outdoors
- [ ] Supplier confirmed with acceptable MOQ and lead time
- [ ] MCU decision locked based on interface requirements
- [ ] Case designer has final dimensions
- [ ] 90-day prototype clock can start

---

## Notes

- Do NOT start 90-day clock until display is locked down
- Brightness is critical - validate in real sunlight, not just specs
- Temperature rating matters for Australian market
- Aesthetic (AMOLED blacks) is a differentiator but not at cost of sunlight readability
