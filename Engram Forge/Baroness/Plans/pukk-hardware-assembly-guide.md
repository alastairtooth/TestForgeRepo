# Pukk MVP - Hardware Assembly Guide

## Overview

This guide covers the physical assembly and wiring required to build the Baroness Pukk motorcycle dashboard prototype. Follow these steps to prepare the hardware for the firmware.

**Skill Level:** Intermediate soldering, basic electronics
**Time Estimate:** 2-3 hours

---

## Parts List

### Included Components (From Core Electronics Order)

| Qty | Part      | Description                         | Notes                       |
| --- | --------- | ----------------------------------- | --------------------------- |
| 1   | ADA5346   | MCP23017 I2C GPIO Expander Breakout | STEMMA QT connector         |
| 1   | ADA1895   | MB85RC256V I2C FRAM Breakout (32KB) | STEMMA QT connector         |
| 2   | ADA4401   | STEMMA QT Cable 200mm               | I2C daisy-chain             |
| 1   | CE07773   | PiicoDev Cable 100mm                | I2C connection              |
| 1   | CE05092   | Resistor Pack (600pc, 30 values)    | For voltage dividers        |
| 1   | ADA753    | 0.1uF Ceramic Capacitors (10pc)     | Decoupling                  |
| 1   | COM-10926 | Schottky Diode (1N5819)             | Reverse polarity protection |

### Main Board

| Qty | Part | Description |
|-----|------|-------------|
| 1 | Waveshare ESP32-S3-LCD-3.16 | Main controller with display |

### Additional Components Needed

| Qty | Part | Description | Where to Get |
|-----|------|-------------|--------------|
| 2 | Tactile buttons | MODE and SELECT buttons | Any electronics supplier |
| 1 | JST-SH 4-pin connector | For J7 header connection | Optional, can solder direct |
| - | Hookup wire | 22-26 AWG stranded | Any electronics supplier |
| - | Heat shrink tubing | Various sizes | Any electronics supplier |
| 1 | Perfboard/protoboard | For voltage divider circuit | Optional but recommended |

---

## Tools Required

- Soldering iron (temperature controlled, ~350°C)
- Solder (lead-free recommended, 0.8mm)
- Wire strippers
- Flush cutters
- Multimeter
- Helping hands / PCB holder
- Heat gun (for heat shrink)
- Fine tweezers

---

## Wiring Diagram

```
                                    MOTORCYCLE SIGNALS (12V)
                                    ========================
                                         │
                    ┌────────────────────┼────────────────────┐
                    │                    │                    │
               Speed Sensor         Indicators            Tach Sensor
               (Hall/Reed)      (High Beam, Neutral,      (Coil/Hall)
                    │            Turns, Temp)                 │
                    │                    │                    │
                    ▼                    ▼                    ▼
            ┌───────────────────────────────────────────────────┐
            │              VOLTAGE DIVIDER BOARD                │
            │                                                   │
            │   12V ──┬── 10kΩ ──┬── 3.3kΩ ──┬── GND           │
            │         │          │           │                  │
            │         │       3.3V out       │                  │
            │         │     (to MCP23017)    │                  │
            └───────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           MCP23017 BREAKOUT                             │
│                                                                         │
│  STEMMA QT ◄──────────────────────────────────────────► STEMMA QT      │
│  (from ESP32)                                           (to FRAM)       │
│                                                                         │
│  GPA0 ◄── Speed Sensor (3.3V)                                          │
│  GPA1 ◄── Tach Sensor (3.3V)                                           │
│  GPA2 ◄── High Beam (3.3V via divider)                                 │
│  GPA3 ◄── Neutral (3.3V via divider)                                   │
│  GPA4 ◄── Left Turn (3.3V via divider)                                 │
│  GPA5 ◄── Right Turn (3.3V via divider)                                │
│  GPA6 ◄── Temp Warning (3.3V via divider)                              │
│  GPA7 ◄── (spare)                                                      │
│  GPB0 ◄── MODE Button ──┬── GND                                        │
│  GPB1 ◄── SELECT Button ┘                                              │
│  INTA ────────────────────────────────────────► GPIO44 (ESP32)         │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                              STEMMA QT
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                            FRAM BREAKOUT                                │
│                                                                         │
│  STEMMA QT ◄── (from MCP23017)                                         │
│                                                                         │
│  (No additional wiring - I2C only)                                     │
└─────────────────────────────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────────────────┐
│                     WAVESHARE ESP32-S3-LCD-3.16                         │
│                                                                         │
│  J7 Header (OUTPUT):                                                    │
│  ┌─────────────────┐                                                   │
│  │ 1  VBUS (5V)    │                                                   │
│  │ 2  GND          │───────────────────► Common Ground                 │
│  │ 3  SCL (GPIO7)  │───┐                                               │
│  │ 4  SDA (GPIO15) │───┼──► STEMMA QT to MCP23017                      │
│  │ 5  VDD (3.3V)   │───┘                                               │
│  │ 6  RXD (GPIO44) │───────────────────► MCP23017 INTA                 │
│  │ 7  TXD (GPIO43) │   (spare - debug UART)                            │
│  │ 8  GND          │                                                   │
│  └─────────────────┘                                                   │
│                                                                         │
│  J5 Header: BOOT0 (GPIO0) - Do not use for signals                     │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Step-by-Step Assembly

### Step 1: Prepare the I2C Bus Connection

The ESP32 board exposes I2C on the J7 header. You need to connect this to the STEMMA QT connectors on the MCP23017 and FRAM.

**Option A: Use STEMMA QT adapter (cleanest)**
1. Obtain a JST-SH to STEMMA QT adapter cable
2. Connect to J7 pins 2-5 (GND, SCL, SDA, VDD)

**Option B: Solder direct wires**
1. Cut one end of a STEMMA QT cable
2. Strip and tin the wires
3. Solder to J7 header:

| STEMMA QT Wire | J7 Pin | Function |
|----------------|--------|----------|
| Black | Pin 2 | GND |
| Red | Pin 5 | VDD (3.3V) |
| Blue | Pin 4 | SDA (GPIO15) |
| Yellow | Pin 3 | SCL (GPIO7) |

**Verification:**
- [ ] Continuity test: Each wire to correct pin
- [ ] No shorts between adjacent pins

---

### Step 2: Daisy-Chain the I2C Devices

Connect the I2C devices in series using STEMMA QT cables:

```
ESP32 J7 ──► MCP23017 (IN) ──► MCP23017 (OUT) ──► FRAM (IN)
```

1. Connect the cable from Step 1 to MCP23017 STEMMA QT IN port
2. Use a 200mm STEMMA QT cable from MCP23017 OUT to FRAM IN

**Verification:**
- [ ] All connections secure (gentle tug test)
- [ ] No crossed wires

---

### Step 3: Connect MCP23017 Interrupt Line

The MCP23017 INTA pin must connect to GPIO44 on the ESP32 for pulse counting.

1. Locate the INTA pin on the MCP23017 breakout (check pinout diagram)
2. Solder a wire to INTA
3. Connect the other end to J7 Pin 6 (RXD/GPIO44)

**Verification:**
- [ ] Continuity: MCP23017 INTA to J7 Pin 6
- [ ] No short to adjacent pins

---

### Step 4: Build Voltage Divider Board

Motorcycle signals are 12V. The MCP23017 inputs are 3.3V max. You need voltage dividers.

**Calculation:**
```
V_out = V_in × (R2 / (R1 + R2))
3.3V = 12V × (R2 / (R1 + R2))

Using R1 = 10kΩ, R2 = 3.3kΩ:
V_out = 12V × (3.3 / 13.3) = 2.98V ✓ (safe margin)

Using R1 = 10kΩ, R2 = 4.7kΩ:
V_out = 12V × (4.7 / 14.7) = 3.84V ✗ (too high!)
```

**Recommended values:** R1 = 10kΩ, R2 = 3.3kΩ

**Build 7 identical dividers** (one for each indicator + speed + tach):

```
12V Input ────┬──── 10kΩ ────┬──── 3.3kΩ ────┬──── GND
              │              │               │
              │         Output (3.3V)        │
              │         to MCP23017          │
              │              │               │
            0.1uF          0.1uF           0.1uF
        (optional)     (filtering)      (optional)
              │              │               │
              └──────────────┴───────────────┘
                             │
                            GND
```

**Assembly on perfboard:**
1. Layout 7 divider circuits in a row
2. Create common GND rail
3. Add 0.1uF capacitor on each output (noise filtering)
4. Label each output (SPEED, TACH, HB, NEUT, L, R, TEMP)

**Verification:**
- [ ] Apply 12V to each input, measure output = 2.9-3.1V
- [ ] No shorts between channels
- [ ] All GNDs connected

---

### Step 5: Wire Voltage Divider Outputs to MCP23017

Connect each voltage divider output to the corresponding MCP23017 pin:

| Divider Output | MCP23017 Pin | Wire Colour (suggested) |
|----------------|--------------|-------------------------|
| Speed Sensor | GPA0 | White |
| Tach Sensor | GPA1 | Grey |
| High Beam | GPA2 | Blue |
| Neutral | GPA3 | Green |
| Left Turn | GPA4 | Yellow |
| Right Turn | GPA5 | Orange |
| Temp Warning | GPA6 | Red |

**Important:** Also connect the voltage divider board GND to the MCP23017 GND.

**Verification:**
- [ ] Continuity: Each divider output to correct MCP pin
- [ ] Common GND connected

---

### Step 6: Wire the Buttons

The MODE and SELECT buttons connect to MCP23017 Port B with internal pull-ups.

**Wiring (active low):**
```
Button ──┬── GPB0/GPB1 (MCP23017)
         │
        GND
```

1. Connect MODE button between GPB0 and GND
2. Connect SELECT button between GPB1 and GND
3. Internal pull-ups will be enabled in software

**Verification:**
- [ ] Button press shows continuity to GND
- [ ] Button release shows no continuity

---

### Step 7: Add Reverse Polarity Protection (Optional but Recommended)

Add a Schottky diode on the 12V power input to protect against reverse polarity:

```
12V Motorcycle ──►|── Schottky (1N5819) ──►|── To voltage divider board
                  │
                 GND
```

The 1N5819 has ~0.3V forward drop, so your divider will see ~11.7V instead of 12V. This is fine - the divider output will be ~2.9V.

---

### Step 8: Final Assembly

**Mounting suggestions:**
1. Mount MCP23017 and FRAM breakouts on a small enclosure or use standoffs
2. Keep I2C cables short (<30cm total) for reliability
3. Route 12V wires separately from I2C/signal wires
4. Use strain relief on all connections

**Enclosure considerations:**
- Allow access to ESP32 USB port for programming
- Ensure display is visible and protected
- Weatherproofing for motorcycle use (future consideration)

---

## Connection Summary Table

| Signal | Source | Via | MCP23017 Pin | ESP32 GPIO |
|--------|--------|-----|--------------|------------|
| Speed Pulse | Hall sensor | Divider | GPA0 | - |
| Tach Pulse | Coil/Hall | Divider | GPA1 | - |
| High Beam | 12V switched | Divider | GPA2 | - |
| Neutral | 12V switched | Divider | GPA3 | - |
| Left Turn | 12V switched | Divider | GPA4 | - |
| Right Turn | 12V switched | Divider | GPA5 | - |
| Temp Warning | 12V switched | Divider | GPA6 | - |
| MODE Button | Button | Direct | GPB0 | - |
| SELECT Button | Button | Direct | GPB1 | - |
| MCP Interrupt | MCP23017 INTA | Wire | - | GPIO44 |
| I2C SDA | - | STEMMA QT | - | GPIO15 |
| I2C SCL | - | STEMMA QT | - | GPIO7 |

---

## I2C Address Map

After assembly, these devices should be detected on the I2C bus:

| Address | Device | Status |
|---------|--------|--------|
| 0x20 | MCP23017 IO Expander | External (your wiring) |
| 0x50 | MB85RC256V FRAM | External (your wiring) |
| 0x51 | PCF85063 RTC | Onboard (pre-installed) |
| 0x6B | QMI8658 IMU | Onboard (unused) |

---

## Verification Checklist

### Before Powering On

- [ ] Visual inspection: No solder bridges, cold joints, or loose wires
- [ ] Continuity: I2C SDA line end-to-end
- [ ] Continuity: I2C SCL line end-to-end
- [ ] Continuity: GND rail connected to all devices
- [ ] No shorts: 3.3V to GND
- [ ] No shorts: Between adjacent I2C lines
- [ ] Voltage dividers: Outputs measured with 12V input

### Power-On Test (Without Firmware)

1. Connect ESP32 via USB
2. Open serial monitor (115200 baud)
3. Check for boot messages
4. Display should show (may be blank or show test pattern)

### I2C Scan Test

Flash a simple I2C scanner sketch to verify all devices are detected:

```
Expected output:
  Found device at 0x20: MCP23017
  Found device at 0x50: FRAM
  Found device at 0x51: PCF85063 RTC
  Found device at 0x6B: QMI8658 IMU
```

If any device is missing:
- Check STEMMA QT connections
- Verify 3.3V power to each board
- Check for solder issues on breakout headers

### Button Test

1. Run firmware with debug output
2. Press MODE button - should register
3. Press SELECT button - should register

### Voltage Divider Test

1. Apply 12V to each divider input (one at a time)
2. Monitor MCP23017 register value in firmware
3. Corresponding bit should go HIGH

---

## Troubleshooting

| Problem | Possible Cause | Solution |
|---------|----------------|----------|
| No I2C devices found | Bad connection | Check STEMMA QT cables, reseat |
| Missing one device | Address conflict or bad solder | Check address jumpers, reflow joints |
| Spurious readings | Noise on signal lines | Add 0.1uF caps, shorter wires |
| Button always pressed | Wiring reversed | Check button is between GPB and GND |
| 12V signal not detected | Divider values wrong | Verify resistor values with multimeter |
| ESP32 not booting | Short circuit | Disconnect external board, test ESP32 alone |

---

## Next Steps

After hardware assembly is complete and verified:

1. Flash the Pukk MVP firmware
2. Run the I2C device scan
3. Test each input channel
4. Calibrate speed/tach sensors
5. Configure settings via menu

Refer to `PukkExecutionPlan.md` for firmware implementation details.
