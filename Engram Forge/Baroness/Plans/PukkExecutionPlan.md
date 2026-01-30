# Pukk MVP - Detailed Execution Plan

## Overview

This execution plan provides step-by-step instructions to build the Baroness Pukk motorcycle dashboard firmware from an empty directory to a flashable binary. Each task is designed to be executed autonomously by Claude Code.

**Target Hardware:** Waveshare ESP32-S3-LCD-3.16
**Display:** ST7701S 820×320 RGB565 (landscape)
**Build System:** ESP-IDF v5.5+
**Graphics:** LVGL 8.3.11 (SquareLine Studio compatible)
**UI Design:** SquareLine Studio 1.6.0 (user-provided assets)

---

## Hardware Architecture (Schematic-Verified)

### GPIO Allocation from Waveshare Schematic

The RGB display interface consumes most ESP32-S3 GPIOs. Based on the official schematic:

**Display (ST7701S RGB - ALL CONSUMED):**
| GPIO | Function |
|------|----------|
| GPIO1 | LCD_SDA, SD_CLK |
| GPIO2 | LCD_CLK, SD_MOSI |
| GPIO3 | R2 |
| GPIO5 | B1 |
| GPIO6 | BL_PWM (Backlight) |
| GPIO8 | R3 |
| GPIO9 | G5 |
| GPIO10 | G4 |
| GPIO11 | G3 |
| GPIO12 | G2 |
| GPIO13 | G1 |
| GPIO14 | G0 |
| GPIO16 | LCD_RST |
| GPIO17 | R0 |
| GPIO18 | R4 |
| GPIO21 | B0 |
| GPIO38 | HSYNC |
| GPIO39 | VSYNC |
| GPIO40 | DE |
| GPIO41 | PCLK |
| GPIO45 | B2 |
| GPIO46 | R1 |
| GPIO47 | B4 |
| GPIO48 | B3 |

**Onboard Peripherals (CONSUMED):**
| GPIO | Function |
|------|----------|
| GPIO4 | BAT_ADC (onboard Li-Po monitoring) |
| GPIO7 | I2C SCL (shared: RTC, IMU) |
| GPIO15 | I2C SDA (shared: RTC, IMU) |
| GPIO42 | SD_MISO |

**Available on J7 Header:**
| Pin | GPIO | Function |
|-----|------|----------|
| 3 | GPIO7 | I2C SCL (exposed) |
| 4 | GPIO15 | I2C SDA (exposed) |
| 6 | GPIO44 | RXD (repurposable) |
| 7 | GPIO43 | TXD (repurposable) |

**Available on J5 Header:**
| Pin | GPIO | Function |
|-----|------|----------|
| 1 | GPIO0 | BOOT0 (risky for runtime) |

### Architecture Decision: MCP23017 for ALL Inputs

Given only 2-3 truly free GPIOs (GPIO43, GPIO44, GPIO0-risky), we use the MCP23017 I2C IO Expander for ALL motorcycle inputs including speed and tachometer sensors via software pulse counting.

**Rationale:**
- Speed sensor: ~280 Hz max (100 km/h, 20 pulses/rev, 2m wheel) - within MCP23017 capability
- Tach sensor: ~200 Hz max (12000 RPM, 1 pulse/rev) - within MCP23017 capability
- MCP23017 interrupt-on-change provides efficient edge detection
- Frees native GPIOs for critical functions

### External Hardware Required

| Component | Part Number | I2C Address | Purpose |
|-----------|-------------|-------------|---------|
| IO Expander | MCP23017 | 0x20 | All motorcycle inputs |
| FRAM | MB85RC256V | 0x50 | Odometer storage (unlimited writes) |
| Resistors | 1/4W 1% | - | 12V→3.3V voltage dividers |
| Capacitors | 0.1uF ceramic | - | Decoupling |
| Schottky Diode | 1N5819 | - | Reverse polarity protection |

### I2C Bus Architecture

```
ESP32-S3 I2C (GPIO7 SCL, GPIO15 SDA)
    ├── PCF85063 RTC (onboard) ──────── 0x51
    ├── QMI8658 IMU (onboard) ─────────── 0x6B (unused)
    ├── MCP23017 IO Expander ─────────── 0x20 (external)
    └── MB85RC256V FRAM ───────────────── 0x50 (external)
```

### MCP23017 Pin Assignment

| MCP Pin | Function | Input Type | Notes |
|---------|----------|------------|-------|
| GPA0 | Speed Sensor | Pulse (rising edge) | Software counting via INTA |
| GPA1 | Tach Sensor | Pulse (rising edge) | Software counting via INTA |
| GPA2 | High Beam | 12V switched | Voltage divider to 3.3V |
| GPA3 | Neutral | 12V switched | Voltage divider to 3.3V |
| GPA4 | Left Turn | 12V switched | Voltage divider to 3.3V |
| GPA5 | Right Turn | 12V switched | Voltage divider to 3.3V |
| GPA6 | Temp Warning | 12V switched | Voltage divider to 3.3V |
| GPA7 | Spare | - | Future expansion |
| GPB0 | MODE Button | Active low | Internal pull-up enabled |
| GPB1 | SELECT Button | Active low | Internal pull-up enabled |
| GPB2-7 | Spare | - | Future expansion |

### ESP32 Native GPIO Usage

| GPIO | Function | Notes |
|------|----------|-------|
| GPIO44 | MCP23017 INTA | Interrupt line for pulse counting |
| GPIO43 | Debug UART TX | Optional, can repurpose if needed |
| GPIO0 | BOOT0 | Available but avoid runtime use |

### Voltage Sensing

**Note:** External voltage sensing (12V motorcycle battery) is NOT available in MVP.
- GPIO4 (BAT_ADC) is hardwired to onboard Li-Po battery circuit
- No other ADC-capable GPIOs are free
- Future: Add I2C ADC (ADS1015) for voltage monitoring

---

## Prerequisites

Before starting, ensure:
1. ESP-IDF v5.5+ is installed and `idf.py` is in PATH
2. User has provided SquareLine Studio exported UI assets in `PukkUI/` directory
3. Target directory for project creation is specified
4. External hardware connected: MCP23017, FRAM (via I2C STEMMA QT cables)

---

## Phase 1: Environment & Project Setup

---

### T001: Create Project Directory Structure

- **Description:** Create the ESP-IDF project directory hierarchy
- **Input:** Empty target directory path (e.g., `~/baroness-pukk/`)
- **Output:**
  - `baroness-pukk/`
  - `baroness-pukk/main/`
  - `baroness-pukk/main/config/`
  - `baroness-pukk/main/hal/`
  - `baroness-pukk/main/sensors/`
  - `baroness-pukk/main/state/`
  - `baroness-pukk/main/tasks/`
  - `baroness-pukk/main/app/`
  - `baroness-pukk/main/ui/`
  - `baroness-pukk/components/`
- **Commands:**
```bash
mkdir -p baroness-pukk/{main/{config,hal,sensors,state,tasks,app,ui},components}
cd baroness-pukk
```
- **Validation:** All directories exist (`ls -la baroness-pukk/main/`)
- **Blockers:** None

---

### T002: Create Root CMakeLists.txt

- **Description:** Create the top-level CMake configuration for ESP-IDF
- **Input:** None
- **Output:** `baroness-pukk/CMakeLists.txt`
- **Commands:** None (file creation)
- **Validation:** File exists and contains `project(baroness-pukk)`
- **Blockers:** T001

**File Content:**
```cmake
cmake_minimum_required(VERSION 3.16)

set(EXTRA_COMPONENT_DIRS
    ${CMAKE_CURRENT_SOURCE_DIR}/components
)

include($ENV{IDF_PATH}/tools/cmake/project.cmake)

project(baroness-pukk)
```

---

### T003: Create Partition Table

- **Description:** Define flash partition layout with OTA support
- **Input:** None
- **Output:** `baroness-pukk/partitions.csv`
- **Commands:** None (file creation)
- **Validation:** File exists with valid CSV format
- **Blockers:** T001

**File Content:**
```csv
# Name,   Type, SubType, Offset,   Size,     Flags
nvs,      data, nvs,     0x9000,   0x6000,
phy_init, data, phy,     0xf000,   0x1000,
factory,  app,  factory, 0x10000,  0x1E0000,
ota_0,    app,  ota_0,   0x1F0000, 0x1E0000,
ota_1,    app,  ota_1,   0x3D0000, 0x1E0000,
storage,  data, spiffs,  0x5C0000, 0x40000,
```

---

### T004: Create sdkconfig.defaults

- **Description:** Configure ESP-IDF build options for ESP32-S3 with PSRAM and RGB LCD
- **Input:** None
- **Output:** `baroness-pukk/sdkconfig.defaults`
- **Commands:** None (file creation)
- **Validation:** File exists with all required CONFIG_ entries
- **Blockers:** T001

**File Content:**
```ini
# Target Configuration
CONFIG_IDF_TARGET="esp32s3"

# Flash Configuration (16MB)
CONFIG_ESPTOOLPY_FLASHSIZE_16MB=y
CONFIG_ESPTOOLPY_FLASHMODE_QIO=y
CONFIG_ESPTOOLPY_FLASHFREQ_80M=y

# Partition Table
CONFIG_PARTITION_TABLE_CUSTOM=y
CONFIG_PARTITION_TABLE_CUSTOM_FILENAME="partitions.csv"

# PSRAM Configuration (8MB Octal)
CONFIG_SPIRAM=y
CONFIG_SPIRAM_MODE_OCT=y
CONFIG_SPIRAM_SPEED_80M=y
CONFIG_SPIRAM_BOOT_INIT=y
CONFIG_SPIRAM_USE_MALLOC=y
CONFIG_SPIRAM_MALLOC_ALWAYSINTERNAL=4096
CONFIG_SPIRAM_MALLOC_RESERVE_INTERNAL=32768

# FreeRTOS Configuration
CONFIG_FREERTOS_HZ=1000
CONFIG_FREERTOS_TIMER_TASK_STACK_DEPTH=3072

# LCD RGB Panel
CONFIG_LCD_RGB_ISR_IRAM_SAFE=y

# I2C Configuration
CONFIG_I2C_ISR_IRAM_SAFE=y

# Log Level (reduce for production)
CONFIG_LOG_DEFAULT_LEVEL_INFO=y
CONFIG_LOG_MAXIMUM_LEVEL_DEBUG=y

# Compiler Optimization
CONFIG_COMPILER_OPTIMIZATION_PERF=y

# Watchdog
CONFIG_ESP_TASK_WDT_TIMEOUT_S=10
```

---

### T005: Create Main CMakeLists.txt

- **Description:** Configure main component with all source files
- **Input:** None
- **Output:** `baroness-pukk/main/CMakeLists.txt`
- **Commands:** None (file creation)
- **Validation:** File exists with SRCS and INCLUDE_DIRS
- **Blockers:** T001

**File Content:**
```cmake
file(GLOB_RECURSE SOURCES
    "*.cpp"
    "*.c"
    "hal/*.cpp"
    "sensors/*.cpp"
    "state/*.cpp"
    "tasks/*.cpp"
    "app/*.cpp"
    "ui/*.c"
)

idf_component_register(
    SRCS ${SOURCES}
    INCLUDE_DIRS
        "."
        "config"
        "hal"
        "sensors"
        "state"
        "tasks"
        "app"
        "ui"
    REQUIRES
        driver
        esp_lcd
        esp_timer
        freertos
        nvs_flash
        esp_psram
        esp_adc
    PRIV_REQUIRES
        lvgl
)

# LVGL configuration
target_compile_definitions(${COMPONENT_LIB} PUBLIC LV_CONF_INCLUDE_SIMPLE=1)
```

---

### T006: Create idf_component.yml for Dependencies

- **Description:** Declare ESP Component Registry dependencies
- **Input:** None
- **Output:** `baroness-pukk/main/idf_component.yml`
- **Commands:** None (file creation)
- **Validation:** File exists with valid YAML
- **Blockers:** T001

**File Content:**
```yaml
dependencies:
  lvgl/lvgl: "~8.3.11"              # Match SquareLine Studio 1.6.0 export version
  espressif/esp_lcd_st7701: "^1.0"  # ST7701S RGB display driver
  idf:
    version: ">=5.3"
```

---

### T007: Create board_config.h

- **Description:** Define all hardware pin mappings and constants
- **Input:** GPIO allocation from development plan
- **Output:** `baroness-pukk/main/config/board_config.h`
- **Commands:** None (file creation)
- **Validation:** File compiles without errors
- **Blockers:** T001

**File Content:**
```c
#ifndef BOARD_CONFIG_H
#define BOARD_CONFIG_H

#include "driver/gpio.h"
#include "driver/i2c.h"

#ifdef __cplusplus
extern "C" {
#endif

// =============================================================================
// Display Configuration - ST7701S RGB Interface
// =============================================================================
#define LCD_H_RES               820     // Landscape width (rotated from 320)
#define LCD_V_RES               320     // Landscape height (rotated from 820)
#define LCD_COLOR_DEPTH         16      // RGB565
#define LCD_PIXEL_CLOCK_HZ      (16 * 1000 * 1000)  // 16MHz pixel clock

// RGB Timing (typical for ST7701S)
#define LCD_HSYNC_BACK_PORCH    40
#define LCD_HSYNC_FRONT_PORCH   40
#define LCD_HSYNC_PULSE_WIDTH   8
#define LCD_VSYNC_BACK_PORCH    18
#define LCD_VSYNC_FRONT_PORCH   4
#define LCD_VSYNC_PULSE_WIDTH   4

// Display Rotation
#define LCD_SWAP_XY             true
#define LCD_MIRROR_X            false
#define LCD_MIRROR_Y            true

// =============================================================================
// I2C Bus Configuration (Shared)
// =============================================================================
#define I2C_MASTER_NUM          I2C_NUM_0
#define I2C_MASTER_SDA          GPIO_NUM_15
#define I2C_MASTER_SCL          GPIO_NUM_7
#define I2C_MASTER_FREQ_HZ      400000
#define I2C_MASTER_TIMEOUT_MS   100

// =============================================================================
// I2C Device Addresses
// =============================================================================
#define I2C_ADDR_RTC_PCF85063   0x51    // Onboard RTC
#define I2C_ADDR_MCP23017       0x20    // IO Expander (external)
#define I2C_ADDR_FRAM           0x50    // MB85RC256V FRAM (external)
#define I2C_ADDR_IMU_QMI8658    0x6B    // Onboard IMU (unused)

// =============================================================================
// Native GPIO - MCP23017 Interrupt Line
// =============================================================================
#define PIN_MCP_INTA            GPIO_NUM_44     // MCP23017 INTA for pulse counting

// =============================================================================
// MCP23017 IO Expander Pin Mapping
// =============================================================================
// Port A (GPA0-GPA7) - Sensor and Indicator Inputs
#define MCP_PIN_SPEED_SENSOR    0   // GPA0 - Speed sensor pulse input
#define MCP_PIN_TACH_SENSOR     1   // GPA1 - Tachometer pulse input
#define MCP_PIN_HIGH_BEAM       2   // GPA2 - High beam indicator (12V via divider)
#define MCP_PIN_NEUTRAL         3   // GPA3 - Neutral indicator (12V via divider)
#define MCP_PIN_LEFT_TURN       4   // GPA4 - Left turn signal (12V via divider)
#define MCP_PIN_RIGHT_TURN      5   // GPA5 - Right turn signal (12V via divider)
#define MCP_PIN_TEMP_WARNING    6   // GPA6 - Temperature warning (12V via divider)
// GPA7 reserved for future use

// Port B (GPB0-GPB7) - Button Inputs
#define MCP_PIN_BTN_MODE        8   // GPB0 - MODE button (active low, internal pull-up)
#define MCP_PIN_BTN_SELECT      9   // GPB1 - SELECT button (active low, internal pull-up)
// GPB2-GPB7 reserved for future use

// =============================================================================
// Voltage Sensing (NOT AVAILABLE IN MVP)
// =============================================================================
// Note: GPIO4 (BAT_ADC) is hardwired to onboard Li-Po battery circuit
// External voltage monitoring requires additional I2C ADC (future enhancement)
#define FEATURE_VOLTAGE_SENSE   0   // Disabled - no ADC available

// =============================================================================
// Button Timing
// =============================================================================
#define BTN_DEBOUNCE_MS         20      // Debounce time
#define BTN_SHORT_PRESS_MAX_MS  500     // Max duration for short press
#define BTN_LONG_PRESS_MS       2000    // Duration for long press detection
#define BTN_VERY_LONG_PRESS_MS  5000    // Duration for factory reset (both buttons)

// Button Event Types
typedef enum {
    BTN_EVENT_NONE,
    BTN_EVENT_SHORT_PRESS,
    BTN_EVENT_LONG_PRESS,
    BTN_EVENT_VERY_LONG_PRESS
} btn_event_t;

// =============================================================================
// Sensor Configuration Defaults
// =============================================================================
#define DEFAULT_WHEEL_CIRCUMFERENCE_MM  2000    // ~26" wheel
#define DEFAULT_PULSES_PER_REV          1       // Single magnet
#define DEFAULT_ENGINE_CYLINDERS        4       // 4-cylinder
#define DEFAULT_ENGINE_STROKES          4       // 4-stroke
#define DEFAULT_TACH_MAX_RPM            12000
#define DEFAULT_REDLINE_RPM             10000

// =============================================================================
// Update Rates
// =============================================================================
#define SPEED_UPDATE_HZ         4       // Speed display refresh
#define TACH_UPDATE_HZ          10      // Tachometer refresh
#define INPUT_POLL_HZ           100     // MCP23017 polling (10ms)
#define DISPLAY_FPS             30      // LVGL render rate

// =============================================================================
// Persistence Configuration
// =============================================================================
#define ODO_WRITE_INTERVAL_KM   1       // Write odometer every 1 km
#define ODO_WRITE_INTERVAL_SEC  60      // Or every 60 seconds if changed
#define FRAM_ODO_SLOTS          8       // Number of wear-leveling slots
#define FRAM_ODO_SLOT_SIZE      5       // 4 bytes value + 1 byte CRC

#ifdef __cplusplus
}
#endif

#endif // BOARD_CONFIG_H
```

---

### T008: Create app_config.h

- **Description:** Application-level configuration and feature flags
- **Input:** None
- **Output:** `baroness-pukk/main/config/app_config.h`
- **Commands:** None (file creation)
- **Validation:** File compiles without errors
- **Blockers:** T001

**File Content:**
```c
#ifndef APP_CONFIG_H
#define APP_CONFIG_H

#ifdef __cplusplus
extern "C" {
#endif

// =============================================================================
// Application Version
// =============================================================================
#define APP_VERSION_MAJOR       0
#define APP_VERSION_MINOR       1
#define APP_VERSION_PATCH       0
#define APP_VERSION_STRING      "0.1.0"

// =============================================================================
// Feature Flags
// =============================================================================
#define FEATURE_VOLTMETER       0       // Enable battery voltage display
#define FEATURE_DATA_LOGGING    0       // Enable telemetry logging
#define FEATURE_OTA_UPDATE      0       // Enable OTA updates (future)

// =============================================================================
// Debug Flags
// =============================================================================
#define DEBUG_SENSOR_VALUES     1       // Log sensor readings
#define DEBUG_I2C_SCAN          1       // Scan I2C bus on startup
#define DEBUG_MOCK_SENSORS      0       // Use simulated sensor data

// =============================================================================
// Display Configuration
// =============================================================================
#define BOOT_SCREEN_DURATION_MS 500     // Splash screen duration
#define SCREEN_TRANSITION_MS    200     // Animation duration

// =============================================================================
// Theme Indices
// =============================================================================
#define THEME_NEON_MINT         0
#define THEME_AMBER_CLASSIC     1
#define THEME_ICE_WHITE         2
#define THEME_HOT_PINK          3
#define THEME_TOXIC_GREEN       4
#define THEME_COUNT             5

// =============================================================================
// Task Stack Sizes
// =============================================================================
#define TASK_STACK_DISPLAY      8192
#define TASK_STACK_SENSORS      4096
#define TASK_STACK_INPUT        2048
#define TASK_STACK_PERSISTENCE  4096

// =============================================================================
// Task Priorities (0-24, higher = more priority)
// =============================================================================
#define TASK_PRIORITY_DISPLAY       5
#define TASK_PRIORITY_SENSORS       6
#define TASK_PRIORITY_INPUT         7
#define TASK_PRIORITY_PERSISTENCE   3

#ifdef __cplusplus
}
#endif

#endif // APP_CONFIG_H
```

---

### T009: Create lv_conf.h

- **Description:** LVGL library configuration for RGB565 820x320 display
- **Input:** Display specs from development plan
- **Output:** `baroness-pukk/main/config/lv_conf.h`
- **Commands:** None (file creation)
- **Validation:** File exists with LV_CONF_H defined
- **Blockers:** T001

**File Content:**
```c
#ifndef LV_CONF_H
#define LV_CONF_H

#include <stdint.h>

// =============================================================================
// Color Settings
// =============================================================================
#define LV_COLOR_DEPTH          16      // RGB565
#define LV_COLOR_16_SWAP        0       // No byte swap for ST7701S

// =============================================================================
// Memory Settings
// =============================================================================
#define LV_MEM_CUSTOM           1       // Use ESP-IDF malloc
#if LV_MEM_CUSTOM
    #define LV_MEM_CUSTOM_INCLUDE   <stdlib.h>
    #define LV_MEM_CUSTOM_ALLOC     malloc
    #define LV_MEM_CUSTOM_FREE      free
    #define LV_MEM_CUSTOM_REALLOC   realloc
#endif

// Use PSRAM for large buffers
#define LV_MEM_ADR              0
#define LV_MEM_SIZE             (128 * 1024)    // 128KB internal heap

// =============================================================================
// Display Settings
// =============================================================================
#define LV_HOR_RES_MAX          820
#define LV_VER_RES_MAX          320
#define LV_DPI_DEF              96

// Double buffering with PSRAM
#define LV_DISP_DEF_REFR_PERIOD 33      // ~30 FPS
#define LV_INDEV_DEF_READ_PERIOD 30

// =============================================================================
// Feature Configuration
// =============================================================================
#define LV_USE_LOG              1
#if LV_USE_LOG
    #define LV_LOG_LEVEL        LV_LOG_LEVEL_WARN
    #define LV_LOG_PRINTF       1
#endif

// Drawing
#define LV_DRAW_COMPLEX         1
#define LV_SHADOW_CACHE_SIZE    0
#define LV_CIRCLE_CACHE_SIZE    4

// GPU (disabled - using CPU rendering)
#define LV_USE_GPU_STM32_DMA2D  0
#define LV_USE_GPU_SDL          0

// =============================================================================
// Widget Configuration
// =============================================================================
#define LV_USE_ARC              1
#define LV_USE_BAR              1
#define LV_USE_BTN              1
#define LV_USE_BTNMATRIX        1
#define LV_USE_CANVAS           0       // Disabled to save memory
#define LV_USE_CHECKBOX         1
#define LV_USE_DROPDOWN         1
#define LV_USE_IMG              1
#define LV_USE_LABEL            1
#define LV_USE_LINE             1
#define LV_USE_ROLLER           1
#define LV_USE_SLIDER           1
#define LV_USE_SWITCH           1
#define LV_USE_TABLE            0
#define LV_USE_TEXTAREA         0

// =============================================================================
// Font Configuration
// =============================================================================
#define LV_FONT_MONTSERRAT_8    0
#define LV_FONT_MONTSERRAT_10   0
#define LV_FONT_MONTSERRAT_12   1
#define LV_FONT_MONTSERRAT_14   1
#define LV_FONT_MONTSERRAT_16   1
#define LV_FONT_MONTSERRAT_18   0
#define LV_FONT_MONTSERRAT_20   1
#define LV_FONT_MONTSERRAT_22   0
#define LV_FONT_MONTSERRAT_24   1
#define LV_FONT_MONTSERRAT_26   0
#define LV_FONT_MONTSERRAT_28   0
#define LV_FONT_MONTSERRAT_30   0
#define LV_FONT_MONTSERRAT_32   1
#define LV_FONT_MONTSERRAT_34   0
#define LV_FONT_MONTSERRAT_36   0
#define LV_FONT_MONTSERRAT_38   0
#define LV_FONT_MONTSERRAT_40   0
#define LV_FONT_MONTSERRAT_42   0
#define LV_FONT_MONTSERRAT_44   0
#define LV_FONT_MONTSERRAT_46   0
#define LV_FONT_MONTSERRAT_48   1

#define LV_FONT_DEFAULT         &lv_font_montserrat_16

// Custom fonts (will be provided by SquareLine Studio export)
#define LV_FONT_CUSTOM_DECLARE

// =============================================================================
// Text Settings
// =============================================================================
#define LV_TXT_ENC              LV_TXT_ENC_UTF8
#define LV_TXT_BREAK_CHARS      " ,.;:-_"
#define LV_TXT_LINE_BREAK_LONG_LEN 0
#define LV_TXT_COLOR_CMD        "#"

// =============================================================================
// Animation
// =============================================================================
#define LV_USE_ANIMATION        1
#define LV_USE_ANIMIMG          1

// =============================================================================
// Other
// =============================================================================
#define LV_USE_ASSERT_NULL          1
#define LV_USE_ASSERT_MALLOC        1
#define LV_USE_ASSERT_STYLE         0
#define LV_USE_ASSERT_MEM_INTEGRITY 0
#define LV_USE_ASSERT_OBJ           0

#define LV_USE_PERF_MONITOR         0
#define LV_USE_MEM_MONITOR          0

#define LV_SPRINTF_CUSTOM           0

#endif // LV_CONF_H
```

---

### T010: Create Minimal main.cpp

- **Description:** Create entry point with basic initialization
- **Input:** Configuration headers
- **Output:** `baroness-pukk/main/main.cpp`
- **Commands:** None (file creation)
- **Validation:** File compiles without errors
- **Blockers:** T007, T008

**File Content:**
```cpp
#include <stdio.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_log.h"
#include "esp_system.h"
#include "nvs_flash.h"
#include "esp_psram.h"

#include "board_config.h"
#include "app_config.h"

static const char *TAG = "main";

extern "C" void app_main(void)
{
    ESP_LOGI(TAG, "=================================");
    ESP_LOGI(TAG, "Baroness Pukk MVP v%s", APP_VERSION_STRING);
    ESP_LOGI(TAG, "=================================");

    // Initialize NVS
    esp_err_t ret = nvs_flash_init();
    if (ret == ESP_ERR_NVS_NO_FREE_PAGES || ret == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        ESP_ERROR_CHECK(nvs_flash_erase());
        ret = nvs_flash_init();
    }
    ESP_ERROR_CHECK(ret);
    ESP_LOGI(TAG, "NVS initialized");

    // Check PSRAM
    size_t psram_size = esp_psram_get_size();
    if (psram_size > 0) {
        ESP_LOGI(TAG, "PSRAM detected: %d bytes", psram_size);
    } else {
        ESP_LOGW(TAG, "PSRAM not detected!");
    }

    // Print chip info
    esp_chip_info_t chip_info;
    esp_chip_info(&chip_info);
    ESP_LOGI(TAG, "ESP32-S3 with %d cores, WiFi%s%s, ",
             chip_info.cores,
             (chip_info.features & CHIP_FEATURE_BT) ? "/BT" : "",
             (chip_info.features & CHIP_FEATURE_BLE) ? "/BLE" : "");
    ESP_LOGI(TAG, "Silicon revision %d", chip_info.revision);

    // TODO: Initialize subsystems
    // - hal_i2c_init()
    // - hal_display_init()
    // - hal_pcnt_init()
    // - task creation

    ESP_LOGI(TAG, "Initialization complete. Entering main loop.");

    // Placeholder main loop
    while (1) {
        vTaskDelay(pdMS_TO_TICKS(1000));
        ESP_LOGI(TAG, "Heartbeat - Free heap: %lu bytes", esp_get_free_heap_size());
    }
}
```

---

### T011: Initial Build Test

- **Description:** Verify project compiles with ESP-IDF
- **Input:** All Phase 1 files
- **Output:** Build artifacts in `build/` directory
- **Commands:**
```bash
cd baroness-pukk
idf.py set-target esp32s3
idf.py build
```
- **Validation:**
  - Exit code 0
  - Binary `build/baroness-pukk.bin` exists
  - No compilation errors
- **Blockers:** T001-T010

---

## Phase 2: Hardware Abstraction Layer (HAL)

---

### T012: Create I2C HAL Header

- **Description:** Define I2C bus initialization and utility functions
- **Input:** board_config.h
- **Output:** `baroness-pukk/main/hal/hal_i2c.h`
- **Commands:** None (file creation)
- **Validation:** File compiles without errors
- **Blockers:** T007

**File Content:**
```c
#ifndef HAL_I2C_H
#define HAL_I2C_H

#include "esp_err.h"
#include <stdint.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Initialize I2C master bus
 * @return ESP_OK on success
 */
esp_err_t hal_i2c_init(void);

/**
 * @brief Deinitialize I2C bus
 * @return ESP_OK on success
 */
esp_err_t hal_i2c_deinit(void);

/**
 * @brief Write data to I2C device
 * @param dev_addr 7-bit device address
 * @param data Data buffer to write
 * @param len Number of bytes to write
 * @return ESP_OK on success
 */
esp_err_t hal_i2c_write(uint8_t dev_addr, const uint8_t *data, size_t len);

/**
 * @brief Read data from I2C device
 * @param dev_addr 7-bit device address
 * @param data Buffer to store read data
 * @param len Number of bytes to read
 * @return ESP_OK on success
 */
esp_err_t hal_i2c_read(uint8_t dev_addr, uint8_t *data, size_t len);

/**
 * @brief Write then read from I2C device (combined transaction)
 * @param dev_addr 7-bit device address
 * @param write_data Data to write (typically register address)
 * @param write_len Number of bytes to write
 * @param read_data Buffer to store read data
 * @param read_len Number of bytes to read
 * @return ESP_OK on success
 */
esp_err_t hal_i2c_write_read(uint8_t dev_addr,
                              const uint8_t *write_data, size_t write_len,
                              uint8_t *read_data, size_t read_len);

/**
 * @brief Scan I2C bus and log found devices
 */
void hal_i2c_scan(void);

#ifdef __cplusplus
}
#endif

#endif // HAL_I2C_H
```

---

### T013: Create I2C HAL Implementation

- **Description:** Implement I2C bus functions using ESP-IDF driver
- **Input:** hal_i2c.h, board_config.h
- **Output:** `baroness-pukk/main/hal/hal_i2c.cpp`
- **Commands:** None (file creation)
- **Validation:** Compiles and I2C scan finds RTC at 0x51
- **Blockers:** T012

**File Content:**
```cpp
#include "hal_i2c.h"
#include "board_config.h"
#include "driver/i2c.h"
#include "esp_log.h"

static const char *TAG = "hal_i2c";
static bool s_i2c_initialized = false;

esp_err_t hal_i2c_init(void)
{
    if (s_i2c_initialized) {
        ESP_LOGW(TAG, "I2C already initialized");
        return ESP_OK;
    }

    i2c_config_t conf = {};
    conf.mode = I2C_MODE_MASTER;
    conf.sda_io_num = I2C_MASTER_SDA;
    conf.scl_io_num = I2C_MASTER_SCL;
    conf.sda_pullup_en = GPIO_PULLUP_ENABLE;
    conf.scl_pullup_en = GPIO_PULLUP_ENABLE;
    conf.master.clk_speed = I2C_MASTER_FREQ_HZ;

    esp_err_t ret = i2c_param_config(I2C_MASTER_NUM, &conf);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "I2C param config failed: %s", esp_err_to_name(ret));
        return ret;
    }

    ret = i2c_driver_install(I2C_MASTER_NUM, conf.mode, 0, 0, 0);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "I2C driver install failed: %s", esp_err_to_name(ret));
        return ret;
    }

    s_i2c_initialized = true;
    ESP_LOGI(TAG, "I2C initialized on SDA=%d, SCL=%d @ %dHz",
             I2C_MASTER_SDA, I2C_MASTER_SCL, I2C_MASTER_FREQ_HZ);
    return ESP_OK;
}

esp_err_t hal_i2c_deinit(void)
{
    if (!s_i2c_initialized) {
        return ESP_OK;
    }

    esp_err_t ret = i2c_driver_delete(I2C_MASTER_NUM);
    if (ret == ESP_OK) {
        s_i2c_initialized = false;
    }
    return ret;
}

esp_err_t hal_i2c_write(uint8_t dev_addr, const uint8_t *data, size_t len)
{
    return i2c_master_write_to_device(I2C_MASTER_NUM, dev_addr, data, len,
                                       pdMS_TO_TICKS(I2C_MASTER_TIMEOUT_MS));
}

esp_err_t hal_i2c_read(uint8_t dev_addr, uint8_t *data, size_t len)
{
    return i2c_master_read_from_device(I2C_MASTER_NUM, dev_addr, data, len,
                                        pdMS_TO_TICKS(I2C_MASTER_TIMEOUT_MS));
}

esp_err_t hal_i2c_write_read(uint8_t dev_addr,
                              const uint8_t *write_data, size_t write_len,
                              uint8_t *read_data, size_t read_len)
{
    return i2c_master_write_read_device(I2C_MASTER_NUM, dev_addr,
                                         write_data, write_len,
                                         read_data, read_len,
                                         pdMS_TO_TICKS(I2C_MASTER_TIMEOUT_MS));
}

void hal_i2c_scan(void)
{
    ESP_LOGI(TAG, "Scanning I2C bus...");
    int found = 0;

    for (uint8_t addr = 0x08; addr < 0x78; addr++) {
        i2c_cmd_handle_t cmd = i2c_cmd_link_create();
        i2c_master_start(cmd);
        i2c_master_write_byte(cmd, (addr << 1) | I2C_MASTER_WRITE, true);
        i2c_master_stop(cmd);

        esp_err_t ret = i2c_master_cmd_begin(I2C_MASTER_NUM, cmd,
                                              pdMS_TO_TICKS(50));
        i2c_cmd_link_delete(cmd);

        if (ret == ESP_OK) {
            const char *name = "Unknown";
            if (addr == I2C_ADDR_RTC_PCF85063) name = "PCF85063 RTC";
            else if (addr == I2C_ADDR_MCP23017) name = "MCP23017 IO Expander";
            else if (addr == I2C_ADDR_FRAM) name = "MB85RC256V FRAM";
            else if (addr == I2C_ADDR_IMU_QMI8658) name = "QMI8658 IMU";

            ESP_LOGI(TAG, "  Found device at 0x%02X: %s", addr, name);
            found++;
        }
    }

    ESP_LOGI(TAG, "I2C scan complete. Found %d device(s)", found);
}
```

---

### T014: Create MCP23017 HAL Header

- **Description:** Define MCP23017 IO expander interface
- **Input:** board_config.h
- **Output:** `baroness-pukk/main/hal/hal_mcp23017.h`
- **Commands:** None (file creation)
- **Validation:** File compiles without errors
- **Blockers:** T007

**File Content:**
```c
#ifndef HAL_MCP23017_H
#define HAL_MCP23017_H

#include "esp_err.h"
#include <stdint.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

// MCP23017 Register Addresses (IOCON.BANK = 0)
#define MCP23017_IODIRA     0x00
#define MCP23017_IODIRB     0x01
#define MCP23017_IPOLA      0x02
#define MCP23017_IPOLB      0x03
#define MCP23017_GPINTENA   0x04
#define MCP23017_GPINTENB   0x05
#define MCP23017_DEFVALA    0x06
#define MCP23017_DEFVALB    0x07
#define MCP23017_INTCONA    0x08
#define MCP23017_INTCONB    0x09
#define MCP23017_IOCON      0x0A
#define MCP23017_GPPUA      0x0C
#define MCP23017_GPPUB      0x0D
#define MCP23017_INTFA      0x0E
#define MCP23017_INTFB      0x0F
#define MCP23017_INTCAPA    0x10
#define MCP23017_INTCAPB    0x11
#define MCP23017_GPIOA      0x12
#define MCP23017_GPIOB      0x13
#define MCP23017_OLATA      0x14
#define MCP23017_OLATB      0x15

/**
 * @brief Initialize MCP23017 IO expander
 * @return ESP_OK on success, ESP_ERR_NOT_FOUND if device not detected
 */
esp_err_t hal_mcp23017_init(void);

/**
 * @brief Read all 16 GPIO pins
 * @param gpio_state Pointer to store 16-bit GPIO state
 * @return ESP_OK on success
 */
esp_err_t hal_mcp23017_read_all(uint16_t *gpio_state);

/**
 * @brief Read a single pin
 * @param pin Pin number (0-15, 0-7 = Port A, 8-15 = Port B)
 * @return true if pin is high, false if low
 */
bool hal_mcp23017_read_pin(uint8_t pin);

/**
 * @brief Get indicator states (Port A pins 2-6)
 * @param high_beam Pointer to store high beam state
 * @param neutral Pointer to store neutral state
 * @param left_turn Pointer to store left turn state
 * @param right_turn Pointer to store right turn state
 * @param temp_warning Pointer to store temperature warning state
 * @return ESP_OK on success
 */
esp_err_t hal_mcp23017_get_indicators(bool *high_beam, bool *neutral,
                                       bool *left_turn, bool *right_turn,
                                       bool *temp_warning);

/**
 * @brief Get button states (Port B pins 0-1)
 * @param btn_mode Pointer to store MODE button state (true = pressed)
 * @param btn_select Pointer to store SELECT button state (true = pressed)
 * @return ESP_OK on success
 */
esp_err_t hal_mcp23017_get_buttons(bool *btn_mode, bool *btn_select);

/**
 * @brief Get and reset pulse counts for speed and tach sensors
 * @param speed_pulses Pointer to store speed sensor pulse count (GPA0)
 * @param tach_pulses Pointer to store tach sensor pulse count (GPA1)
 * @return ESP_OK on success
 * @note Pulse counts are reset to 0 after reading
 */
esp_err_t hal_mcp23017_get_pulse_counts(uint32_t *speed_pulses, uint32_t *tach_pulses);

/**
 * @brief Enable interrupt-on-change for pulse counting (GPA0, GPA1)
 * @param gpio_inta ESP32 GPIO connected to MCP23017 INTA pin
 * @return ESP_OK on success
 */
esp_err_t hal_mcp23017_enable_pulse_interrupts(int gpio_inta);

#ifdef __cplusplus
}
#endif

#endif // HAL_MCP23017_H
```

---

### T015: Create MCP23017 HAL Implementation

- **Description:** Implement MCP23017 driver with I2C communication
- **Input:** hal_mcp23017.h, hal_i2c.h, board_config.h
- **Output:** `baroness-pukk/main/hal/hal_mcp23017.cpp`
- **Commands:** None (file creation)
- **Validation:** Compiles and detects MCP23017 at 0x20
- **Blockers:** T014, T013

**File Content:**
```cpp
#include "hal_mcp23017.h"
#include "hal_i2c.h"
#include "board_config.h"
#include "esp_log.h"

static const char *TAG = "hal_mcp23017";
static bool s_initialized = false;
static uint16_t s_last_gpio_state = 0;

static esp_err_t write_register(uint8_t reg, uint8_t value)
{
    uint8_t data[2] = { reg, value };
    return hal_i2c_write(I2C_ADDR_MCP23017, data, 2);
}

static esp_err_t read_register(uint8_t reg, uint8_t *value)
{
    return hal_i2c_write_read(I2C_ADDR_MCP23017, &reg, 1, value, 1);
}

esp_err_t hal_mcp23017_init(void)
{
    if (s_initialized) {
        return ESP_OK;
    }

    // Test communication by reading IOCON register
    uint8_t iocon;
    esp_err_t ret = read_register(MCP23017_IOCON, &iocon);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "MCP23017 not found at 0x%02X", I2C_ADDR_MCP23017);
        return ESP_ERR_NOT_FOUND;
    }

    // Configure all Port A as inputs (indicators)
    ret = write_register(MCP23017_IODIRA, 0xFF);
    if (ret != ESP_OK) return ret;

    // Configure Port B as inputs (buttons on GPB0-1)
    ret = write_register(MCP23017_IODIRB, 0xFF);
    if (ret != ESP_OK) return ret;

    // Enable pull-ups on Port B (buttons are active low)
    ret = write_register(MCP23017_GPPUB, 0x03);  // GPB0 and GPB1
    if (ret != ESP_OK) return ret;

    // No pull-ups on Port A (external resistor dividers)
    ret = write_register(MCP23017_GPPUA, 0x00);
    if (ret != ESP_OK) return ret;

    // No input polarity inversion
    ret = write_register(MCP23017_IPOLA, 0x00);
    if (ret != ESP_OK) return ret;
    ret = write_register(MCP23017_IPOLB, 0x00);
    if (ret != ESP_OK) return ret;

    s_initialized = true;
    ESP_LOGI(TAG, "MCP23017 initialized at 0x%02X", I2C_ADDR_MCP23017);
    return ESP_OK;
}

esp_err_t hal_mcp23017_read_all(uint16_t *gpio_state)
{
    if (!s_initialized) {
        return ESP_ERR_INVALID_STATE;
    }

    uint8_t reg = MCP23017_GPIOA;
    uint8_t data[2];

    esp_err_t ret = hal_i2c_write_read(I2C_ADDR_MCP23017, &reg, 1, data, 2);
    if (ret == ESP_OK) {
        *gpio_state = data[0] | (data[1] << 8);  // Port A = low byte, Port B = high byte
        s_last_gpio_state = *gpio_state;
    }

    return ret;
}

bool hal_mcp23017_read_pin(uint8_t pin)
{
    if (pin > 15) return false;

    uint16_t state;
    if (hal_mcp23017_read_all(&state) != ESP_OK) {
        state = s_last_gpio_state;
    }

    return (state >> pin) & 0x01;
}

esp_err_t hal_mcp23017_get_indicators(bool *high_beam, bool *neutral,
                                       bool *left_turn, bool *right_turn,
                                       bool *temp_warning)
{
    uint16_t state;
    esp_err_t ret = hal_mcp23017_read_all(&state);
    if (ret != ESP_OK) {
        return ret;
    }

    // Port A bits 0-4 are indicators (active high after voltage divider)
    if (high_beam)    *high_beam    = (state >> MCP_PIN_HIGH_BEAM) & 0x01;
    if (neutral)      *neutral      = (state >> MCP_PIN_NEUTRAL) & 0x01;
    if (left_turn)    *left_turn    = (state >> MCP_PIN_LEFT_TURN) & 0x01;
    if (right_turn)   *right_turn   = (state >> MCP_PIN_RIGHT_TURN) & 0x01;
    if (temp_warning) *temp_warning = (state >> MCP_PIN_TEMP_WARNING) & 0x01;

    return ESP_OK;
}

esp_err_t hal_mcp23017_get_buttons(bool *btn_mode, bool *btn_select)
{
    uint16_t state;
    esp_err_t ret = hal_mcp23017_read_all(&state);
    if (ret != ESP_OK) {
        return ret;
    }

    // Buttons are active low (pressed = 0)
    if (btn_mode)   *btn_mode   = !((state >> MCP_PIN_BTN_MODE) & 0x01);
    if (btn_select) *btn_select = !((state >> MCP_PIN_BTN_SELECT) & 0x01);

    return ESP_OK;
}
```

---

### T016: Create PCNT HAL Header

- **Description:** Define pulse counter interface for speed and tach sensors
- **Input:** board_config.h
- **Output:** `baroness-pukk/main/hal/hal_pcnt.h`
- **Commands:** None (file creation)
- **Validation:** File compiles without errors
- **Blockers:** T007

**File Content:**
```c
#ifndef HAL_PCNT_H
#define HAL_PCNT_H

#include "esp_err.h"
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Initialize PCNT units for speed and tach sensors
 * @return ESP_OK on success
 */
esp_err_t hal_pcnt_init(void);

/**
 * @brief Deinitialize PCNT
 * @return ESP_OK on success
 */
esp_err_t hal_pcnt_deinit(void);

/**
 * @brief Get speed sensor pulse count since last call
 * @param count Pointer to store pulse count
 * @return ESP_OK on success
 */
esp_err_t hal_pcnt_get_speed_count(int32_t *count);

/**
 * @brief Get tach sensor pulse count since last call
 * @param count Pointer to store pulse count
 * @return ESP_OK on success
 */
esp_err_t hal_pcnt_get_tach_count(int32_t *count);

/**
 * @brief Get speed sensor frequency (Hz)
 * @param freq_hz Pointer to store frequency
 * @return ESP_OK on success
 */
esp_err_t hal_pcnt_get_speed_freq(float *freq_hz);

/**
 * @brief Get tach sensor frequency (Hz)
 * @param freq_hz Pointer to store frequency
 * @return ESP_OK on success
 */
esp_err_t hal_pcnt_get_tach_freq(float *freq_hz);

/**
 * @brief Clear speed sensor pulse count
 * @return ESP_OK on success
 */
esp_err_t hal_pcnt_clear_speed(void);

/**
 * @brief Clear tach sensor pulse count
 * @return ESP_OK on success
 */
esp_err_t hal_pcnt_clear_tach(void);

#ifdef __cplusplus
}
#endif

#endif // HAL_PCNT_H
```

---

### T017: Create PCNT HAL Implementation

- **Description:** Implement pulse counter using ESP-IDF PCNT driver
- **Input:** hal_pcnt.h, board_config.h
- **Output:** `baroness-pukk/main/hal/hal_pcnt.cpp`
- **Commands:** None (file creation)
- **Validation:** Compiles and PCNT units start
- **Blockers:** T016

**File Content:**
```cpp
#include "hal_pcnt.h"
#include "board_config.h"
#include "driver/pulse_cnt.h"
#include "esp_log.h"
#include "esp_timer.h"

static const char *TAG = "hal_pcnt";

static pcnt_unit_handle_t s_speed_unit = NULL;
static pcnt_unit_handle_t s_tach_unit = NULL;
static pcnt_channel_handle_t s_speed_channel = NULL;
static pcnt_channel_handle_t s_tach_channel = NULL;

static int64_t s_speed_last_time = 0;
static int64_t s_tach_last_time = 0;
static int32_t s_speed_last_count = 0;
static int32_t s_tach_last_count = 0;

esp_err_t hal_pcnt_init(void)
{
    esp_err_t ret;

    // Configure speed sensor PCNT unit
    pcnt_unit_config_t speed_unit_config = {
        .low_limit = -32768,
        .high_limit = 32767,
        .flags = {
            .accum_count = true
        }
    };
    ret = pcnt_new_unit(&speed_unit_config, &s_speed_unit);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to create speed PCNT unit");
        return ret;
    }

    // Configure speed sensor channel
    pcnt_chan_config_t speed_chan_config = {
        .edge_gpio_num = PIN_SPEED_SENSOR,
        .level_gpio_num = -1,
    };
    ret = pcnt_new_channel(s_speed_unit, &speed_chan_config, &s_speed_channel);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to create speed PCNT channel");
        return ret;
    }

    // Count on rising edge
    pcnt_channel_set_edge_action(s_speed_channel,
                                  PCNT_CHANNEL_EDGE_ACTION_INCREASE,
                                  PCNT_CHANNEL_EDGE_ACTION_HOLD);

    // Configure tach sensor PCNT unit
    pcnt_unit_config_t tach_unit_config = {
        .low_limit = -32768,
        .high_limit = 32767,
        .flags = {
            .accum_count = true
        }
    };
    ret = pcnt_new_unit(&tach_unit_config, &s_tach_unit);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to create tach PCNT unit");
        return ret;
    }

    // Configure tach sensor channel
    pcnt_chan_config_t tach_chan_config = {
        .edge_gpio_num = PIN_TACH_SENSOR,
        .level_gpio_num = -1,
    };
    ret = pcnt_new_channel(s_tach_unit, &tach_chan_config, &s_tach_channel);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to create tach PCNT channel");
        return ret;
    }

    // Count on rising edge
    pcnt_channel_set_edge_action(s_tach_channel,
                                  PCNT_CHANNEL_EDGE_ACTION_INCREASE,
                                  PCNT_CHANNEL_EDGE_ACTION_HOLD);

    // Enable and start units
    pcnt_unit_enable(s_speed_unit);
    pcnt_unit_enable(s_tach_unit);
    pcnt_unit_clear_count(s_speed_unit);
    pcnt_unit_clear_count(s_tach_unit);
    pcnt_unit_start(s_speed_unit);
    pcnt_unit_start(s_tach_unit);

    s_speed_last_time = esp_timer_get_time();
    s_tach_last_time = esp_timer_get_time();

    ESP_LOGI(TAG, "PCNT initialized - Speed: GPIO%d, Tach: GPIO%d",
             PIN_SPEED_SENSOR, PIN_TACH_SENSOR);
    return ESP_OK;
}

esp_err_t hal_pcnt_deinit(void)
{
    if (s_speed_unit) {
        pcnt_unit_stop(s_speed_unit);
        pcnt_unit_disable(s_speed_unit);
        pcnt_del_channel(s_speed_channel);
        pcnt_del_unit(s_speed_unit);
        s_speed_unit = NULL;
        s_speed_channel = NULL;
    }

    if (s_tach_unit) {
        pcnt_unit_stop(s_tach_unit);
        pcnt_unit_disable(s_tach_unit);
        pcnt_del_channel(s_tach_channel);
        pcnt_del_unit(s_tach_unit);
        s_tach_unit = NULL;
        s_tach_channel = NULL;
    }

    return ESP_OK;
}

esp_err_t hal_pcnt_get_speed_count(int32_t *count)
{
    if (!s_speed_unit || !count) return ESP_ERR_INVALID_STATE;

    int raw_count;
    esp_err_t ret = pcnt_unit_get_count(s_speed_unit, &raw_count);
    if (ret == ESP_OK) {
        *count = raw_count - s_speed_last_count;
        s_speed_last_count = raw_count;
    }
    return ret;
}

esp_err_t hal_pcnt_get_tach_count(int32_t *count)
{
    if (!s_tach_unit || !count) return ESP_ERR_INVALID_STATE;

    int raw_count;
    esp_err_t ret = pcnt_unit_get_count(s_tach_unit, &raw_count);
    if (ret == ESP_OK) {
        *count = raw_count - s_tach_last_count;
        s_tach_last_count = raw_count;
    }
    return ret;
}

esp_err_t hal_pcnt_get_speed_freq(float *freq_hz)
{
    if (!s_speed_unit || !freq_hz) return ESP_ERR_INVALID_STATE;

    int64_t now = esp_timer_get_time();
    int64_t elapsed_us = now - s_speed_last_time;

    if (elapsed_us < 1000) {  // Minimum 1ms sample period
        return ESP_ERR_INVALID_STATE;
    }

    int32_t count;
    esp_err_t ret = hal_pcnt_get_speed_count(&count);
    if (ret == ESP_OK) {
        *freq_hz = (float)count * 1000000.0f / (float)elapsed_us;
        s_speed_last_time = now;
    }
    return ret;
}

esp_err_t hal_pcnt_get_tach_freq(float *freq_hz)
{
    if (!s_tach_unit || !freq_hz) return ESP_ERR_INVALID_STATE;

    int64_t now = esp_timer_get_time();
    int64_t elapsed_us = now - s_tach_last_time;

    if (elapsed_us < 1000) {
        return ESP_ERR_INVALID_STATE;
    }

    int32_t count;
    esp_err_t ret = hal_pcnt_get_tach_count(&count);
    if (ret == ESP_OK) {
        *freq_hz = (float)count * 1000000.0f / (float)elapsed_us;
        s_tach_last_time = now;
    }
    return ret;
}

esp_err_t hal_pcnt_clear_speed(void)
{
    if (!s_speed_unit) return ESP_ERR_INVALID_STATE;
    s_speed_last_count = 0;
    return pcnt_unit_clear_count(s_speed_unit);
}

esp_err_t hal_pcnt_clear_tach(void)
{
    if (!s_tach_unit) return ESP_ERR_INVALID_STATE;
    s_tach_last_count = 0;
    return pcnt_unit_clear_count(s_tach_unit);
}
```

---

### T018: Create FRAM HAL Header

- **Description:** Define MB85RC256V FRAM interface for odometer persistence
- **Input:** board_config.h
- **Output:** `baroness-pukk/main/hal/hal_fram.h`
- **Commands:** None (file creation)
- **Validation:** File compiles without errors
- **Blockers:** T007

**File Content:**
```c
#ifndef HAL_FRAM_H
#define HAL_FRAM_H

#include "esp_err.h"
#include <stdint.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

// MB85RC256V has 32KB (256Kbit) = 32768 bytes
#define FRAM_SIZE_BYTES         32768
#define FRAM_MAX_ADDRESS        (FRAM_SIZE_BYTES - 1)

/**
 * @brief Initialize FRAM
 * @return ESP_OK on success, ESP_ERR_NOT_FOUND if device not detected
 */
esp_err_t hal_fram_init(void);

/**
 * @brief Write data to FRAM
 * @param address Starting address (0 to 32767)
 * @param data Data buffer to write
 * @param len Number of bytes to write
 * @return ESP_OK on success
 */
esp_err_t hal_fram_write(uint16_t address, const uint8_t *data, size_t len);

/**
 * @brief Read data from FRAM
 * @param address Starting address (0 to 32767)
 * @param data Buffer to store read data
 * @param len Number of bytes to read
 * @return ESP_OK on success
 */
esp_err_t hal_fram_read(uint16_t address, uint8_t *data, size_t len);

/**
 * @brief Write a single byte to FRAM
 * @param address Address (0 to 32767)
 * @param value Byte value to write
 * @return ESP_OK on success
 */
esp_err_t hal_fram_write_byte(uint16_t address, uint8_t value);

/**
 * @brief Read a single byte from FRAM
 * @param address Address (0 to 32767)
 * @param value Pointer to store read byte
 * @return ESP_OK on success
 */
esp_err_t hal_fram_read_byte(uint16_t address, uint8_t *value);

/**
 * @brief Write a 32-bit value to FRAM (little-endian)
 * @param address Starting address
 * @param value 32-bit value to write
 * @return ESP_OK on success
 */
esp_err_t hal_fram_write_u32(uint16_t address, uint32_t value);

/**
 * @brief Read a 32-bit value from FRAM (little-endian)
 * @param address Starting address
 * @param value Pointer to store 32-bit value
 * @return ESP_OK on success
 */
esp_err_t hal_fram_read_u32(uint16_t address, uint32_t *value);

#ifdef __cplusplus
}
#endif

#endif // HAL_FRAM_H
```

---

### T019: Create FRAM HAL Implementation

- **Description:** Implement MB85RC256V FRAM driver
- **Input:** hal_fram.h, hal_i2c.h
- **Output:** `baroness-pukk/main/hal/hal_fram.cpp`
- **Commands:** None (file creation)
- **Validation:** Compiles and FRAM read/write works
- **Blockers:** T018, T013

**File Content:**
```cpp
#include "hal_fram.h"
#include "hal_i2c.h"
#include "board_config.h"
#include "esp_log.h"

static const char *TAG = "hal_fram";
static bool s_initialized = false;

esp_err_t hal_fram_init(void)
{
    if (s_initialized) {
        return ESP_OK;
    }

    // Test communication by reading first byte
    uint8_t test_byte;
    esp_err_t ret = hal_fram_read_byte(0, &test_byte);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "FRAM not found at 0x%02X", I2C_ADDR_FRAM);
        return ESP_ERR_NOT_FOUND;
    }

    s_initialized = true;
    ESP_LOGI(TAG, "FRAM initialized at 0x%02X (%d bytes)",
             I2C_ADDR_FRAM, FRAM_SIZE_BYTES);
    return ESP_OK;
}

esp_err_t hal_fram_write(uint16_t address, const uint8_t *data, size_t len)
{
    if (!s_initialized) {
        return ESP_ERR_INVALID_STATE;
    }

    if (address + len > FRAM_SIZE_BYTES) {
        ESP_LOGE(TAG, "Write exceeds FRAM bounds: addr=%d, len=%d", address, len);
        return ESP_ERR_INVALID_ARG;
    }

    // MB85RC256V uses 2-byte addressing
    // Format: [device_addr] [addr_high] [addr_low] [data...]
    uint8_t *buf = (uint8_t *)malloc(len + 2);
    if (!buf) {
        return ESP_ERR_NO_MEM;
    }

    buf[0] = (address >> 8) & 0xFF;  // Address high byte
    buf[1] = address & 0xFF;          // Address low byte
    memcpy(&buf[2], data, len);

    esp_err_t ret = hal_i2c_write(I2C_ADDR_FRAM, buf, len + 2);
    free(buf);

    return ret;
}

esp_err_t hal_fram_read(uint16_t address, uint8_t *data, size_t len)
{
    if (!s_initialized) {
        return ESP_ERR_INVALID_STATE;
    }

    if (address + len > FRAM_SIZE_BYTES) {
        ESP_LOGE(TAG, "Read exceeds FRAM bounds: addr=%d, len=%d", address, len);
        return ESP_ERR_INVALID_ARG;
    }

    // Send address, then read data
    uint8_t addr_buf[2] = {
        (uint8_t)((address >> 8) & 0xFF),
        (uint8_t)(address & 0xFF)
    };

    return hal_i2c_write_read(I2C_ADDR_FRAM, addr_buf, 2, data, len);
}

esp_err_t hal_fram_write_byte(uint16_t address, uint8_t value)
{
    return hal_fram_write(address, &value, 1);
}

esp_err_t hal_fram_read_byte(uint16_t address, uint8_t *value)
{
    return hal_fram_read(address, value, 1);
}

esp_err_t hal_fram_write_u32(uint16_t address, uint32_t value)
{
    uint8_t buf[4] = {
        (uint8_t)(value & 0xFF),
        (uint8_t)((value >> 8) & 0xFF),
        (uint8_t)((value >> 16) & 0xFF),
        (uint8_t)((value >> 24) & 0xFF)
    };
    return hal_fram_write(address, buf, 4);
}

esp_err_t hal_fram_read_u32(uint16_t address, uint32_t *value)
{
    uint8_t buf[4];
    esp_err_t ret = hal_fram_read(address, buf, 4);
    if (ret == ESP_OK) {
        *value = buf[0] | (buf[1] << 8) | (buf[2] << 16) | (buf[3] << 24);
    }
    return ret;
}
```

---

### T020: Create RTC HAL Header

- **Description:** Define PCF85063 RTC interface
- **Input:** board_config.h
- **Output:** `baroness-pukk/main/hal/hal_rtc.h`
- **Commands:** None (file creation)
- **Validation:** File compiles
- **Blockers:** T007

**File Content:**
```c
#ifndef HAL_RTC_H
#define HAL_RTC_H

#include "esp_err.h"
#include <stdint.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

// PCF85063 Register Addresses
#define PCF85063_CTRL1          0x00
#define PCF85063_CTRL2          0x01
#define PCF85063_OFFSET         0x02
#define PCF85063_RAM_BYTE       0x03
#define PCF85063_SECONDS        0x04
#define PCF85063_MINUTES        0x05
#define PCF85063_HOURS          0x06
#define PCF85063_DAYS           0x07
#define PCF85063_WEEKDAYS       0x08
#define PCF85063_MONTHS         0x09
#define PCF85063_YEARS          0x0A

// Control register 1 bits
#define PCF85063_CTRL1_CAP_SEL  (1 << 0)  // Oscillator capacitor selection
#define PCF85063_CTRL1_STOP     (1 << 5)  // Stop bit
#define PCF85063_CTRL1_SR       (1 << 6)  // Software reset
#define PCF85063_CTRL1_EXT_TEST (1 << 7)  // External clock test mode

/**
 * @brief RTC time structure
 */
typedef struct {
    uint8_t seconds;    // 0-59
    uint8_t minutes;    // 0-59
    uint8_t hours;      // 0-23 (24-hour format)
    uint8_t day;        // 1-31
    uint8_t weekday;    // 0-6 (0 = Sunday)
    uint8_t month;      // 1-12
    uint8_t year;       // 0-99 (offset from 2000)
} rtc_time_t;

/**
 * @brief Initialize RTC
 * @return ESP_OK on success, ESP_ERR_NOT_FOUND if device not detected
 */
esp_err_t hal_rtc_init(void);

/**
 * @brief Get current time from RTC
 * @param time Pointer to store time
 * @return ESP_OK on success
 */
esp_err_t hal_rtc_get_time(rtc_time_t *time);

/**
 * @brief Set RTC time
 * @param time Pointer to time structure
 * @return ESP_OK on success
 */
esp_err_t hal_rtc_set_time(const rtc_time_t *time);

/**
 * @brief Get hours and minutes only (optimized for display)
 * @param hours Pointer to store hours (0-23)
 * @param minutes Pointer to store minutes (0-59)
 * @return ESP_OK on success
 */
esp_err_t hal_rtc_get_hhmm(uint8_t *hours, uint8_t *minutes);

/**
 * @brief Check if RTC is running
 * @return true if running, false if stopped or not found
 */
bool hal_rtc_is_running(void);

#ifdef __cplusplus
}
#endif

#endif // HAL_RTC_H
```

---

### T021: Create RTC HAL Implementation

- **Description:** Implement PCF85063 driver for time management
- **Input:** hal_rtc.h, hal_i2c.h
- **Output:** `baroness-pukk/main/hal/hal_rtc.cpp`
- **Commands:** None (file creation)
- **Validation:** Can read/write time
- **Blockers:** T020, T013

**File Content:**
```cpp
#include "hal_rtc.h"
#include "hal_i2c.h"
#include "board_config.h"
#include "esp_log.h"

static const char *TAG = "hal_rtc";
static bool s_initialized = false;

// BCD to decimal conversion
static uint8_t bcd_to_dec(uint8_t bcd)
{
    return ((bcd >> 4) * 10) + (bcd & 0x0F);
}

// Decimal to BCD conversion
static uint8_t dec_to_bcd(uint8_t dec)
{
    return ((dec / 10) << 4) | (dec % 10);
}

static esp_err_t write_register(uint8_t reg, uint8_t value)
{
    uint8_t data[2] = { reg, value };
    return hal_i2c_write(I2C_ADDR_RTC_PCF85063, data, 2);
}

static esp_err_t read_register(uint8_t reg, uint8_t *value)
{
    return hal_i2c_write_read(I2C_ADDR_RTC_PCF85063, &reg, 1, value, 1);
}

static esp_err_t read_registers(uint8_t start_reg, uint8_t *data, size_t len)
{
    return hal_i2c_write_read(I2C_ADDR_RTC_PCF85063, &start_reg, 1, data, len);
}

esp_err_t hal_rtc_init(void)
{
    if (s_initialized) {
        return ESP_OK;
    }

    // Test communication by reading control register
    uint8_t ctrl1;
    esp_err_t ret = read_register(PCF85063_CTRL1, &ctrl1);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "RTC not found at 0x%02X", I2C_ADDR_RTC_PCF85063);
        return ESP_ERR_NOT_FOUND;
    }

    // Ensure oscillator is running (clear STOP bit)
    if (ctrl1 & PCF85063_CTRL1_STOP) {
        ctrl1 &= ~PCF85063_CTRL1_STOP;
        ret = write_register(PCF85063_CTRL1, ctrl1);
        if (ret != ESP_OK) {
            return ret;
        }
        ESP_LOGI(TAG, "RTC oscillator started");
    }

    s_initialized = true;
    ESP_LOGI(TAG, "RTC initialized at 0x%02X", I2C_ADDR_RTC_PCF85063);
    return ESP_OK;
}

esp_err_t hal_rtc_get_time(rtc_time_t *time)
{
    if (!s_initialized || !time) {
        return ESP_ERR_INVALID_STATE;
    }

    // Read all time registers at once (seconds through years)
    uint8_t data[7];
    esp_err_t ret = read_registers(PCF85063_SECONDS, data, 7);
    if (ret != ESP_OK) {
        return ret;
    }

    // Check oscillator stop flag (bit 7 of seconds register)
    if (data[0] & 0x80) {
        ESP_LOGW(TAG, "RTC oscillator integrity not guaranteed");
    }

    time->seconds = bcd_to_dec(data[0] & 0x7F);
    time->minutes = bcd_to_dec(data[1] & 0x7F);
    time->hours   = bcd_to_dec(data[2] & 0x3F);  // 24-hour mode
    time->day     = bcd_to_dec(data[3] & 0x3F);
    time->weekday = data[4] & 0x07;
    time->month   = bcd_to_dec(data[5] & 0x1F);
    time->year    = bcd_to_dec(data[6]);

    return ESP_OK;
}

esp_err_t hal_rtc_set_time(const rtc_time_t *time)
{
    if (!s_initialized || !time) {
        return ESP_ERR_INVALID_STATE;
    }

    // Validate input ranges
    if (time->seconds > 59 || time->minutes > 59 || time->hours > 23 ||
        time->day < 1 || time->day > 31 || time->month < 1 || time->month > 12 ||
        time->weekday > 6 || time->year > 99) {
        return ESP_ERR_INVALID_ARG;
    }

    // Prepare data buffer: register address + 7 time bytes
    uint8_t data[8];
    data[0] = PCF85063_SECONDS;
    data[1] = dec_to_bcd(time->seconds);
    data[2] = dec_to_bcd(time->minutes);
    data[3] = dec_to_bcd(time->hours);
    data[4] = dec_to_bcd(time->day);
    data[5] = time->weekday;
    data[6] = dec_to_bcd(time->month);
    data[7] = dec_to_bcd(time->year);

    return hal_i2c_write(I2C_ADDR_RTC_PCF85063, data, 8);
}

esp_err_t hal_rtc_get_hhmm(uint8_t *hours, uint8_t *minutes)
{
    if (!s_initialized) {
        return ESP_ERR_INVALID_STATE;
    }

    // Read only minutes and hours registers
    uint8_t data[2];
    esp_err_t ret = read_registers(PCF85063_MINUTES, data, 2);
    if (ret != ESP_OK) {
        return ret;
    }

    if (minutes) *minutes = bcd_to_dec(data[0] & 0x7F);
    if (hours)   *hours   = bcd_to_dec(data[1] & 0x3F);

    return ESP_OK;
}

bool hal_rtc_is_running(void)
{
    if (!s_initialized) {
        return false;
    }

    uint8_t ctrl1;
    if (read_register(PCF85063_CTRL1, &ctrl1) != ESP_OK) {
        return false;
    }

    return !(ctrl1 & PCF85063_CTRL1_STOP);
}
```

---

### T022: Create ADC HAL Header and Implementation

- **Description:** Define and implement voltage sensing ADC
- **Input:** board_config.h
- **Output:**
  - `baroness-pukk/main/hal/hal_adc.h`
  - `baroness-pukk/main/hal/hal_adc.cpp`
- **Commands:** None (file creation)
- **Validation:** ADC reads voltage on GPIO44
- **Blockers:** T007

**File Content (hal_adc.h):**
```c
#ifndef HAL_ADC_H
#define HAL_ADC_H

#include "esp_err.h"
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Initialize ADC for voltage sensing
 * @return ESP_OK on success
 */
esp_err_t hal_adc_init(void);

/**
 * @brief Deinitialize ADC
 * @return ESP_OK on success
 */
esp_err_t hal_adc_deinit(void);

/**
 * @brief Read raw ADC value
 * @param raw Pointer to store raw ADC value (0-4095)
 * @return ESP_OK on success
 */
esp_err_t hal_adc_read_raw(int *raw);

/**
 * @brief Read battery voltage
 * @param voltage Pointer to store voltage in volts
 * @return ESP_OK on success
 */
esp_err_t hal_adc_read_voltage(float *voltage);

/**
 * @brief Read averaged battery voltage (multiple samples)
 * @param voltage Pointer to store voltage in volts
 * @param samples Number of samples to average (1-64)
 * @return ESP_OK on success
 */
esp_err_t hal_adc_read_voltage_avg(float *voltage, int samples);

#ifdef __cplusplus
}
#endif

#endif // HAL_ADC_H
```

**File Content (hal_adc.cpp):**
```cpp
#include "hal_adc.h"
#include "board_config.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"
#include "esp_log.h"

static const char *TAG = "hal_adc";
static adc_oneshot_unit_handle_t s_adc_handle = NULL;
static adc_cali_handle_t s_cali_handle = NULL;
static bool s_initialized = false;
static bool s_calibrated = false;

esp_err_t hal_adc_init(void)
{
    if (s_initialized) {
        return ESP_OK;
    }

    esp_err_t ret;

    // Configure ADC unit
    adc_oneshot_unit_init_cfg_t unit_cfg = {
        .unit_id = ADC_UNIT_VOLTAGE,
        .ulp_mode = ADC_ULP_MODE_DISABLE,
    };
    ret = adc_oneshot_new_unit(&unit_cfg, &s_adc_handle);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to create ADC unit: %s", esp_err_to_name(ret));
        return ret;
    }

    // Configure ADC channel
    adc_oneshot_chan_cfg_t chan_cfg = {
        .bitwidth = ADC_BITWIDTH_12,
        .atten = ADC_ATTEN_VOLTAGE,
    };
    ret = adc_oneshot_config_channel(s_adc_handle, ADC_CHANNEL_VOLTAGE, &chan_cfg);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to config ADC channel: %s", esp_err_to_name(ret));
        adc_oneshot_del_unit(s_adc_handle);
        s_adc_handle = NULL;
        return ret;
    }

    // Try to create calibration handle
#if ADC_CALI_SCHEME_CURVE_FITTING_SUPPORTED
    adc_cali_curve_fitting_config_t cali_cfg = {
        .unit_id = ADC_UNIT_VOLTAGE,
        .chan = ADC_CHANNEL_VOLTAGE,
        .atten = ADC_ATTEN_VOLTAGE,
        .bitwidth = ADC_BITWIDTH_12,
    };
    ret = adc_cali_create_scheme_curve_fitting(&cali_cfg, &s_cali_handle);
#elif ADC_CALI_SCHEME_LINE_FITTING_SUPPORTED
    adc_cali_line_fitting_config_t cali_cfg = {
        .unit_id = ADC_UNIT_VOLTAGE,
        .atten = ADC_ATTEN_VOLTAGE,
        .bitwidth = ADC_BITWIDTH_12,
    };
    ret = adc_cali_create_scheme_line_fitting(&cali_cfg, &s_cali_handle);
#else
    ret = ESP_ERR_NOT_SUPPORTED;
#endif

    if (ret == ESP_OK) {
        s_calibrated = true;
        ESP_LOGI(TAG, "ADC calibration enabled");
    } else {
        ESP_LOGW(TAG, "ADC calibration not available, using raw values");
        s_calibrated = false;
    }

    s_initialized = true;
    ESP_LOGI(TAG, "ADC initialized on GPIO%d (channel %d)",
             PIN_VOLTAGE_SENSE, ADC_CHANNEL_VOLTAGE);
    return ESP_OK;
}

esp_err_t hal_adc_deinit(void)
{
    if (!s_initialized) {
        return ESP_OK;
    }

    if (s_cali_handle) {
#if ADC_CALI_SCHEME_CURVE_FITTING_SUPPORTED
        adc_cali_delete_scheme_curve_fitting(s_cali_handle);
#elif ADC_CALI_SCHEME_LINE_FITTING_SUPPORTED
        adc_cali_delete_scheme_line_fitting(s_cali_handle);
#endif
        s_cali_handle = NULL;
    }

    if (s_adc_handle) {
        adc_oneshot_del_unit(s_adc_handle);
        s_adc_handle = NULL;
    }

    s_initialized = false;
    s_calibrated = false;
    return ESP_OK;
}

esp_err_t hal_adc_read_raw(int *raw)
{
    if (!s_initialized || !raw) {
        return ESP_ERR_INVALID_STATE;
    }

    return adc_oneshot_read(s_adc_handle, ADC_CHANNEL_VOLTAGE, raw);
}

esp_err_t hal_adc_read_voltage(float *voltage)
{
    if (!s_initialized || !voltage) {
        return ESP_ERR_INVALID_STATE;
    }

    int raw;
    esp_err_t ret = adc_oneshot_read(s_adc_handle, ADC_CHANNEL_VOLTAGE, &raw);
    if (ret != ESP_OK) {
        return ret;
    }

    float adc_voltage;
    if (s_calibrated && s_cali_handle) {
        int mv;
        ret = adc_cali_raw_to_voltage(s_cali_handle, raw, &mv);
        if (ret == ESP_OK) {
            adc_voltage = mv / 1000.0f;
        } else {
            // Fallback to uncalibrated
            adc_voltage = (raw / 4095.0f) * 3.3f;
        }
    } else {
        // Uncalibrated linear conversion
        adc_voltage = (raw / 4095.0f) * 3.3f;
    }

    // Apply voltage divider ratio to get battery voltage
    *voltage = adc_voltage * VOLTAGE_DIVIDER_RATIO;
    return ESP_OK;
}

esp_err_t hal_adc_read_voltage_avg(float *voltage, int samples)
{
    if (!s_initialized || !voltage) {
        return ESP_ERR_INVALID_STATE;
    }

    if (samples < 1) samples = 1;
    if (samples > 64) samples = 64;

    float sum = 0;
    int valid_samples = 0;

    for (int i = 0; i < samples; i++) {
        float v;
        if (hal_adc_read_voltage(&v) == ESP_OK) {
            sum += v;
            valid_samples++;
        }
    }

    if (valid_samples == 0) {
        return ESP_FAIL;
    }

    *voltage = sum / valid_samples;
    return ESP_OK;
}
```

---

### T023: Create NVS HAL Header and Implementation

- **Description:** Define and implement NVS wrapper for settings
- **Input:** None
- **Output:**
  - `baroness-pukk/main/hal/hal_nvs.h`
  - `baroness-pukk/main/hal/hal_nvs.cpp`
- **Commands:** None (file creation)
- **Validation:** Can store/retrieve settings
- **Blockers:** None

**File Content (hal_nvs.h):**
```c
#ifndef HAL_NVS_H
#define HAL_NVS_H

#include "esp_err.h"
#include <stdint.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

// Namespace for Pukk settings
#define NVS_NAMESPACE           "pukk"

// Key names
#define NVS_KEY_WHEEL_CIRC      "wheel_circ"
#define NVS_KEY_PULSES_REV      "pulses_rev"
#define NVS_KEY_ENGINE_CYL      "engine_cyl"
#define NVS_KEY_ENGINE_STROKES  "engine_str"
#define NVS_KEY_REDLINE         "redline"
#define NVS_KEY_THEME           "theme"
#define NVS_KEY_BRIGHTNESS      "brightness"
#define NVS_KEY_TRIP_A          "trip_a"
#define NVS_KEY_TRIP_B          "trip_b"
#define NVS_KEY_CLOCK_12H       "clock_12h"

/**
 * @brief Initialize NVS handle
 * @return ESP_OK on success
 */
esp_err_t hal_nvs_init(void);

/**
 * @brief Close NVS handle
 */
void hal_nvs_deinit(void);

/**
 * @brief Write uint8_t value to NVS
 * @param key Key name
 * @param value Value to write
 * @return ESP_OK on success
 */
esp_err_t hal_nvs_write_u8(const char *key, uint8_t value);

/**
 * @brief Read uint8_t value from NVS
 * @param key Key name
 * @param value Pointer to store value
 * @param default_val Default value if key not found
 * @return ESP_OK on success, ESP_ERR_NVS_NOT_FOUND if key not found (default returned)
 */
esp_err_t hal_nvs_read_u8(const char *key, uint8_t *value, uint8_t default_val);

/**
 * @brief Write uint16_t value to NVS
 * @param key Key name
 * @param value Value to write
 * @return ESP_OK on success
 */
esp_err_t hal_nvs_write_u16(const char *key, uint16_t value);

/**
 * @brief Read uint16_t value from NVS
 * @param key Key name
 * @param value Pointer to store value
 * @param default_val Default value if key not found
 * @return ESP_OK on success
 */
esp_err_t hal_nvs_read_u16(const char *key, uint16_t *value, uint16_t default_val);

/**
 * @brief Write uint32_t value to NVS
 * @param key Key name
 * @param value Value to write
 * @return ESP_OK on success
 */
esp_err_t hal_nvs_write_u32(const char *key, uint32_t value);

/**
 * @brief Read uint32_t value from NVS
 * @param key Key name
 * @param value Pointer to store value
 * @param default_val Default value if key not found
 * @return ESP_OK on success
 */
esp_err_t hal_nvs_read_u32(const char *key, uint32_t *value, uint32_t default_val);

/**
 * @brief Write blob data to NVS
 * @param key Key name
 * @param data Data buffer
 * @param len Data length
 * @return ESP_OK on success
 */
esp_err_t hal_nvs_write_blob(const char *key, const void *data, size_t len);

/**
 * @brief Read blob data from NVS
 * @param key Key name
 * @param data Buffer to store data
 * @param len Pointer to length (input: buffer size, output: actual size)
 * @return ESP_OK on success
 */
esp_err_t hal_nvs_read_blob(const char *key, void *data, size_t *len);

/**
 * @brief Erase a key from NVS
 * @param key Key name
 * @return ESP_OK on success
 */
esp_err_t hal_nvs_erase_key(const char *key);

/**
 * @brief Erase all keys in namespace
 * @return ESP_OK on success
 */
esp_err_t hal_nvs_erase_all(void);

/**
 * @brief Commit pending writes to flash
 * @return ESP_OK on success
 */
esp_err_t hal_nvs_commit(void);

#ifdef __cplusplus
}
#endif

#endif // HAL_NVS_H
```

**File Content (hal_nvs.cpp):**
```cpp
#include "hal_nvs.h"
#include "nvs_flash.h"
#include "nvs.h"
#include "esp_log.h"

static const char *TAG = "hal_nvs";
static nvs_handle_t s_nvs_handle = 0;
static bool s_initialized = false;

esp_err_t hal_nvs_init(void)
{
    if (s_initialized) {
        return ESP_OK;
    }

    esp_err_t ret = nvs_open(NVS_NAMESPACE, NVS_READWRITE, &s_nvs_handle);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to open NVS namespace '%s': %s",
                 NVS_NAMESPACE, esp_err_to_name(ret));
        return ret;
    }

    s_initialized = true;
    ESP_LOGI(TAG, "NVS initialized with namespace '%s'", NVS_NAMESPACE);
    return ESP_OK;
}

void hal_nvs_deinit(void)
{
    if (s_initialized && s_nvs_handle) {
        nvs_close(s_nvs_handle);
        s_nvs_handle = 0;
        s_initialized = false;
    }
}

esp_err_t hal_nvs_write_u8(const char *key, uint8_t value)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;
    esp_err_t ret = nvs_set_u8(s_nvs_handle, key, value);
    if (ret == ESP_OK) {
        ret = nvs_commit(s_nvs_handle);
    }
    return ret;
}

esp_err_t hal_nvs_read_u8(const char *key, uint8_t *value, uint8_t default_val)
{
    if (!s_initialized || !value) return ESP_ERR_INVALID_STATE;
    esp_err_t ret = nvs_get_u8(s_nvs_handle, key, value);
    if (ret == ESP_ERR_NVS_NOT_FOUND) {
        *value = default_val;
    }
    return ret;
}

esp_err_t hal_nvs_write_u16(const char *key, uint16_t value)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;
    esp_err_t ret = nvs_set_u16(s_nvs_handle, key, value);
    if (ret == ESP_OK) {
        ret = nvs_commit(s_nvs_handle);
    }
    return ret;
}

esp_err_t hal_nvs_read_u16(const char *key, uint16_t *value, uint16_t default_val)
{
    if (!s_initialized || !value) return ESP_ERR_INVALID_STATE;
    esp_err_t ret = nvs_get_u16(s_nvs_handle, key, value);
    if (ret == ESP_ERR_NVS_NOT_FOUND) {
        *value = default_val;
    }
    return ret;
}

esp_err_t hal_nvs_write_u32(const char *key, uint32_t value)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;
    esp_err_t ret = nvs_set_u32(s_nvs_handle, key, value);
    if (ret == ESP_OK) {
        ret = nvs_commit(s_nvs_handle);
    }
    return ret;
}

esp_err_t hal_nvs_read_u32(const char *key, uint32_t *value, uint32_t default_val)
{
    if (!s_initialized || !value) return ESP_ERR_INVALID_STATE;
    esp_err_t ret = nvs_get_u32(s_nvs_handle, key, value);
    if (ret == ESP_ERR_NVS_NOT_FOUND) {
        *value = default_val;
    }
    return ret;
}

esp_err_t hal_nvs_write_blob(const char *key, const void *data, size_t len)
{
    if (!s_initialized || !data) return ESP_ERR_INVALID_STATE;
    esp_err_t ret = nvs_set_blob(s_nvs_handle, key, data, len);
    if (ret == ESP_OK) {
        ret = nvs_commit(s_nvs_handle);
    }
    return ret;
}

esp_err_t hal_nvs_read_blob(const char *key, void *data, size_t *len)
{
    if (!s_initialized || !data || !len) return ESP_ERR_INVALID_STATE;
    return nvs_get_blob(s_nvs_handle, key, data, len);
}

esp_err_t hal_nvs_erase_key(const char *key)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;
    esp_err_t ret = nvs_erase_key(s_nvs_handle, key);
    if (ret == ESP_OK) {
        ret = nvs_commit(s_nvs_handle);
    }
    return ret;
}

esp_err_t hal_nvs_erase_all(void)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;
    esp_err_t ret = nvs_erase_all(s_nvs_handle);
    if (ret == ESP_OK) {
        ret = nvs_commit(s_nvs_handle);
    }
    return ret;
}

esp_err_t hal_nvs_commit(void)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;
    return nvs_commit(s_nvs_handle);
}
```

---

### T024: HAL Build Test

- **Description:** Verify all HAL components compile
- **Input:** All HAL files (T012-T023)
- **Output:** Successful build
- **Commands:**
```bash
cd baroness-pukk
idf.py build
```
- **Validation:** Exit code 0, all HAL files compiled
- **Blockers:** T012-T023

---

## Phase 3: Sensor Processing Layer

---

### T025: Create Speed Sensor Module

- **Description:** Convert pulse frequency to km/h with filtering
- **Input:** hal_pcnt.h, board_config.h
- **Output:**
  - `baroness-pukk/main/sensors/speed_sensor.h`
  - `baroness-pukk/main/sensors/speed_sensor.cpp`
- **Commands:** None (file creation)
- **Validation:** Calculates speed from frequency
- **Blockers:** T016, T017

**File Content (speed_sensor.h):**
```c
#ifndef SPEED_SENSOR_H
#define SPEED_SENSOR_H

#include "esp_err.h"
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Initialize speed sensor
 * @param wheel_circumference_mm Wheel circumference in millimeters
 * @param pulses_per_rev Number of pulses per wheel revolution
 * @return ESP_OK on success
 */
esp_err_t speed_sensor_init(uint16_t wheel_circumference_mm, uint8_t pulses_per_rev);

/**
 * @brief Update speed calculation (call at SPEED_UPDATE_HZ)
 * @return ESP_OK on success
 */
esp_err_t speed_sensor_update(void);

/**
 * @brief Get current speed in km/h
 * @return Speed in km/h (0-999)
 */
uint16_t speed_sensor_get_kmh(void);

/**
 * @brief Get current speed as float for precision
 * @return Speed in km/h with decimals
 */
float speed_sensor_get_kmh_float(void);

/**
 * @brief Get accumulated distance since init
 * @return Distance in meters
 */
uint32_t speed_sensor_get_distance_m(void);

/**
 * @brief Get accumulated distance in decimeters (100m units)
 * @return Distance in 100m units for odometer
 */
uint32_t speed_sensor_get_distance_dm(void);

/**
 * @brief Reset accumulated distance
 */
void speed_sensor_reset_distance(void);

/**
 * @brief Update configuration
 * @param wheel_circumference_mm New wheel circumference
 * @param pulses_per_rev New pulses per revolution
 */
void speed_sensor_set_config(uint16_t wheel_circumference_mm, uint8_t pulses_per_rev);

#ifdef __cplusplus
}
#endif

#endif // SPEED_SENSOR_H
```

**File Content (speed_sensor.cpp):**
```cpp
#include "speed_sensor.h"
#include "signal_filter.h"
#include "hal_pcnt.h"
#include "board_config.h"
#include "esp_log.h"
#include "esp_timer.h"

static const char *TAG = "speed_sensor";

static uint16_t s_wheel_circ_mm = DEFAULT_WHEEL_CIRCUMFERENCE_MM;
static uint8_t s_pulses_per_rev = DEFAULT_PULSES_PER_REV;
static float s_current_speed_kmh = 0.0f;
static uint32_t s_distance_mm = 0;
static int64_t s_last_update_us = 0;
static EMAFilter s_speed_filter(0.3f);  // Alpha = 0.3 for smoothing
static bool s_initialized = false;

esp_err_t speed_sensor_init(uint16_t wheel_circumference_mm, uint8_t pulses_per_rev)
{
    s_wheel_circ_mm = wheel_circumference_mm;
    s_pulses_per_rev = pulses_per_rev > 0 ? pulses_per_rev : 1;
    s_current_speed_kmh = 0.0f;
    s_distance_mm = 0;
    s_last_update_us = esp_timer_get_time();
    s_speed_filter.reset();
    s_initialized = true;

    ESP_LOGI(TAG, "Speed sensor initialized: wheel=%dmm, pulses/rev=%d",
             s_wheel_circ_mm, s_pulses_per_rev);
    return ESP_OK;
}

esp_err_t speed_sensor_update(void)
{
    if (!s_initialized) {
        return ESP_ERR_INVALID_STATE;
    }

    int64_t now_us = esp_timer_get_time();
    int64_t elapsed_us = now_us - s_last_update_us;

    if (elapsed_us < 1000) {  // Minimum 1ms
        return ESP_OK;
    }

    float freq_hz;
    esp_err_t ret = hal_pcnt_get_speed_freq(&freq_hz);
    if (ret != ESP_OK) {
        return ret;
    }

    // Calculate raw speed: speed_kmh = (freq * circ * 3.6) / (pulses * 1000)
    // Simplified: speed_kmh = freq * circ * 0.0036 / pulses
    float raw_speed = (freq_hz * s_wheel_circ_mm * 0.0036f) / s_pulses_per_rev;

    // Apply EMA filter
    s_current_speed_kmh = s_speed_filter.update(raw_speed);

    // Clamp to valid range
    if (s_current_speed_kmh < 0.5f) {
        s_current_speed_kmh = 0.0f;  // Noise floor
    } else if (s_current_speed_kmh > 999.0f) {
        s_current_speed_kmh = 999.0f;
    }

    // Accumulate distance based on pulse count
    int32_t pulses;
    if (hal_pcnt_get_speed_count(&pulses) == ESP_OK && pulses > 0) {
        // distance_mm = pulses * circ / pulses_per_rev
        uint32_t distance_increment = (pulses * s_wheel_circ_mm) / s_pulses_per_rev;
        s_distance_mm += distance_increment;
    }

    s_last_update_us = now_us;
    return ESP_OK;
}

uint16_t speed_sensor_get_kmh(void)
{
    return (uint16_t)(s_current_speed_kmh + 0.5f);  // Round to nearest
}

float speed_sensor_get_kmh_float(void)
{
    return s_current_speed_kmh;
}

uint32_t speed_sensor_get_distance_m(void)
{
    return s_distance_mm / 1000;
}

uint32_t speed_sensor_get_distance_dm(void)
{
    return s_distance_mm / 100000;  // 100m units (decimeters of km)
}

void speed_sensor_reset_distance(void)
{
    s_distance_mm = 0;
}

void speed_sensor_set_config(uint16_t wheel_circumference_mm, uint8_t pulses_per_rev)
{
    s_wheel_circ_mm = wheel_circumference_mm;
    s_pulses_per_rev = pulses_per_rev > 0 ? pulses_per_rev : 1;
    ESP_LOGI(TAG, "Speed sensor config updated: wheel=%dmm, pulses/rev=%d",
             s_wheel_circ_mm, s_pulses_per_rev);
}
```

---

### T026: Create Tach Sensor Module

- **Description:** Convert pulse frequency to RPM with engine config
- **Input:** hal_pcnt.h, board_config.h
- **Output:**
  - `baroness-pukk/main/sensors/tach_sensor.h`
  - `baroness-pukk/main/sensors/tach_sensor.cpp`
- **Commands:** None (file creation)
- **Validation:** Calculates RPM from frequency
- **Blockers:** T016, T017

**File Content (tach_sensor.h):**
```c
#ifndef TACH_SENSOR_H
#define TACH_SENSOR_H

#include "esp_err.h"
#include <stdint.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Initialize tachometer sensor
 * @param cylinders Number of engine cylinders
 * @param strokes Number of strokes (2 or 4)
 * @param redline_rpm Redline RPM for alerts
 * @return ESP_OK on success
 */
esp_err_t tach_sensor_init(uint8_t cylinders, uint8_t strokes, uint16_t redline_rpm);

/**
 * @brief Update RPM calculation (call at TACH_UPDATE_HZ)
 * @return ESP_OK on success
 */
esp_err_t tach_sensor_update(void);

/**
 * @brief Get current RPM
 * @return RPM (0-20000)
 */
uint16_t tach_sensor_get_rpm(void);

/**
 * @brief Get current RPM as float for precision
 * @return RPM with decimals
 */
float tach_sensor_get_rpm_float(void);

/**
 * @brief Check if RPM is at or above redline
 * @return true if at redline
 */
bool tach_sensor_is_redline(void);

/**
 * @brief Get percentage of redline (0-100+)
 * @return Percentage of redline RPM
 */
uint8_t tach_sensor_get_redline_percent(void);

/**
 * @brief Update configuration
 * @param cylinders Number of cylinders
 * @param strokes Number of strokes
 * @param redline_rpm New redline RPM
 */
void tach_sensor_set_config(uint8_t cylinders, uint8_t strokes, uint16_t redline_rpm);

/**
 * @brief Get configured redline RPM
 * @return Redline RPM
 */
uint16_t tach_sensor_get_redline(void);

#ifdef __cplusplus
}
#endif

#endif // TACH_SENSOR_H
```

**File Content (tach_sensor.cpp):**
```cpp
#include "tach_sensor.h"
#include "signal_filter.h"
#include "hal_pcnt.h"
#include "board_config.h"
#include "esp_log.h"
#include "esp_timer.h"

static const char *TAG = "tach_sensor";

static uint8_t s_cylinders = DEFAULT_ENGINE_CYLINDERS;
static uint8_t s_strokes = DEFAULT_ENGINE_STROKES;
static uint8_t s_pulses_per_rev = 2;  // Calculated from cyl/strokes
static uint16_t s_redline_rpm = DEFAULT_REDLINE_RPM;
static float s_current_rpm = 0.0f;
static int64_t s_last_update_us = 0;
static EMAFilter s_rpm_filter(0.4f);  // Alpha = 0.4 for responsiveness
static bool s_initialized = false;

static void calculate_pulses_per_rev(void)
{
    // For ignition-based tach:
    // 4-stroke: pulses_per_rev = cylinders / 2
    // 2-stroke: pulses_per_rev = cylinders
    if (s_strokes == 4) {
        s_pulses_per_rev = s_cylinders / 2;
    } else {
        s_pulses_per_rev = s_cylinders;
    }
    if (s_pulses_per_rev < 1) s_pulses_per_rev = 1;
}

esp_err_t tach_sensor_init(uint8_t cylinders, uint8_t strokes, uint16_t redline_rpm)
{
    s_cylinders = cylinders > 0 ? cylinders : DEFAULT_ENGINE_CYLINDERS;
    s_strokes = (strokes == 2 || strokes == 4) ? strokes : DEFAULT_ENGINE_STROKES;
    s_redline_rpm = redline_rpm > 0 ? redline_rpm : DEFAULT_REDLINE_RPM;

    calculate_pulses_per_rev();

    s_current_rpm = 0.0f;
    s_last_update_us = esp_timer_get_time();
    s_rpm_filter.reset();
    s_initialized = true;

    ESP_LOGI(TAG, "Tach initialized: %d-cyl %d-stroke, pulses/rev=%d, redline=%d",
             s_cylinders, s_strokes, s_pulses_per_rev, s_redline_rpm);
    return ESP_OK;
}

esp_err_t tach_sensor_update(void)
{
    if (!s_initialized) {
        return ESP_ERR_INVALID_STATE;
    }

    int64_t now_us = esp_timer_get_time();
    int64_t elapsed_us = now_us - s_last_update_us;

    if (elapsed_us < 1000) {  // Minimum 1ms
        return ESP_OK;
    }

    float freq_hz;
    esp_err_t ret = hal_pcnt_get_tach_freq(&freq_hz);
    if (ret != ESP_OK) {
        return ret;
    }

    // RPM = (freq_hz * 60) / pulses_per_rev
    float raw_rpm = (freq_hz * 60.0f) / s_pulses_per_rev;

    // Apply EMA filter
    s_current_rpm = s_rpm_filter.update(raw_rpm);

    // Clamp to valid range
    if (s_current_rpm < 50.0f) {
        s_current_rpm = 0.0f;  // Noise floor
    } else if (s_current_rpm > DEFAULT_TACH_MAX_RPM) {
        s_current_rpm = DEFAULT_TACH_MAX_RPM;
    }

    s_last_update_us = now_us;
    return ESP_OK;
}

uint16_t tach_sensor_get_rpm(void)
{
    return (uint16_t)(s_current_rpm + 0.5f);  // Round to nearest
}

float tach_sensor_get_rpm_float(void)
{
    return s_current_rpm;
}

bool tach_sensor_is_redline(void)
{
    return s_current_rpm >= s_redline_rpm;
}

uint8_t tach_sensor_get_redline_percent(void)
{
    if (s_redline_rpm == 0) return 0;
    uint32_t percent = (uint32_t)(s_current_rpm * 100) / s_redline_rpm;
    return percent > 255 ? 255 : (uint8_t)percent;
}

void tach_sensor_set_config(uint8_t cylinders, uint8_t strokes, uint16_t redline_rpm)
{
    s_cylinders = cylinders > 0 ? cylinders : DEFAULT_ENGINE_CYLINDERS;
    s_strokes = (strokes == 2 || strokes == 4) ? strokes : DEFAULT_ENGINE_STROKES;
    s_redline_rpm = redline_rpm > 0 ? redline_rpm : DEFAULT_REDLINE_RPM;
    calculate_pulses_per_rev();
    ESP_LOGI(TAG, "Tach config updated: %d-cyl %d-stroke, pulses/rev=%d, redline=%d",
             s_cylinders, s_strokes, s_pulses_per_rev, s_redline_rpm);
}

uint16_t tach_sensor_get_redline(void)
{
    return s_redline_rpm;
}
```

---

### T027: Create Signal Filter Module

- **Description:** Implement EMA filter for smoothing sensor data
- **Input:** None
- **Output:**
  - `baroness-pukk/main/sensors/signal_filter.h`
  - `baroness-pukk/main/sensors/signal_filter.cpp`
- **Commands:** None (file creation)
- **Validation:** Filter smooths noisy input
- **Blockers:** None

**File Content (signal_filter.h):**
```cpp
#ifndef SIGNAL_FILTER_H
#define SIGNAL_FILTER_H

#include <stdint.h>

/**
 * @brief Exponential Moving Average (EMA) Filter
 *
 * EMA formula: output = alpha * input + (1 - alpha) * previous_output
 * - Alpha closer to 1.0 = more responsive, less smoothing
 * - Alpha closer to 0.0 = slower response, more smoothing
 */
class EMAFilter {
public:
    /**
     * @brief Construct filter with given smoothing factor
     * @param alpha Smoothing factor (0.0 to 1.0)
     */
    explicit EMAFilter(float alpha = 0.3f);

    /**
     * @brief Update filter with new input value
     * @param input New input value
     * @return Filtered output value
     */
    float update(float input);

    /**
     * @brief Get current filtered value without updating
     * @return Current filtered value
     */
    float get(void) const;

    /**
     * @brief Reset filter to initial state
     */
    void reset(void);

    /**
     * @brief Set new alpha value
     * @param alpha New smoothing factor (0.0 to 1.0)
     */
    void setAlpha(float alpha);

    /**
     * @brief Get current alpha value
     * @return Alpha value
     */
    float getAlpha(void) const;

private:
    float m_alpha;
    float m_output;
    bool m_initialized;
};

/**
 * @brief Simple Moving Average Filter
 *
 * Averages the last N samples for smoothing.
 */
template<uint8_t N>
class SMAFilter {
public:
    SMAFilter() : m_index(0), m_sum(0), m_count(0) {
        for (uint8_t i = 0; i < N; i++) {
            m_buffer[i] = 0;
        }
    }

    float update(float input) {
        // Subtract oldest value from sum
        m_sum -= m_buffer[m_index];
        // Add new value
        m_buffer[m_index] = input;
        m_sum += input;
        // Advance circular index
        m_index = (m_index + 1) % N;
        // Track how many samples we have
        if (m_count < N) m_count++;
        // Return average
        return m_sum / m_count;
    }

    float get(void) const {
        return m_count > 0 ? m_sum / m_count : 0;
    }

    void reset(void) {
        m_index = 0;
        m_sum = 0;
        m_count = 0;
        for (uint8_t i = 0; i < N; i++) {
            m_buffer[i] = 0;
        }
    }

private:
    float m_buffer[N];
    uint8_t m_index;
    float m_sum;
    uint8_t m_count;
};

/**
 * @brief Median Filter (3-sample)
 *
 * Returns median of last 3 samples for spike rejection.
 */
class MedianFilter3 {
public:
    MedianFilter3();

    float update(float input);
    float get(void) const;
    void reset(void);

private:
    float m_samples[3];
    uint8_t m_index;
    float m_output;
    bool m_initialized;
};

#endif // SIGNAL_FILTER_H
```

**File Content (signal_filter.cpp):**
```cpp
#include "signal_filter.h"

// =============================================================================
// EMAFilter Implementation
// =============================================================================

EMAFilter::EMAFilter(float alpha)
    : m_alpha(alpha), m_output(0), m_initialized(false)
{
    if (m_alpha < 0.0f) m_alpha = 0.0f;
    if (m_alpha > 1.0f) m_alpha = 1.0f;
}

float EMAFilter::update(float input)
{
    if (!m_initialized) {
        m_output = input;
        m_initialized = true;
    } else {
        m_output = m_alpha * input + (1.0f - m_alpha) * m_output;
    }
    return m_output;
}

float EMAFilter::get(void) const
{
    return m_output;
}

void EMAFilter::reset(void)
{
    m_output = 0;
    m_initialized = false;
}

void EMAFilter::setAlpha(float alpha)
{
    if (alpha < 0.0f) alpha = 0.0f;
    if (alpha > 1.0f) alpha = 1.0f;
    m_alpha = alpha;
}

float EMAFilter::getAlpha(void) const
{
    return m_alpha;
}

// =============================================================================
// MedianFilter3 Implementation
// =============================================================================

MedianFilter3::MedianFilter3()
    : m_index(0), m_output(0), m_initialized(false)
{
    m_samples[0] = m_samples[1] = m_samples[2] = 0;
}

float MedianFilter3::update(float input)
{
    m_samples[m_index] = input;
    m_index = (m_index + 1) % 3;

    if (!m_initialized && m_index == 0) {
        m_initialized = true;
    }

    // Find median of 3 values
    float a = m_samples[0];
    float b = m_samples[1];
    float c = m_samples[2];

    if (a <= b) {
        if (b <= c) {
            m_output = b;  // a <= b <= c
        } else if (a <= c) {
            m_output = c;  // a <= c < b
        } else {
            m_output = a;  // c < a <= b
        }
    } else {
        if (a <= c) {
            m_output = a;  // b < a <= c
        } else if (b <= c) {
            m_output = c;  // b <= c < a
        } else {
            m_output = b;  // c < b < a
        }
    }

    return m_output;
}

float MedianFilter3::get(void) const
{
    return m_output;
}

void MedianFilter3::reset(void)
{
    m_samples[0] = m_samples[1] = m_samples[2] = 0;
    m_index = 0;
    m_output = 0;
    m_initialized = false;
}
```

---

## Phase 4: State Management Layer

---

### T028: Create Vehicle State Module

- **Description:** Thread-safe state container for all vehicle data
- **Input:** FreeRTOS
- **Output:**
  - `baroness-pukk/main/state/vehicle_state.h`
  - `baroness-pukk/main/state/vehicle_state.cpp`
- **Commands:** None (file creation)
- **Validation:** Thread-safe access to state
- **Blockers:** None

**File Content (vehicle_state.h):**
```c
#ifndef VEHICLE_STATE_H
#define VEHICLE_STATE_H

#include "esp_err.h"
#include <stdint.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Vehicle state data structure
 */
typedef struct {
    // Motion data
    uint16_t speed_kmh;         // Current speed (0-999)
    uint16_t rpm;               // Engine RPM (0-20000)

    // Distance tracking (100m units)
    uint32_t odometer_dm;       // Total distance
    uint32_t trip_a_dm;         // Trip A
    uint32_t trip_b_dm;         // Trip B

    // Electrical
    float voltage;              // Battery voltage

    // Indicators
    bool high_beam;             // High beam active
    bool neutral;               // Neutral engaged
    bool left_turn;             // Left turn signal
    bool right_turn;            // Right turn signal
    bool temp_warning;          // Temperature warning

    // Time
    uint8_t hour;               // Current hour (0-23)
    uint8_t minute;             // Current minute (0-59)

    // Display
    uint8_t theme_index;        // Active theme (0-4)
    uint8_t brightness;         // Display brightness (0-100)
} vehicle_state_t;

/**
 * @brief Initialize vehicle state module
 * @return ESP_OK on success
 */
esp_err_t vehicle_state_init(void);

/**
 * @brief Get a copy of current vehicle state (thread-safe)
 * @param state Pointer to store state copy
 * @return ESP_OK on success
 */
esp_err_t vehicle_state_get(vehicle_state_t *state);

/**
 * @brief Update speed value (thread-safe)
 */
void vehicle_state_set_speed(uint16_t speed_kmh);

/**
 * @brief Update RPM value (thread-safe)
 */
void vehicle_state_set_rpm(uint16_t rpm);

/**
 * @brief Update odometer value (thread-safe)
 */
void vehicle_state_set_odometer(uint32_t odometer_dm);

/**
 * @brief Update trip A value (thread-safe)
 */
void vehicle_state_set_trip_a(uint32_t trip_dm);

/**
 * @brief Update trip B value (thread-safe)
 */
void vehicle_state_set_trip_b(uint32_t trip_dm);

/**
 * @brief Update voltage value (thread-safe)
 */
void vehicle_state_set_voltage(float voltage);

/**
 * @brief Update indicator states (thread-safe)
 */
void vehicle_state_set_indicators(bool high_beam, bool neutral,
                                   bool left_turn, bool right_turn,
                                   bool temp_warning);

/**
 * @brief Update time (thread-safe)
 */
void vehicle_state_set_time(uint8_t hour, uint8_t minute);

/**
 * @brief Update theme index (thread-safe)
 */
void vehicle_state_set_theme(uint8_t theme_index);

/**
 * @brief Update brightness (thread-safe)
 */
void vehicle_state_set_brightness(uint8_t brightness);

/**
 * @brief Reset trip A to zero
 */
void vehicle_state_reset_trip_a(void);

/**
 * @brief Reset trip B to zero
 */
void vehicle_state_reset_trip_b(void);

#ifdef __cplusplus
}
#endif

#endif // VEHICLE_STATE_H
```

**File Content (vehicle_state.cpp):**
```cpp
#include "vehicle_state.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "esp_log.h"
#include <string.h>

static const char *TAG = "vehicle_state";

static vehicle_state_t s_state = {};
static SemaphoreHandle_t s_mutex = NULL;
static bool s_initialized = false;

esp_err_t vehicle_state_init(void)
{
    if (s_initialized) {
        return ESP_OK;
    }

    s_mutex = xSemaphoreCreateMutex();
    if (s_mutex == NULL) {
        ESP_LOGE(TAG, "Failed to create mutex");
        return ESP_ERR_NO_MEM;
    }

    // Initialize to defaults
    memset(&s_state, 0, sizeof(s_state));
    s_state.brightness = 100;

    s_initialized = true;
    ESP_LOGI(TAG, "Vehicle state initialized");
    return ESP_OK;
}

esp_err_t vehicle_state_get(vehicle_state_t *state)
{
    if (!s_initialized || !state) {
        return ESP_ERR_INVALID_STATE;
    }

    if (xSemaphoreTake(s_mutex, pdMS_TO_TICKS(100)) == pdTRUE) {
        memcpy(state, &s_state, sizeof(vehicle_state_t));
        xSemaphoreGive(s_mutex);
        return ESP_OK;
    }

    return ESP_ERR_TIMEOUT;
}

void vehicle_state_set_speed(uint16_t speed_kmh)
{
    if (!s_initialized) return;
    if (xSemaphoreTake(s_mutex, pdMS_TO_TICKS(10)) == pdTRUE) {
        s_state.speed_kmh = speed_kmh;
        xSemaphoreGive(s_mutex);
    }
}

void vehicle_state_set_rpm(uint16_t rpm)
{
    if (!s_initialized) return;
    if (xSemaphoreTake(s_mutex, pdMS_TO_TICKS(10)) == pdTRUE) {
        s_state.rpm = rpm;
        xSemaphoreGive(s_mutex);
    }
}

void vehicle_state_set_odometer(uint32_t odometer_dm)
{
    if (!s_initialized) return;
    if (xSemaphoreTake(s_mutex, pdMS_TO_TICKS(10)) == pdTRUE) {
        s_state.odometer_dm = odometer_dm;
        xSemaphoreGive(s_mutex);
    }
}

void vehicle_state_set_trip_a(uint32_t trip_dm)
{
    if (!s_initialized) return;
    if (xSemaphoreTake(s_mutex, pdMS_TO_TICKS(10)) == pdTRUE) {
        s_state.trip_a_dm = trip_dm;
        xSemaphoreGive(s_mutex);
    }
}

void vehicle_state_set_trip_b(uint32_t trip_dm)
{
    if (!s_initialized) return;
    if (xSemaphoreTake(s_mutex, pdMS_TO_TICKS(10)) == pdTRUE) {
        s_state.trip_b_dm = trip_dm;
        xSemaphoreGive(s_mutex);
    }
}

void vehicle_state_set_voltage(float voltage)
{
    if (!s_initialized) return;
    if (xSemaphoreTake(s_mutex, pdMS_TO_TICKS(10)) == pdTRUE) {
        s_state.voltage = voltage;
        xSemaphoreGive(s_mutex);
    }
}

void vehicle_state_set_indicators(bool high_beam, bool neutral,
                                   bool left_turn, bool right_turn,
                                   bool temp_warning)
{
    if (!s_initialized) return;
    if (xSemaphoreTake(s_mutex, pdMS_TO_TICKS(10)) == pdTRUE) {
        s_state.high_beam = high_beam;
        s_state.neutral = neutral;
        s_state.left_turn = left_turn;
        s_state.right_turn = right_turn;
        s_state.temp_warning = temp_warning;
        xSemaphoreGive(s_mutex);
    }
}

void vehicle_state_set_time(uint8_t hour, uint8_t minute)
{
    if (!s_initialized) return;
    if (xSemaphoreTake(s_mutex, pdMS_TO_TICKS(10)) == pdTRUE) {
        s_state.hour = hour;
        s_state.minute = minute;
        xSemaphoreGive(s_mutex);
    }
}

void vehicle_state_set_theme(uint8_t theme_index)
{
    if (!s_initialized) return;
    if (xSemaphoreTake(s_mutex, pdMS_TO_TICKS(10)) == pdTRUE) {
        s_state.theme_index = theme_index;
        xSemaphoreGive(s_mutex);
    }
}

void vehicle_state_set_brightness(uint8_t brightness)
{
    if (!s_initialized) return;
    if (xSemaphoreTake(s_mutex, pdMS_TO_TICKS(10)) == pdTRUE) {
        s_state.brightness = brightness > 100 ? 100 : brightness;
        xSemaphoreGive(s_mutex);
    }
}

void vehicle_state_reset_trip_a(void)
{
    vehicle_state_set_trip_a(0);
}

void vehicle_state_reset_trip_b(void)
{
    vehicle_state_set_trip_b(0);
}
```

---

### T029: Create Settings Module

- **Description:** Persistent settings storage with NVS backend
- **Input:** hal_nvs.h
- **Output:**
  - `baroness-pukk/main/state/settings.h`
  - `baroness-pukk/main/state/settings.cpp`
- **Commands:** None (file creation)
- **Validation:** Settings persist across reboots
- **Blockers:** T023

**File Content (settings.h):**
```c
#ifndef SETTINGS_H
#define SETTINGS_H

#include "esp_err.h"
#include <stdint.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Application settings structure
 */
typedef struct {
    // Sensor calibration
    uint16_t wheel_circumference_mm;    // Wheel size
    uint8_t pulses_per_wheel_rev;       // Speed sensor pulses
    uint8_t engine_cylinders;           // Number of cylinders
    uint8_t engine_strokes;             // 2 or 4
    uint16_t redline_rpm;               // Redline for tach

    // Display
    uint8_t theme_index;                // 0-4
    uint8_t brightness;                 // 0-100
    bool clock_12h;                     // true = 12-hour, false = 24-hour

    // Trip data (stored in NVS, not FRAM)
    uint32_t trip_a_dm;                 // Trip A (100m units)
    uint32_t trip_b_dm;                 // Trip B (100m units)
} settings_t;

/**
 * @brief Initialize settings module and load from NVS
 * @return ESP_OK on success
 */
esp_err_t settings_init(void);

/**
 * @brief Get current settings
 * @param settings Pointer to store settings
 * @return ESP_OK on success
 */
esp_err_t settings_get(settings_t *settings);

/**
 * @brief Save all settings to NVS
 * @return ESP_OK on success
 */
esp_err_t settings_save(void);

/**
 * @brief Update wheel circumference
 */
esp_err_t settings_set_wheel_circumference(uint16_t mm);

/**
 * @brief Update pulses per revolution
 */
esp_err_t settings_set_pulses_per_rev(uint8_t pulses);

/**
 * @brief Update engine configuration
 */
esp_err_t settings_set_engine_config(uint8_t cylinders, uint8_t strokes);

/**
 * @brief Update redline RPM
 */
esp_err_t settings_set_redline(uint16_t rpm);

/**
 * @brief Update theme
 */
esp_err_t settings_set_theme(uint8_t index);

/**
 * @brief Update brightness
 */
esp_err_t settings_set_brightness(uint8_t brightness);

/**
 * @brief Update clock format
 */
esp_err_t settings_set_clock_format(bool is_12h);

/**
 * @brief Update trip A
 */
esp_err_t settings_set_trip_a(uint32_t dm);

/**
 * @brief Update trip B
 */
esp_err_t settings_set_trip_b(uint32_t dm);

/**
 * @brief Reset to factory defaults
 */
esp_err_t settings_reset_defaults(void);

#ifdef __cplusplus
}
#endif

#endif // SETTINGS_H
```

**File Content (settings.cpp):**
```cpp
#include "settings.h"
#include "hal_nvs.h"
#include "board_config.h"
#include "app_config.h"
#include "esp_log.h"
#include <string.h>

static const char *TAG = "settings";

static settings_t s_settings = {};
static bool s_initialized = false;

static void load_defaults(void)
{
    s_settings.wheel_circumference_mm = DEFAULT_WHEEL_CIRCUMFERENCE_MM;
    s_settings.pulses_per_wheel_rev = DEFAULT_PULSES_PER_REV;
    s_settings.engine_cylinders = DEFAULT_ENGINE_CYLINDERS;
    s_settings.engine_strokes = DEFAULT_ENGINE_STROKES;
    s_settings.redline_rpm = DEFAULT_REDLINE_RPM;
    s_settings.theme_index = THEME_NEON_MINT;
    s_settings.brightness = 100;
    s_settings.clock_12h = false;
    s_settings.trip_a_dm = 0;
    s_settings.trip_b_dm = 0;
}

esp_err_t settings_init(void)
{
    if (s_initialized) {
        return ESP_OK;
    }

    esp_err_t ret = hal_nvs_init();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to init NVS");
        load_defaults();
        s_initialized = true;
        return ret;
    }

    // Load from NVS with defaults
    hal_nvs_read_u16(NVS_KEY_WHEEL_CIRC, &s_settings.wheel_circumference_mm,
                     DEFAULT_WHEEL_CIRCUMFERENCE_MM);
    hal_nvs_read_u8(NVS_KEY_PULSES_REV, &s_settings.pulses_per_wheel_rev,
                    DEFAULT_PULSES_PER_REV);
    hal_nvs_read_u8(NVS_KEY_ENGINE_CYL, &s_settings.engine_cylinders,
                    DEFAULT_ENGINE_CYLINDERS);
    hal_nvs_read_u8(NVS_KEY_ENGINE_STROKES, &s_settings.engine_strokes,
                    DEFAULT_ENGINE_STROKES);
    hal_nvs_read_u16(NVS_KEY_REDLINE, &s_settings.redline_rpm,
                     DEFAULT_REDLINE_RPM);
    hal_nvs_read_u8(NVS_KEY_THEME, &s_settings.theme_index, THEME_NEON_MINT);
    hal_nvs_read_u8(NVS_KEY_BRIGHTNESS, &s_settings.brightness, 100);

    uint8_t clock_12h;
    hal_nvs_read_u8(NVS_KEY_CLOCK_12H, &clock_12h, 0);
    s_settings.clock_12h = clock_12h != 0;

    hal_nvs_read_u32(NVS_KEY_TRIP_A, &s_settings.trip_a_dm, 0);
    hal_nvs_read_u32(NVS_KEY_TRIP_B, &s_settings.trip_b_dm, 0);

    // Validate ranges
    if (s_settings.theme_index >= THEME_COUNT) {
        s_settings.theme_index = THEME_NEON_MINT;
    }
    if (s_settings.brightness > 100) {
        s_settings.brightness = 100;
    }

    s_initialized = true;
    ESP_LOGI(TAG, "Settings loaded: wheel=%dmm, theme=%d",
             s_settings.wheel_circumference_mm, s_settings.theme_index);
    return ESP_OK;
}

esp_err_t settings_get(settings_t *settings)
{
    if (!s_initialized || !settings) {
        return ESP_ERR_INVALID_STATE;
    }
    memcpy(settings, &s_settings, sizeof(settings_t));
    return ESP_OK;
}

esp_err_t settings_save(void)
{
    if (!s_initialized) return ESP_ERR_INVALID_STATE;

    hal_nvs_write_u16(NVS_KEY_WHEEL_CIRC, s_settings.wheel_circumference_mm);
    hal_nvs_write_u8(NVS_KEY_PULSES_REV, s_settings.pulses_per_wheel_rev);
    hal_nvs_write_u8(NVS_KEY_ENGINE_CYL, s_settings.engine_cylinders);
    hal_nvs_write_u8(NVS_KEY_ENGINE_STROKES, s_settings.engine_strokes);
    hal_nvs_write_u16(NVS_KEY_REDLINE, s_settings.redline_rpm);
    hal_nvs_write_u8(NVS_KEY_THEME, s_settings.theme_index);
    hal_nvs_write_u8(NVS_KEY_BRIGHTNESS, s_settings.brightness);
    hal_nvs_write_u8(NVS_KEY_CLOCK_12H, s_settings.clock_12h ? 1 : 0);
    hal_nvs_write_u32(NVS_KEY_TRIP_A, s_settings.trip_a_dm);
    hal_nvs_write_u32(NVS_KEY_TRIP_B, s_settings.trip_b_dm);

    return hal_nvs_commit();
}

esp_err_t settings_set_wheel_circumference(uint16_t mm)
{
    s_settings.wheel_circumference_mm = mm;
    return hal_nvs_write_u16(NVS_KEY_WHEEL_CIRC, mm);
}

esp_err_t settings_set_pulses_per_rev(uint8_t pulses)
{
    s_settings.pulses_per_wheel_rev = pulses;
    return hal_nvs_write_u8(NVS_KEY_PULSES_REV, pulses);
}

esp_err_t settings_set_engine_config(uint8_t cylinders, uint8_t strokes)
{
    s_settings.engine_cylinders = cylinders;
    s_settings.engine_strokes = strokes;
    hal_nvs_write_u8(NVS_KEY_ENGINE_CYL, cylinders);
    return hal_nvs_write_u8(NVS_KEY_ENGINE_STROKES, strokes);
}

esp_err_t settings_set_redline(uint16_t rpm)
{
    s_settings.redline_rpm = rpm;
    return hal_nvs_write_u16(NVS_KEY_REDLINE, rpm);
}

esp_err_t settings_set_theme(uint8_t index)
{
    if (index >= THEME_COUNT) index = THEME_NEON_MINT;
    s_settings.theme_index = index;
    return hal_nvs_write_u8(NVS_KEY_THEME, index);
}

esp_err_t settings_set_brightness(uint8_t brightness)
{
    if (brightness > 100) brightness = 100;
    s_settings.brightness = brightness;
    return hal_nvs_write_u8(NVS_KEY_BRIGHTNESS, brightness);
}

esp_err_t settings_set_clock_format(bool is_12h)
{
    s_settings.clock_12h = is_12h;
    return hal_nvs_write_u8(NVS_KEY_CLOCK_12H, is_12h ? 1 : 0);
}

esp_err_t settings_set_trip_a(uint32_t dm)
{
    s_settings.trip_a_dm = dm;
    return hal_nvs_write_u32(NVS_KEY_TRIP_A, dm);
}

esp_err_t settings_set_trip_b(uint32_t dm)
{
    s_settings.trip_b_dm = dm;
    return hal_nvs_write_u32(NVS_KEY_TRIP_B, dm);
}

esp_err_t settings_reset_defaults(void)
{
    load_defaults();
    return settings_save();
}
```

---

### T030: Create Odometer Module

- **Description:** Wear-leveled odometer storage with FRAM backend
- **Input:** hal_fram.h
- **Output:**
  - `baroness-pukk/main/state/odometer.h`
  - `baroness-pukk/main/state/odometer.cpp`
- **Commands:** None (file creation)
- **Validation:** Odometer persists, wear-leveling works
- **Blockers:** T018, T019

**File Content (odometer.h):**
```c
#ifndef ODOMETER_H
#define ODOMETER_H

#include "esp_err.h"
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Initialize odometer module and load from FRAM
 * @return ESP_OK on success
 */
esp_err_t odometer_init(void);

/**
 * @brief Get current odometer reading
 * @return Odometer in 100m (decimeter of km) units
 */
uint32_t odometer_get(void);

/**
 * @brief Get odometer in kilometers (for display)
 * @return Odometer in whole km
 */
uint32_t odometer_get_km(void);

/**
 * @brief Add distance to odometer
 * @param distance_dm Distance to add in 100m units
 * @return ESP_OK on success
 */
esp_err_t odometer_add(uint32_t distance_dm);

/**
 * @brief Save odometer to FRAM (call periodically or on shutdown)
 * @return ESP_OK on success
 */
esp_err_t odometer_save(void);

/**
 * @brief Check if save is needed (based on distance or time)
 * @return true if save recommended
 */
bool odometer_needs_save(void);

/**
 * @brief Reset odometer (factory reset only)
 * @return ESP_OK on success
 */
esp_err_t odometer_reset(void);

#ifdef __cplusplus
}
#endif

#endif // ODOMETER_H
```

**File Content (odometer.cpp):**
```cpp
#include "odometer.h"
#include "hal_fram.h"
#include "board_config.h"
#include "esp_log.h"
#include "esp_timer.h"

static const char *TAG = "odometer";

// Wear-leveling layout: 8 slots × 5 bytes each
// Each slot: [value_0][value_1][value_2][value_3][crc8]
#define ODO_SLOT_COUNT      FRAM_ODO_SLOTS
#define ODO_SLOT_SIZE       FRAM_ODO_SLOT_SIZE
#define ODO_BASE_ADDR       0x0000

static uint32_t s_odometer_dm = 0;      // Current value in 100m units
static uint32_t s_last_saved_dm = 0;    // Value at last save
static int64_t s_last_save_time = 0;    // Timestamp of last save
static uint8_t s_current_slot = 0;       // Current write slot
static bool s_initialized = false;
static bool s_fram_available = false;

// Simple CRC8 for data integrity
static uint8_t calc_crc8(const uint8_t *data, size_t len)
{
    uint8_t crc = 0xFF;
    for (size_t i = 0; i < len; i++) {
        crc ^= data[i];
        for (int j = 0; j < 8; j++) {
            if (crc & 0x80)
                crc = (crc << 1) ^ 0x31;
            else
                crc <<= 1;
        }
    }
    return crc;
}

static uint16_t slot_address(uint8_t slot)
{
    return ODO_BASE_ADDR + (slot * ODO_SLOT_SIZE);
}

static esp_err_t read_slot(uint8_t slot, uint32_t *value, bool *valid)
{
    uint8_t data[ODO_SLOT_SIZE];
    esp_err_t ret = hal_fram_read(slot_address(slot), data, ODO_SLOT_SIZE);
    if (ret != ESP_OK) {
        *valid = false;
        return ret;
    }

    // Calculate expected CRC
    uint8_t expected_crc = calc_crc8(data, 4);
    *valid = (data[4] == expected_crc);

    if (*valid) {
        *value = data[0] | (data[1] << 8) | (data[2] << 16) | (data[3] << 24);
    }

    return ESP_OK;
}

static esp_err_t write_slot(uint8_t slot, uint32_t value)
{
    uint8_t data[ODO_SLOT_SIZE];
    data[0] = value & 0xFF;
    data[1] = (value >> 8) & 0xFF;
    data[2] = (value >> 16) & 0xFF;
    data[3] = (value >> 24) & 0xFF;
    data[4] = calc_crc8(data, 4);

    return hal_fram_write(slot_address(slot), data, ODO_SLOT_SIZE);
}

esp_err_t odometer_init(void)
{
    if (s_initialized) {
        return ESP_OK;
    }

    // Try to init FRAM
    esp_err_t ret = hal_fram_init();
    if (ret != ESP_OK) {
        ESP_LOGW(TAG, "FRAM not available, odometer will not persist");
        s_fram_available = false;
        s_odometer_dm = 0;
        s_initialized = true;
        return ESP_OK;
    }

    s_fram_available = true;

    // Find the latest valid slot (highest value)
    uint32_t max_value = 0;
    uint8_t max_slot = 0;
    int valid_count = 0;

    for (uint8_t slot = 0; slot < ODO_SLOT_COUNT; slot++) {
        uint32_t value;
        bool valid;
        read_slot(slot, &value, &valid);

        if (valid) {
            valid_count++;
            if (value >= max_value) {
                max_value = value;
                max_slot = slot;
            }
        }
    }

    if (valid_count > 0) {
        s_odometer_dm = max_value;
        s_current_slot = (max_slot + 1) % ODO_SLOT_COUNT;
        ESP_LOGI(TAG, "Odometer loaded: %lu dm (%lu km) from slot %d",
                 s_odometer_dm, s_odometer_dm / 10, max_slot);
    } else {
        // No valid data - fresh FRAM
        s_odometer_dm = 0;
        s_current_slot = 0;
        ESP_LOGI(TAG, "Odometer initialized to 0 (no valid FRAM data)");
    }

    s_last_saved_dm = s_odometer_dm;
    s_last_save_time = esp_timer_get_time();
    s_initialized = true;

    return ESP_OK;
}

uint32_t odometer_get(void)
{
    return s_odometer_dm;
}

uint32_t odometer_get_km(void)
{
    return s_odometer_dm / 10;  // Convert 100m units to km
}

esp_err_t odometer_add(uint32_t distance_dm)
{
    if (!s_initialized) {
        return ESP_ERR_INVALID_STATE;
    }

    s_odometer_dm += distance_dm;
    return ESP_OK;
}

esp_err_t odometer_save(void)
{
    if (!s_initialized) {
        return ESP_ERR_INVALID_STATE;
    }

    if (!s_fram_available) {
        return ESP_OK;  // Nothing to save to
    }

    esp_err_t ret = write_slot(s_current_slot, s_odometer_dm);
    if (ret == ESP_OK) {
        ESP_LOGD(TAG, "Odometer saved to slot %d: %lu dm",
                 s_current_slot, s_odometer_dm);
        s_current_slot = (s_current_slot + 1) % ODO_SLOT_COUNT;
        s_last_saved_dm = s_odometer_dm;
        s_last_save_time = esp_timer_get_time();
    } else {
        ESP_LOGE(TAG, "Failed to save odometer");
    }

    return ret;
}

bool odometer_needs_save(void)
{
    if (!s_initialized || !s_fram_available) {
        return false;
    }

    // Save if distance changed by 1km (10 × 100m units)
    if ((s_odometer_dm - s_last_saved_dm) >= (ODO_WRITE_INTERVAL_KM * 10)) {
        return true;
    }

    // Save if 60 seconds elapsed with changes
    int64_t elapsed_us = esp_timer_get_time() - s_last_save_time;
    if (elapsed_us > (ODO_WRITE_INTERVAL_SEC * 1000000LL) &&
        s_odometer_dm != s_last_saved_dm) {
        return true;
    }

    return false;
}

esp_err_t odometer_reset(void)
{
    if (!s_initialized) {
        return ESP_ERR_INVALID_STATE;
    }

    s_odometer_dm = 0;
    s_last_saved_dm = 0;
    s_current_slot = 0;

    if (s_fram_available) {
        // Write zeros to all slots
        for (uint8_t slot = 0; slot < ODO_SLOT_COUNT; slot++) {
            write_slot(slot, 0);
        }
    }

    ESP_LOGI(TAG, "Odometer reset to 0");
    return ESP_OK;
}
```

---

### T031: Create State Events Header

- **Description:** Define event types for inter-task communication
- **Input:** None
- **Output:** `baroness-pukk/main/state/state_events.h`
- **Commands:** None (file creation)
- **Validation:** File compiles
- **Blockers:** None

**File Content:**
```c
#ifndef STATE_EVENTS_H
#define STATE_EVENTS_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Event types for inter-task communication
 */
typedef enum {
    // Button events
    EVENT_BTN_MODE_SHORT,           // MODE button short press
    EVENT_BTN_MODE_LONG,            // MODE button long press
    EVENT_BTN_MODE_VERY_LONG,       // MODE button very long press (factory reset)
    EVENT_BTN_SELECT_SHORT,         // SELECT button short press
    EVENT_BTN_SELECT_LONG,          // SELECT button long press

    // Navigation events
    EVENT_NAV_NEXT_SCREEN,          // Go to next screen
    EVENT_NAV_PREV_SCREEN,          // Go to previous screen
    EVENT_NAV_ENTER_MENU,           // Enter settings menu
    EVENT_NAV_EXIT_MENU,            // Exit settings menu

    // Data events
    EVENT_SPEED_UPDATED,            // Speed value changed
    EVENT_RPM_UPDATED,              // RPM value changed
    EVENT_ODO_UPDATED,              // Odometer changed
    EVENT_INDICATORS_UPDATED,       // Indicator states changed
    EVENT_VOLTAGE_UPDATED,          // Battery voltage changed
    EVENT_TIME_UPDATED,             // Clock time changed

    // Settings events
    EVENT_THEME_CHANGED,            // Theme selection changed
    EVENT_BRIGHTNESS_CHANGED,       // Brightness changed
    EVENT_SETTINGS_SAVED,           // Settings saved to NVS

    // System events
    EVENT_SAVE_ODOMETER,            // Request odometer save
    EVENT_FACTORY_RESET,            // Factory reset requested
    EVENT_LOW_BATTERY,              // Low battery warning

    EVENT_MAX
} event_type_t;

/**
 * @brief Event data structure
 */
typedef struct {
    event_type_t type;
    union {
        uint32_t u32;
        int32_t i32;
        float f32;
        struct {
            uint16_t a;
            uint16_t b;
        } pair;
    } data;
} event_t;

/**
 * @brief Button press types
 */
typedef enum {
    BTN_PRESS_NONE = 0,
    BTN_PRESS_SHORT,
    BTN_PRESS_LONG,
    BTN_PRESS_VERY_LONG
} button_press_t;

/**
 * @brief Screen IDs
 */
typedef enum {
    SCREEN_MAIN = 0,        // Main dashboard
    SCREEN_TRIP,            // Trip display
    SCREEN_SETTINGS,        // Settings menu
    SCREEN_SETTINGS_WHEEL,  // Wheel size setting
    SCREEN_SETTINGS_ENGINE, // Engine config
    SCREEN_SETTINGS_THEME,  // Theme selection
    SCREEN_MAX
} screen_id_t;

#ifdef __cplusplus
}
#endif

#endif // STATE_EVENTS_H
```

---

## Phase 5: FreeRTOS Task Layer

---

### T032: Create Display Task

- **Description:** LVGL rendering task at 30 FPS
- **Input:** LVGL, vehicle_state
- **Output:**
  - `baroness-pukk/main/tasks/task_display.h`
  - `baroness-pukk/main/tasks/task_display.cpp`
- **Commands:** None (file creation)
- **Validation:** Task runs, calls lv_timer_handler()
- **Blockers:** T028

**File Content (task_display.h):**
```c
#ifndef TASK_DISPLAY_H
#define TASK_DISPLAY_H

#include "esp_err.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Start the display task
 * @return ESP_OK on success
 */
esp_err_t task_display_start(void);

/**
 * @brief Stop the display task
 */
void task_display_stop(void);

/**
 * @brief Get display task handle
 * @return Task handle or NULL if not running
 */
TaskHandle_t task_display_get_handle(void);

/**
 * @brief Request immediate UI refresh
 */
void task_display_refresh(void);

#ifdef __cplusplus
}
#endif

#endif // TASK_DISPLAY_H
```

**File Content (task_display.cpp):**
```cpp
#include "task_display.h"
#include "app_config.h"
#include "vehicle_state.h"
#include "ui_bindings.h"
#include "lvgl.h"
#include "esp_log.h"

static const char *TAG = "task_display";

static TaskHandle_t s_task_handle = NULL;
static bool s_running = false;

static void display_task(void *arg)
{
    ESP_LOGI(TAG, "Display task started");

    const TickType_t frame_time = pdMS_TO_TICKS(1000 / DISPLAY_FPS);
    TickType_t last_wake = xTaskGetTickCount();

    while (s_running) {
        // Update UI bindings from vehicle state
        ui_bindings_update();

        // Process LVGL tasks
        uint32_t time_till_next = lv_timer_handler();

        // Calculate delay to maintain frame rate
        TickType_t delay = frame_time;
        if (time_till_next < (1000 / DISPLAY_FPS)) {
            delay = pdMS_TO_TICKS(time_till_next);
        }

        vTaskDelayUntil(&last_wake, delay > 0 ? delay : 1);
    }

    ESP_LOGI(TAG, "Display task stopped");
    s_task_handle = NULL;
    vTaskDelete(NULL);
}

esp_err_t task_display_start(void)
{
    if (s_task_handle != NULL) {
        ESP_LOGW(TAG, "Display task already running");
        return ESP_OK;
    }

    s_running = true;

    BaseType_t ret = xTaskCreatePinnedToCore(
        display_task,
        "display",
        TASK_STACK_DISPLAY,
        NULL,
        TASK_PRIORITY_DISPLAY,
        &s_task_handle,
        1  // Pin to core 1 for display operations
    );

    if (ret != pdPASS) {
        ESP_LOGE(TAG, "Failed to create display task");
        s_running = false;
        return ESP_ERR_NO_MEM;
    }

    return ESP_OK;
}

void task_display_stop(void)
{
    s_running = false;
    // Task will delete itself when loop exits
}

TaskHandle_t task_display_get_handle(void)
{
    return s_task_handle;
}

void task_display_refresh(void)
{
    if (s_task_handle != NULL) {
        xTaskNotifyGive(s_task_handle);
    }
}
```

---

### T033: Create Sensor Task

- **Description:** Sensor sampling task at 10Hz
- **Input:** speed_sensor, tach_sensor, hal_adc
- **Output:**
  - `baroness-pukk/main/tasks/task_sensors.h`
  - `baroness-pukk/main/tasks/task_sensors.cpp`
- **Commands:** None (file creation)
- **Validation:** Task updates vehicle state
- **Blockers:** T025, T026, T028

**File Content (task_sensors.h):**
```c
#ifndef TASK_SENSORS_H
#define TASK_SENSORS_H

#include "esp_err.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Start the sensor sampling task
 * @return ESP_OK on success
 */
esp_err_t task_sensors_start(void);

/**
 * @brief Stop the sensor task
 */
void task_sensors_stop(void);

/**
 * @brief Get sensor task handle
 * @return Task handle or NULL if not running
 */
TaskHandle_t task_sensors_get_handle(void);

#ifdef __cplusplus
}
#endif

#endif // TASK_SENSORS_H
```

**File Content (task_sensors.cpp):**
```cpp
#include "task_sensors.h"
#include "app_config.h"
#include "board_config.h"
#include "vehicle_state.h"
#include "speed_sensor.h"
#include "tach_sensor.h"
#include "hal_adc.h"
#include "hal_rtc.h"
#include "odometer.h"
#include "esp_log.h"

static const char *TAG = "task_sensors";

static TaskHandle_t s_task_handle = NULL;
static bool s_running = false;
static uint32_t s_last_odo_dm = 0;

static void sensors_task(void *arg)
{
    ESP_LOGI(TAG, "Sensor task started");

    const TickType_t sample_period = pdMS_TO_TICKS(1000 / TACH_UPDATE_HZ);
    TickType_t last_wake = xTaskGetTickCount();
    uint8_t speed_divider = 0;  // Divide tach rate to get speed rate
    uint8_t rtc_divider = 0;    // Read RTC every second
    uint8_t voltage_divider = 0; // Read voltage every second

    while (s_running) {
        // Update tach at 10Hz
        tach_sensor_update();
        vehicle_state_set_rpm(tach_sensor_get_rpm());

        // Update speed at 4Hz (every 2-3 iterations of 10Hz)
        if (++speed_divider >= (TACH_UPDATE_HZ / SPEED_UPDATE_HZ)) {
            speed_divider = 0;

            speed_sensor_update();
            vehicle_state_set_speed(speed_sensor_get_kmh());

            // Update odometer from accumulated distance
            uint32_t new_odo_dm = speed_sensor_get_distance_dm();
            if (new_odo_dm != s_last_odo_dm) {
                uint32_t delta = new_odo_dm - s_last_odo_dm;
                odometer_add(delta);
                vehicle_state_set_odometer(odometer_get());
                s_last_odo_dm = new_odo_dm;
            }
        }

        // Read RTC every second
        if (++rtc_divider >= TACH_UPDATE_HZ) {
            rtc_divider = 0;

            uint8_t hour, minute;
            if (hal_rtc_get_hhmm(&hour, &minute) == ESP_OK) {
                vehicle_state_set_time(hour, minute);
            }
        }

        // Read voltage every second
        if (++voltage_divider >= TACH_UPDATE_HZ) {
            voltage_divider = 0;

            float voltage;
            if (hal_adc_read_voltage_avg(&voltage, 4) == ESP_OK) {
                vehicle_state_set_voltage(voltage);
            }
        }

        vTaskDelayUntil(&last_wake, sample_period);
    }

    ESP_LOGI(TAG, "Sensor task stopped");
    s_task_handle = NULL;
    vTaskDelete(NULL);
}

esp_err_t task_sensors_start(void)
{
    if (s_task_handle != NULL) {
        ESP_LOGW(TAG, "Sensor task already running");
        return ESP_OK;
    }

    s_running = true;
    s_last_odo_dm = speed_sensor_get_distance_dm();

    BaseType_t ret = xTaskCreatePinnedToCore(
        sensors_task,
        "sensors",
        TASK_STACK_SENSORS,
        NULL,
        TASK_PRIORITY_SENSORS,
        &s_task_handle,
        0  // Pin to core 0 for sensor operations
    );

    if (ret != pdPASS) {
        ESP_LOGE(TAG, "Failed to create sensor task");
        s_running = false;
        return ESP_ERR_NO_MEM;
    }

    return ESP_OK;
}

void task_sensors_stop(void)
{
    s_running = false;
}

TaskHandle_t task_sensors_get_handle(void)
{
    return s_task_handle;
}
```

---

### T034: Create Input Task

- **Description:** Button/indicator polling at 100Hz
- **Input:** hal_mcp23017, vehicle_state
- **Output:**
  - `baroness-pukk/main/tasks/task_input.h`
  - `baroness-pukk/main/tasks/task_input.cpp`
- **Commands:** None (file creation)
- **Validation:** Button presses detected, debounced
- **Blockers:** T014, T015, T028

**File Content (task_input.h):**
```c
#ifndef TASK_INPUT_H
#define TASK_INPUT_H

#include "esp_err.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "state_events.h"

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Button event callback type
 */
typedef void (*button_callback_t)(event_type_t event);

/**
 * @brief Start the input polling task
 * @return ESP_OK on success
 */
esp_err_t task_input_start(void);

/**
 * @brief Stop the input task
 */
void task_input_stop(void);

/**
 * @brief Register callback for button events
 * @param callback Function to call on button events
 */
void task_input_set_callback(button_callback_t callback);

/**
 * @brief Get input task handle
 * @return Task handle or NULL if not running
 */
TaskHandle_t task_input_get_handle(void);

#ifdef __cplusplus
}
#endif

#endif // TASK_INPUT_H
```

**File Content (task_input.cpp):**
```cpp
#include "task_input.h"
#include "app_config.h"
#include "board_config.h"
#include "vehicle_state.h"
#include "hal_mcp23017.h"
#include "esp_log.h"
#include "esp_timer.h"

static const char *TAG = "task_input";

static TaskHandle_t s_task_handle = NULL;
static bool s_running = false;
static button_callback_t s_callback = NULL;

// Button state tracking
typedef struct {
    bool current;
    bool last;
    int64_t press_start;
    bool press_handled;
} button_state_t;

static button_state_t s_mode_btn = {};
static button_state_t s_select_btn = {};

static button_press_t detect_press(button_state_t *btn, bool pressed)
{
    int64_t now = esp_timer_get_time();
    button_press_t result = BTN_PRESS_NONE;

    if (pressed && !btn->last) {
        // Button just pressed
        btn->press_start = now;
        btn->press_handled = false;
    }
    else if (!pressed && btn->last) {
        // Button just released
        if (!btn->press_handled) {
            int64_t duration_ms = (now - btn->press_start) / 1000;
            if (duration_ms < BTN_SHORT_PRESS_MS) {
                result = BTN_PRESS_SHORT;
            } else if (duration_ms < BTN_LONG_PRESS_MS) {
                result = BTN_PRESS_LONG;
            }
        }
    }
    else if (pressed && !btn->press_handled) {
        // Button held - check for long/very long press
        int64_t duration_ms = (now - btn->press_start) / 1000;
        if (duration_ms >= BTN_VERY_LONG_PRESS_MS) {
            result = BTN_PRESS_VERY_LONG;
            btn->press_handled = true;
        } else if (duration_ms >= BTN_LONG_PRESS_MS) {
            result = BTN_PRESS_LONG;
            btn->press_handled = true;
        }
    }

    btn->last = pressed;
    return result;
}

static void process_button(button_state_t *btn, bool pressed,
                           event_type_t short_evt,
                           event_type_t long_evt,
                           event_type_t very_long_evt)
{
    button_press_t press = detect_press(btn, pressed);

    event_type_t event = EVENT_MAX;
    switch (press) {
        case BTN_PRESS_SHORT:     event = short_evt; break;
        case BTN_PRESS_LONG:      event = long_evt; break;
        case BTN_PRESS_VERY_LONG: event = very_long_evt; break;
        default: break;
    }

    if (event != EVENT_MAX && s_callback) {
        s_callback(event);
    }
}

static void input_task(void *arg)
{
    ESP_LOGI(TAG, "Input task started");

    const TickType_t poll_period = pdMS_TO_TICKS(1000 / INPUT_POLL_HZ);
    TickType_t last_wake = xTaskGetTickCount();

    while (s_running) {
        // Read all GPIO from MCP23017
        bool btn_mode, btn_select;
        bool high_beam, neutral, left_turn, right_turn, temp_warning;

        esp_err_t ret = hal_mcp23017_get_buttons(&btn_mode, &btn_select);
        if (ret == ESP_OK) {
            // Process button presses
            process_button(&s_mode_btn, btn_mode,
                           EVENT_BTN_MODE_SHORT,
                           EVENT_BTN_MODE_LONG,
                           EVENT_BTN_MODE_VERY_LONG);

            process_button(&s_select_btn, btn_select,
                           EVENT_BTN_SELECT_SHORT,
                           EVENT_BTN_SELECT_LONG,
                           EVENT_BTN_SELECT_SHORT);  // No very long for select
        }

        ret = hal_mcp23017_get_indicators(&high_beam, &neutral,
                                           &left_turn, &right_turn,
                                           &temp_warning);
        if (ret == ESP_OK) {
            vehicle_state_set_indicators(high_beam, neutral,
                                          left_turn, right_turn,
                                          temp_warning);
        }

        vTaskDelayUntil(&last_wake, poll_period);
    }

    ESP_LOGI(TAG, "Input task stopped");
    s_task_handle = NULL;
    vTaskDelete(NULL);
}

esp_err_t task_input_start(void)
{
    if (s_task_handle != NULL) {
        ESP_LOGW(TAG, "Input task already running");
        return ESP_OK;
    }

    // Initialize MCP23017
    esp_err_t ret = hal_mcp23017_init();
    if (ret != ESP_OK) {
        ESP_LOGW(TAG, "MCP23017 not available, input task running without IO expander");
    }

    s_running = true;
    memset(&s_mode_btn, 0, sizeof(s_mode_btn));
    memset(&s_select_btn, 0, sizeof(s_select_btn));

    BaseType_t xret = xTaskCreatePinnedToCore(
        input_task,
        "input",
        TASK_STACK_INPUT,
        NULL,
        TASK_PRIORITY_INPUT,
        &s_task_handle,
        0  // Pin to core 0
    );

    if (xret != pdPASS) {
        ESP_LOGE(TAG, "Failed to create input task");
        s_running = false;
        return ESP_ERR_NO_MEM;
    }

    return ESP_OK;
}

void task_input_stop(void)
{
    s_running = false;
}

void task_input_set_callback(button_callback_t callback)
{
    s_callback = callback;
}

TaskHandle_t task_input_get_handle(void)
{
    return s_task_handle;
}
```

---

### T035: Create Persistence Task

- **Description:** Background storage writes
- **Input:** odometer, settings
- **Output:**
  - `baroness-pukk/main/tasks/task_persistence.h`
  - `baroness-pukk/main/tasks/task_persistence.cpp`
- **Commands:** None (file creation)
- **Validation:** Odometer saves every 1km or 60s
- **Blockers:** T030, T029

**File Content (task_persistence.h):**
```c
#ifndef TASK_PERSISTENCE_H
#define TASK_PERSISTENCE_H

#include "esp_err.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Start the persistence task
 * @return ESP_OK on success
 */
esp_err_t task_persistence_start(void);

/**
 * @brief Stop the persistence task
 */
void task_persistence_stop(void);

/**
 * @brief Request immediate save (call before shutdown)
 */
void task_persistence_flush(void);

/**
 * @brief Get persistence task handle
 * @return Task handle or NULL if not running
 */
TaskHandle_t task_persistence_get_handle(void);

#ifdef __cplusplus
}
#endif

#endif // TASK_PERSISTENCE_H
```

**File Content (task_persistence.cpp):**
```cpp
#include "task_persistence.h"
#include "app_config.h"
#include "odometer.h"
#include "settings.h"
#include "vehicle_state.h"
#include "esp_log.h"

static const char *TAG = "task_persist";

static TaskHandle_t s_task_handle = NULL;
static bool s_running = false;
static bool s_flush_requested = false;

static void persistence_task(void *arg)
{
    ESP_LOGI(TAG, "Persistence task started");

    const TickType_t check_period = pdMS_TO_TICKS(1000);  // Check every second
    uint32_t last_trip_a = 0;
    uint32_t last_trip_b = 0;

    while (s_running) {
        // Check if odometer needs saving
        if (odometer_needs_save() || s_flush_requested) {
            esp_err_t ret = odometer_save();
            if (ret == ESP_OK) {
                ESP_LOGD(TAG, "Odometer saved");
            }
        }

        // Periodically save trip meters if changed
        vehicle_state_t state;
        if (vehicle_state_get(&state) == ESP_OK) {
            if (state.trip_a_dm != last_trip_a) {
                settings_set_trip_a(state.trip_a_dm);
                last_trip_a = state.trip_a_dm;
            }
            if (state.trip_b_dm != last_trip_b) {
                settings_set_trip_b(state.trip_b_dm);
                last_trip_b = state.trip_b_dm;
            }
        }

        s_flush_requested = false;
        vTaskDelay(check_period);
    }

    // Final save before exit
    odometer_save();
    settings_save();

    ESP_LOGI(TAG, "Persistence task stopped");
    s_task_handle = NULL;
    vTaskDelete(NULL);
}

esp_err_t task_persistence_start(void)
{
    if (s_task_handle != NULL) {
        ESP_LOGW(TAG, "Persistence task already running");
        return ESP_OK;
    }

    s_running = true;
    s_flush_requested = false;

    BaseType_t ret = xTaskCreate(
        persistence_task,
        "persist",
        TASK_STACK_PERSISTENCE,
        NULL,
        TASK_PRIORITY_PERSISTENCE,
        &s_task_handle
    );

    if (ret != pdPASS) {
        ESP_LOGE(TAG, "Failed to create persistence task");
        s_running = false;
        return ESP_ERR_NO_MEM;
    }

    return ESP_OK;
}

void task_persistence_stop(void)
{
    s_running = false;
    // Wait briefly for task to save and exit
    vTaskDelay(pdMS_TO_TICKS(100));
}

void task_persistence_flush(void)
{
    s_flush_requested = true;
    if (s_task_handle != NULL) {
        xTaskNotifyGive(s_task_handle);
    }
}

TaskHandle_t task_persistence_get_handle(void)
{
    return s_task_handle;
}
```

---

## Phase 6: Display Driver & LVGL Integration

---

### T036: Create Display HAL Header

- **Description:** Define ST7701S RGB display interface
- **Input:** board_config.h, esp_lcd_st7701
- **Output:** `baroness-pukk/main/hal/hal_display.h`
- **Commands:** None (file creation)
- **Validation:** File compiles
- **Blockers:** T007

**Full File Content (`main/hal/hal_display.h`):**

```cpp
/**
 * @file hal_display.h
 * @brief ST7701S RGB display driver for Waveshare ESP32-S3-LCD-3.16
 *
 * Features:
 * - 820×320 RGB565 display (rotated from 320×820)
 * - Triple buffering in PSRAM
 * - LVGL integration
 */

#pragma once

#include <stdint.h>
#include "esp_err.h"
#include "esp_lcd_types.h"
#include "lvgl.h"

#ifdef __cplusplus
extern "C" {
#endif

// Display dimensions (after 90° rotation)
#define DISPLAY_WIDTH       820
#define DISPLAY_HEIGHT      320
#define DISPLAY_BPP         16      // RGB565

// Buffer configuration
#define DISPLAY_BUFFER_COUNT    3   // Triple buffering

/**
 * @brief Display configuration structure
 */
typedef struct {
    int backlight_level;            // 0-100 brightness percentage
    bool rotation_180;              // Flip display 180 degrees
} hal_display_config_t;

/**
 * @brief Initialize the display hardware and LVGL integration
 *
 * Sets up:
 * - ST7701S RGB parallel interface
 * - PSRAM frame buffers
 * - LVGL display driver
 * - Backlight PWM
 *
 * @param config Display configuration (NULL for defaults)
 * @return ESP_OK on success
 */
esp_err_t hal_display_init(const hal_display_config_t* config);

/**
 * @brief Deinitialize display and free resources
 */
void hal_display_deinit(void);

/**
 * @brief Set backlight brightness
 * @param level Brightness 0-100 (0=off, 100=full)
 */
void hal_display_set_backlight(int level);

/**
 * @brief Get current backlight level
 * @return Brightness 0-100
 */
int hal_display_get_backlight(void);

/**
 * @brief Enable or disable display
 * @param enable true to turn on, false to turn off
 */
void hal_display_enable(bool enable);

/**
 * @brief Check if display is initialized
 * @return true if initialized and ready
 */
bool hal_display_is_ready(void);

/**
 * @brief Get the LVGL display object
 * @return LVGL display pointer (NULL if not initialized)
 */
lv_display_t* hal_display_get_lv_display(void);

/**
 * @brief Force a full display refresh
 */
void hal_display_refresh(void);

/**
 * @brief Get display panel handle (for advanced use)
 * @return ESP LCD panel handle
 */
esp_lcd_panel_handle_t hal_display_get_panel(void);

#ifdef __cplusplus
}
#endif
```

---

### T037: Create Display HAL Implementation

- **Description:** Implement RGB parallel display driver with PSRAM buffers
- **Input:** hal_display.h, LVGL, esp_lcd_st7701
- **Output:** `baroness-pukk/main/hal/hal_display.cpp`
- **Commands:** None (file creation)
- **Validation:** Display shows solid color
- **Blockers:** T036

**Key Implementation Details:**
- Triple buffering in PSRAM
- 820×320 landscape (rotated from 320×820)
- RGB565 16-bit color
- LVGL flush callback integration

**Full File Content (`main/hal/hal_display.cpp`):**

```cpp
/**
 * @file hal_display.cpp
 * @brief ST7701S RGB display driver implementation
 *
 * Waveshare ESP32-S3-LCD-3.16 specific configuration:
 * - ST7701S controller with RGB interface
 * - 820×320 resolution (rotated 90° from native 320×820)
 * - 16-bit RGB565 color
 * - Triple buffering in PSRAM for tear-free rendering
 */

#include "hal_display.h"
#include "board_config.h"

#include <string.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/semphr.h"
#include "esp_log.h"
#include "esp_heap_caps.h"
#include "esp_lcd_panel_io.h"
#include "esp_lcd_panel_ops.h"
#include "esp_lcd_panel_rgb.h"
#include "driver/ledc.h"
#include "driver/gpio.h"

// ST7701S specific includes (from esp_lcd_st7701 component)
#include "esp_lcd_st7701.h"

static const char* TAG = "hal_display";

// Display state
static bool s_initialized = false;
static int s_backlight_level = 100;
static esp_lcd_panel_handle_t s_panel_handle = NULL;
static lv_display_t* s_lv_display = NULL;
static SemaphoreHandle_t s_vsync_sem = NULL;

// Frame buffers in PSRAM
static void* s_frame_buffers[DISPLAY_BUFFER_COUNT] = {NULL};
static size_t s_buffer_size = 0;

// LVGL draw buffers
static lv_color_t* s_lv_buf1 = NULL;
static lv_color_t* s_lv_buf2 = NULL;

// PWM configuration for backlight
#define BACKLIGHT_LEDC_TIMER       LEDC_TIMER_0
#define BACKLIGHT_LEDC_MODE        LEDC_LOW_SPEED_MODE
#define BACKLIGHT_LEDC_CHANNEL     LEDC_CHANNEL_0
#define BACKLIGHT_LEDC_DUTY_RES    LEDC_TIMER_10_BIT
#define BACKLIGHT_LEDC_FREQUENCY   5000

// ST7701S initialization commands for Waveshare 3.16" display
static const st7701_lcd_init_cmd_t st7701_init_cmds[] = {
    // Command 2 BK0
    {0xFF, (uint8_t[]){0x77, 0x01, 0x00, 0x00, 0x10}, 5, 0},
    {0xC0, (uint8_t[]){0x3B, 0x00}, 2, 0},
    {0xC1, (uint8_t[]){0x0D, 0x02}, 2, 0},
    {0xC2, (uint8_t[]){0x31, 0x05}, 2, 0},
    {0xCD, (uint8_t[]){0x00}, 1, 0},
    // Positive Voltage Gamma Control
    {0xB0, (uint8_t[]){0x00, 0x11, 0x18, 0x0E, 0x11, 0x06, 0x07, 0x08,
                       0x07, 0x22, 0x04, 0x12, 0x0F, 0x2A, 0x33, 0x1C}, 16, 0},
    // Negative Voltage Gamma Control
    {0xB1, (uint8_t[]){0x00, 0x11, 0x19, 0x0E, 0x12, 0x07, 0x08, 0x08,
                       0x08, 0x22, 0x04, 0x11, 0x11, 0x29, 0x32, 0x1C}, 16, 0},
    // Command 2 BK1
    {0xFF, (uint8_t[]){0x77, 0x01, 0x00, 0x00, 0x11}, 5, 0},
    {0xB0, (uint8_t[]){0x60}, 1, 0},
    {0xB1, (uint8_t[]){0x32}, 1, 0},
    {0xB2, (uint8_t[]){0x07}, 1, 0},
    {0xB3, (uint8_t[]){0x80}, 1, 0},
    {0xB5, (uint8_t[]){0x49}, 1, 0},
    {0xB7, (uint8_t[]){0x85}, 1, 0},
    {0xB8, (uint8_t[]){0x21}, 1, 0},
    {0xC1, (uint8_t[]){0x78}, 1, 0},
    {0xC2, (uint8_t[]){0x78}, 1, 0},
    {0xE0, (uint8_t[]){0x00, 0x1B, 0x02}, 3, 0},
    {0xE1, (uint8_t[]){0x08, 0xA0, 0x00, 0x00, 0x07, 0xA0, 0x00, 0x00,
                       0x00, 0x44, 0x44}, 11, 0},
    {0xE2, (uint8_t[]){0x11, 0x11, 0x44, 0x44, 0xED, 0xA0, 0x00, 0x00,
                       0xEC, 0xA0, 0x00, 0x00}, 12, 0},
    {0xE3, (uint8_t[]){0x00, 0x00, 0x11, 0x11}, 4, 0},
    {0xE4, (uint8_t[]){0x44, 0x44}, 2, 0},
    {0xE5, (uint8_t[]){0x0A, 0xE9, 0xD8, 0xA0, 0x0C, 0xEB, 0xD8, 0xA0,
                       0x0E, 0xED, 0xD8, 0xA0, 0x10, 0xEF, 0xD8, 0xA0}, 16, 0},
    {0xE6, (uint8_t[]){0x00, 0x00, 0x11, 0x11}, 4, 0},
    {0xE7, (uint8_t[]){0x44, 0x44}, 2, 0},
    {0xE8, (uint8_t[]){0x09, 0xE8, 0xD8, 0xA0, 0x0B, 0xEA, 0xD8, 0xA0,
                       0x0D, 0xEC, 0xD8, 0xA0, 0x0F, 0xEE, 0xD8, 0xA0}, 16, 0},
    {0xEB, (uint8_t[]){0x02, 0x00, 0xE4, 0xE4, 0x88, 0x00, 0x40}, 7, 0},
    {0xEC, (uint8_t[]){0x3C, 0x00}, 2, 0},
    {0xED, (uint8_t[]){0xAB, 0x89, 0x76, 0x54, 0x02, 0xFF, 0xFF, 0xFF,
                       0xFF, 0xFF, 0xFF, 0x20, 0x45, 0x67, 0x98, 0xBA}, 16, 0},
    // Exit Command 2
    {0xFF, (uint8_t[]){0x77, 0x01, 0x00, 0x00, 0x00}, 5, 0},
    // Sleep Out
    {0x11, (uint8_t[]){0x00}, 0, 120},
    // Display On
    {0x29, (uint8_t[]){0x00}, 0, 0},
    // End marker
    {0, NULL, 0, 0},
};

// VSYNC callback - signals frame completion
static bool IRAM_ATTR vsync_callback(esp_lcd_panel_handle_t panel,
                                      const esp_lcd_rgb_panel_event_data_t* edata,
                                      void* user_ctx)
{
    BaseType_t high_task_woken = pdFALSE;
    if (s_vsync_sem) {
        xSemaphoreGiveFromISR(s_vsync_sem, &high_task_woken);
    }
    return high_task_woken == pdTRUE;
}

// LVGL flush callback
static void lvgl_flush_cb(lv_display_t* disp, const lv_area_t* area, uint8_t* px_map)
{
    esp_lcd_panel_handle_t panel = (esp_lcd_panel_handle_t)lv_display_get_user_data(disp);

    int offsetx1 = area->x1;
    int offsetx2 = area->x2;
    int offsety1 = area->y1;
    int offsety2 = area->y2;

    // Draw bitmap to panel
    esp_lcd_panel_draw_bitmap(panel, offsetx1, offsety1, offsetx2 + 1, offsety2 + 1, px_map);

    // Inform LVGL that flushing is done
    lv_display_flush_ready(disp);
}

// Initialize backlight PWM
static esp_err_t init_backlight(void)
{
    // Configure LEDC timer
    ledc_timer_config_t timer_conf = {
        .speed_mode = BACKLIGHT_LEDC_MODE,
        .duty_resolution = BACKLIGHT_LEDC_DUTY_RES,
        .timer_num = BACKLIGHT_LEDC_TIMER,
        .freq_hz = BACKLIGHT_LEDC_FREQUENCY,
        .clk_cfg = LEDC_AUTO_CLK,
    };
    esp_err_t ret = ledc_timer_config(&timer_conf);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to configure backlight timer: %s", esp_err_to_name(ret));
        return ret;
    }

    // Configure LEDC channel
    ledc_channel_config_t channel_conf = {
        .gpio_num = PIN_LCD_BACKLIGHT,
        .speed_mode = BACKLIGHT_LEDC_MODE,
        .channel = BACKLIGHT_LEDC_CHANNEL,
        .intr_type = LEDC_INTR_DISABLE,
        .timer_sel = BACKLIGHT_LEDC_TIMER,
        .duty = 0,
        .hpoint = 0,
    };
    ret = ledc_channel_config(&channel_conf);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to configure backlight channel: %s", esp_err_to_name(ret));
        return ret;
    }

    return ESP_OK;
}

// Allocate frame buffers in PSRAM
static esp_err_t allocate_frame_buffers(void)
{
    s_buffer_size = DISPLAY_WIDTH * DISPLAY_HEIGHT * sizeof(uint16_t);

    for (int i = 0; i < DISPLAY_BUFFER_COUNT; i++) {
        s_frame_buffers[i] = heap_caps_aligned_alloc(64, s_buffer_size,
                                                      MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
        if (s_frame_buffers[i] == NULL) {
            ESP_LOGE(TAG, "Failed to allocate frame buffer %d", i);
            // Free previously allocated buffers
            for (int j = 0; j < i; j++) {
                heap_caps_free(s_frame_buffers[j]);
                s_frame_buffers[j] = NULL;
            }
            return ESP_ERR_NO_MEM;
        }
        // Clear buffer to black
        memset(s_frame_buffers[i], 0, s_buffer_size);
        ESP_LOGI(TAG, "Frame buffer %d: %p (%u bytes)", i, s_frame_buffers[i], s_buffer_size);
    }

    return ESP_OK;
}

// Free frame buffers
static void free_frame_buffers(void)
{
    for (int i = 0; i < DISPLAY_BUFFER_COUNT; i++) {
        if (s_frame_buffers[i] != NULL) {
            heap_caps_free(s_frame_buffers[i]);
            s_frame_buffers[i] = NULL;
        }
    }
}

esp_err_t hal_display_init(const hal_display_config_t* config)
{
    if (s_initialized) {
        ESP_LOGW(TAG, "Display already initialized");
        return ESP_OK;
    }

    esp_err_t ret;

    // Apply configuration
    if (config != NULL) {
        s_backlight_level = config->backlight_level;
    }

    // Create VSYNC semaphore
    s_vsync_sem = xSemaphoreCreateBinary();
    if (s_vsync_sem == NULL) {
        ESP_LOGE(TAG, "Failed to create vsync semaphore");
        return ESP_ERR_NO_MEM;
    }

    // Initialize backlight
    ret = init_backlight();
    if (ret != ESP_OK) {
        vSemaphoreDelete(s_vsync_sem);
        return ret;
    }

    // Allocate frame buffers
    ret = allocate_frame_buffers();
    if (ret != ESP_OK) {
        vSemaphoreDelete(s_vsync_sem);
        return ret;
    }

    // Configure RGB panel
    esp_lcd_rgb_panel_config_t panel_config = {
        .clk_src = LCD_CLK_SRC_DEFAULT,
        .timings = {
            .pclk_hz = 16000000,        // 16MHz pixel clock
            .h_res = DISPLAY_WIDTH,
            .v_res = DISPLAY_HEIGHT,
            .hsync_pulse_width = 8,
            .hsync_back_porch = 50,
            .hsync_front_porch = 10,
            .vsync_pulse_width = 8,
            .vsync_back_porch = 20,
            .vsync_front_porch = 10,
            .flags = {
                .pclk_active_neg = false,
            },
        },
        .data_width = 16,               // RGB565
        .bits_per_pixel = 16,
        .num_fbs = DISPLAY_BUFFER_COUNT,
        .bounce_buffer_size_px = DISPLAY_WIDTH * 10,  // Bounce buffer for DMA
        .sram_trans_align = 8,
        .psram_trans_align = 64,
        .hsync_gpio_num = PIN_LCD_HSYNC,
        .vsync_gpio_num = PIN_LCD_VSYNC,
        .de_gpio_num = PIN_LCD_DE,
        .pclk_gpio_num = PIN_LCD_PCLK,
        .disp_gpio_num = -1,            // Not used
        .data_gpio_nums = {
            PIN_LCD_D0,  PIN_LCD_D1,  PIN_LCD_D2,  PIN_LCD_D3,
            PIN_LCD_D4,  PIN_LCD_D5,  PIN_LCD_D6,  PIN_LCD_D7,
            PIN_LCD_D8,  PIN_LCD_D9,  PIN_LCD_D10, PIN_LCD_D11,
            PIN_LCD_D12, PIN_LCD_D13, PIN_LCD_D14, PIN_LCD_D15,
        },
        .flags = {
            .fb_in_psram = true,        // Frame buffers in PSRAM
            .double_fb = false,         // We use triple buffering
            .no_fb = false,
            .bb_invalidate_cache = false,
        },
    };

    // Create RGB panel
    ret = esp_lcd_new_rgb_panel(&panel_config, &s_panel_handle);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to create RGB panel: %s", esp_err_to_name(ret));
        free_frame_buffers();
        vSemaphoreDelete(s_vsync_sem);
        return ret;
    }

    // Register VSYNC callback
    esp_lcd_rgb_panel_event_callbacks_t callbacks = {
        .on_vsync = vsync_callback,
    };
    esp_lcd_rgb_panel_register_event_callbacks(s_panel_handle, &callbacks, NULL);

    // Reset and initialize panel
    ret = esp_lcd_panel_reset(s_panel_handle);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to reset panel: %s", esp_err_to_name(ret));
        esp_lcd_panel_del(s_panel_handle);
        free_frame_buffers();
        vSemaphoreDelete(s_vsync_sem);
        return ret;
    }

    ret = esp_lcd_panel_init(s_panel_handle);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to init panel: %s", esp_err_to_name(ret));
        esp_lcd_panel_del(s_panel_handle);
        free_frame_buffers();
        vSemaphoreDelete(s_vsync_sem);
        return ret;
    }

    // Apply rotation if configured
    if (config != NULL && config->rotation_180) {
        esp_lcd_panel_mirror(s_panel_handle, true, true);
    }

    // Create LVGL display
    s_lv_display = lv_display_create(DISPLAY_WIDTH, DISPLAY_HEIGHT);
    if (s_lv_display == NULL) {
        ESP_LOGE(TAG, "Failed to create LVGL display");
        esp_lcd_panel_del(s_panel_handle);
        free_frame_buffers();
        vSemaphoreDelete(s_vsync_sem);
        return ESP_FAIL;
    }

    // Allocate LVGL draw buffers in PSRAM
    size_t lv_buf_size = DISPLAY_WIDTH * 100 * sizeof(lv_color_t);  // 100 lines
    s_lv_buf1 = (lv_color_t*)heap_caps_malloc(lv_buf_size, MALLOC_CAP_SPIRAM);
    s_lv_buf2 = (lv_color_t*)heap_caps_malloc(lv_buf_size, MALLOC_CAP_SPIRAM);
    if (s_lv_buf1 == NULL || s_lv_buf2 == NULL) {
        ESP_LOGE(TAG, "Failed to allocate LVGL buffers");
        lv_display_delete(s_lv_display);
        esp_lcd_panel_del(s_panel_handle);
        free_frame_buffers();
        vSemaphoreDelete(s_vsync_sem);
        if (s_lv_buf1) heap_caps_free(s_lv_buf1);
        if (s_lv_buf2) heap_caps_free(s_lv_buf2);
        return ESP_ERR_NO_MEM;
    }

    // Set LVGL buffers
    lv_display_set_buffers(s_lv_display, s_lv_buf1, s_lv_buf2, lv_buf_size,
                           LV_DISPLAY_RENDER_MODE_PARTIAL);

    // Set flush callback
    lv_display_set_flush_cb(s_lv_display, lvgl_flush_cb);

    // Store panel handle in display user data
    lv_display_set_user_data(s_lv_display, s_panel_handle);

    // Turn on backlight
    hal_display_set_backlight(s_backlight_level);

    s_initialized = true;
    ESP_LOGI(TAG, "Display initialized: %dx%d RGB565", DISPLAY_WIDTH, DISPLAY_HEIGHT);
    ESP_LOGI(TAG, "PSRAM buffers: %d × %u bytes", DISPLAY_BUFFER_COUNT, s_buffer_size);

    return ESP_OK;
}

void hal_display_deinit(void)
{
    if (!s_initialized) {
        return;
    }

    // Turn off backlight
    hal_display_set_backlight(0);

    // Delete LVGL display
    if (s_lv_display != NULL) {
        lv_display_delete(s_lv_display);
        s_lv_display = NULL;
    }

    // Free LVGL buffers
    if (s_lv_buf1 != NULL) {
        heap_caps_free(s_lv_buf1);
        s_lv_buf1 = NULL;
    }
    if (s_lv_buf2 != NULL) {
        heap_caps_free(s_lv_buf2);
        s_lv_buf2 = NULL;
    }

    // Delete panel
    if (s_panel_handle != NULL) {
        esp_lcd_panel_del(s_panel_handle);
        s_panel_handle = NULL;
    }

    // Free frame buffers
    free_frame_buffers();

    // Delete semaphore
    if (s_vsync_sem != NULL) {
        vSemaphoreDelete(s_vsync_sem);
        s_vsync_sem = NULL;
    }

    s_initialized = false;
    ESP_LOGI(TAG, "Display deinitialized");
}

void hal_display_set_backlight(int level)
{
    if (level < 0) level = 0;
    if (level > 100) level = 100;

    s_backlight_level = level;

    // Convert 0-100 to duty cycle (10-bit resolution = 0-1023)
    uint32_t duty = (level * 1023) / 100;
    ledc_set_duty(BACKLIGHT_LEDC_MODE, BACKLIGHT_LEDC_CHANNEL, duty);
    ledc_update_duty(BACKLIGHT_LEDC_MODE, BACKLIGHT_LEDC_CHANNEL);
}

int hal_display_get_backlight(void)
{
    return s_backlight_level;
}

void hal_display_enable(bool enable)
{
    if (s_panel_handle != NULL) {
        esp_lcd_panel_disp_on_off(s_panel_handle, enable);
    }
    if (enable) {
        hal_display_set_backlight(s_backlight_level);
    } else {
        ledc_set_duty(BACKLIGHT_LEDC_MODE, BACKLIGHT_LEDC_CHANNEL, 0);
        ledc_update_duty(BACKLIGHT_LEDC_MODE, BACKLIGHT_LEDC_CHANNEL);
    }
}

bool hal_display_is_ready(void)
{
    return s_initialized;
}

lv_display_t* hal_display_get_lv_display(void)
{
    return s_lv_display;
}

void hal_display_refresh(void)
{
    if (s_lv_display != NULL) {
        lv_obj_invalidate(lv_screen_active());
    }
}

esp_lcd_panel_handle_t hal_display_get_panel(void)
{
    return s_panel_handle;
}
```

---

### T038: Copy EEZ Studio UI Assets

- **Description:** Integrate user-provided EEZ Studio exports
- **Input:** User-provided `ui/` directory with EEZ exports
- **Output:** Files copied to `baroness-pukk/main/ui/`
- **Commands:**
```bash
cp -r /path/to/eez/export/* baroness-pukk/main/ui/
```
- **Validation:** `ui_init()` function exists in copied files
- **Blockers:** User must provide EEZ exports

---

### T039: Create UI Integration Layer

- **Description:** Bridge between vehicle_state and LVGL widgets
- **Input:** vehicle_state.h, EEZ-generated ui.h
- **Output:**
  - `baroness-pukk/main/app/ui_bindings.h`
  - `baroness-pukk/main/app/ui_bindings.cpp`
- **Commands:** None (file creation)
- **Validation:** UI updates when state changes
- **Blockers:** T038, T028

**Full File Content (`main/app/ui_bindings.h`):**

```cpp
/**
 * @file ui_bindings.h
 * @brief Bridge between vehicle state and LVGL UI widgets
 *
 * Connects VehicleState data to EEZ Studio-generated widgets:
 * - Speed display
 * - RPM display
 * - Odometer/Trip meters
 * - Clock
 * - Indicator icons
 * - Alerts
 */

#pragma once

#include <stdint.h>
#include "esp_err.h"

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Initialize UI bindings
 *
 * Must be called after:
 * - ui_init() from EEZ Studio
 * - vehicle_state_init()
 *
 * @return ESP_OK on success
 */
esp_err_t ui_bindings_init(void);

/**
 * @brief Update all UI elements from vehicle state
 *
 * Call this periodically (e.g., at 10Hz) to refresh the display.
 * Handles:
 * - Speed (analog and digital)
 * - RPM (analog and digital)
 * - Odometer
 * - Trip A/B
 * - Clock time
 * - Battery voltage
 */
void ui_bindings_update(void);

/**
 * @brief Update indicator icons
 *
 * Updates visibility/state of:
 * - High beam
 * - Neutral
 * - Left/Right turn signals
 * - Temperature warning
 *
 * @param high_beam High beam active
 * @param neutral Neutral indicator active
 * @param left_turn Left turn signal active
 * @param right_turn Right turn signal active
 * @param temp_warn Temperature warning active
 */
void ui_bindings_set_indicators(bool high_beam, bool neutral,
                                 bool left_turn, bool right_turn,
                                 bool temp_warn);

/**
 * @brief Show/hide alert overlay
 *
 * @param alert_type Alert type (0=none, 1=info, 2=warning, 3=critical)
 * @param message Alert message text (NULL to hide)
 */
void ui_bindings_show_alert(int alert_type, const char* message);

/**
 * @brief Set current screen
 *
 * @param screen_id Screen identifier from EEZ Studio
 */
void ui_bindings_set_screen(int screen_id);

/**
 * @brief Get current screen ID
 *
 * @return Current screen identifier
 */
int ui_bindings_get_current_screen(void);

/**
 * @brief Update clock display
 *
 * @param hour Hour (0-23)
 * @param minute Minute (0-59)
 */
void ui_bindings_set_clock(uint8_t hour, uint8_t minute);

/**
 * @brief Force refresh of all UI elements
 */
void ui_bindings_refresh_all(void);

#ifdef __cplusplus
}
#endif
```

**Full File Content (`main/app/ui_bindings.cpp`):**

```cpp
/**
 * @file ui_bindings.cpp
 * @brief UI bindings implementation
 */

#include "ui_bindings.h"
#include "../state/vehicle_state.h"
#include "../ui/ui.h"  // EEZ Studio generated

#include <stdio.h>
#include <string.h>
#include "esp_log.h"
#include "lvgl.h"

static const char* TAG = "ui_bindings";

// Screen IDs (must match EEZ Studio project)
enum {
    SCREEN_MAIN = 0,
    SCREEN_MENU = 1,
    SCREEN_SETTINGS = 2,
    SCREEN_TRIP = 3,
    SCREEN_ABOUT = 4,
};

// Current screen
static int s_current_screen = SCREEN_MAIN;

// Previous values for change detection
static float s_last_speed = -1.0f;
static float s_last_rpm = -1.0f;
static float s_last_odometer = -1.0f;
static float s_last_trip_a = -1.0f;
static float s_last_trip_b = -1.0f;
static float s_last_voltage = -1.0f;

// Indicator states
static uint8_t s_last_indicators = 0xFF;  // Force initial update

// String buffers for formatted values
static char s_speed_str[8];
static char s_rpm_str[8];
static char s_odo_str[16];
static char s_trip_str[16];
static char s_voltage_str[8];
static char s_clock_str[8];

// Helper to format speed
static void format_speed(float speed_kmh, char* buf, size_t len)
{
    int speed_int = (int)(speed_kmh + 0.5f);
    if (speed_int < 0) speed_int = 0;
    if (speed_int > 299) speed_int = 299;
    snprintf(buf, len, "%d", speed_int);
}

// Helper to format RPM
static void format_rpm(float rpm, char* buf, size_t len)
{
    int rpm_int = (int)(rpm + 0.5f);
    if (rpm_int < 0) rpm_int = 0;
    if (rpm_int > 15000) rpm_int = 15000;

    if (rpm_int >= 10000) {
        snprintf(buf, len, "%d.%dk", rpm_int / 1000, (rpm_int % 1000) / 100);
    } else {
        snprintf(buf, len, "%d", rpm_int);
    }
}

// Helper to format odometer
static void format_odometer(float km, char* buf, size_t len)
{
    snprintf(buf, len, "%07.1f", km);
}

// Helper to format trip meter
static void format_trip(float km, char* buf, size_t len)
{
    snprintf(buf, len, "%.1f", km);
}

// Helper to format voltage
static void format_voltage(float volts, char* buf, size_t len)
{
    snprintf(buf, len, "%.1fV", volts);
}

esp_err_t ui_bindings_init(void)
{
    ESP_LOGI(TAG, "Initializing UI bindings");

    // Reset state tracking
    s_last_speed = -1.0f;
    s_last_rpm = -1.0f;
    s_last_odometer = -1.0f;
    s_last_trip_a = -1.0f;
    s_last_trip_b = -1.0f;
    s_last_voltage = -1.0f;
    s_last_indicators = 0xFF;
    s_current_screen = SCREEN_MAIN;

    // Initial update
    ui_bindings_refresh_all();

    ESP_LOGI(TAG, "UI bindings initialized");
    return ESP_OK;
}

void ui_bindings_update(void)
{
    vehicle_state_t state;
    vehicle_state_get(&state);

    // Update speed if changed (threshold 0.5 km/h)
    if (fabsf(state.speed_kmh - s_last_speed) > 0.5f) {
        s_last_speed = state.speed_kmh;
        format_speed(state.speed_kmh, s_speed_str, sizeof(s_speed_str));

        // Update digital speed label
        // Note: Actual widget names come from EEZ Studio project
        lv_obj_t* lbl_speed = lv_obj_get_child(lv_screen_active(), /* speed label index */0);
        if (lbl_speed != NULL && lv_obj_check_type(lbl_speed, &lv_label_class)) {
            lv_label_set_text(lbl_speed, s_speed_str);
        }

        // Update analog gauge if present
        // lv_arc_set_value() or similar
    }

    // Update RPM if changed (threshold 50 RPM)
    if (fabsf(state.rpm - s_last_rpm) > 50.0f) {
        s_last_rpm = state.rpm;
        format_rpm(state.rpm, s_rpm_str, sizeof(s_rpm_str));

        // Update RPM display widget
        // Widget lookup would be done here
    }

    // Update odometer if changed (threshold 0.1 km)
    if (fabsf(state.odometer_km - s_last_odometer) > 0.05f) {
        s_last_odometer = state.odometer_km;
        format_odometer(state.odometer_km, s_odo_str, sizeof(s_odo_str));

        // Update odometer widget
    }

    // Update trip A if changed
    if (fabsf(state.trip_a_km - s_last_trip_a) > 0.05f) {
        s_last_trip_a = state.trip_a_km;
        format_trip(state.trip_a_km, s_trip_str, sizeof(s_trip_str));

        // Update trip A widget
    }

    // Update trip B if changed
    if (fabsf(state.trip_b_km - s_last_trip_b) > 0.05f) {
        s_last_trip_b = state.trip_b_km;
        format_trip(state.trip_b_km, s_trip_str, sizeof(s_trip_str));

        // Update trip B widget
    }

    // Update voltage if changed (threshold 0.1V)
    if (fabsf(state.battery_voltage - s_last_voltage) > 0.1f) {
        s_last_voltage = state.battery_voltage;
        format_voltage(state.battery_voltage, s_voltage_str, sizeof(s_voltage_str));

        // Update voltage widget
    }

    // Update indicators if changed
    uint8_t indicators =
        (state.high_beam ? 0x01 : 0) |
        (state.neutral ? 0x02 : 0) |
        (state.left_turn ? 0x04 : 0) |
        (state.right_turn ? 0x08 : 0) |
        (state.temp_warning ? 0x10 : 0);

    if (indicators != s_last_indicators) {
        s_last_indicators = indicators;
        ui_bindings_set_indicators(
            state.high_beam,
            state.neutral,
            state.left_turn,
            state.right_turn,
            state.temp_warning
        );
    }
}

void ui_bindings_set_indicators(bool high_beam, bool neutral,
                                 bool left_turn, bool right_turn,
                                 bool temp_warn)
{
    // Indicator widgets are typically image objects with visibility toggled
    // Widget references would be obtained from EEZ Studio UI definitions

    // Example pattern for each indicator:
    // lv_obj_t* icon_high_beam = ui_get_widget("icon_high_beam");
    // if (icon_high_beam) {
    //     if (high_beam) {
    //         lv_obj_remove_flag(icon_high_beam, LV_OBJ_FLAG_HIDDEN);
    //     } else {
    //         lv_obj_add_flag(icon_high_beam, LV_OBJ_FLAG_HIDDEN);
    //     }
    // }

    // For turn signals, we may also want blinking animation
    // This would use LVGL animation or timer callbacks
}

void ui_bindings_show_alert(int alert_type, const char* message)
{
    // Alert overlay handling
    // alert_type: 0=hide, 1=info, 2=warning, 3=critical

    if (message == NULL || alert_type == 0) {
        // Hide alert overlay
        // lv_obj_add_flag(ui_alert_panel, LV_OBJ_FLAG_HIDDEN);
        return;
    }

    // Set alert message
    // lv_label_set_text(ui_alert_message, message);

    // Set alert style based on type
    // lv_color_t colors[] = {
    //     lv_color_hex(0x00FF00),  // info - green
    //     lv_color_hex(0xFFAA00),  // warning - amber
    //     lv_color_hex(0xFF0000),  // critical - red
    // };

    // Show alert overlay
    // lv_obj_remove_flag(ui_alert_panel, LV_OBJ_FLAG_HIDDEN);
}

void ui_bindings_set_screen(int screen_id)
{
    if (screen_id == s_current_screen) {
        return;
    }

    s_current_screen = screen_id;

    // Load screen from EEZ Studio
    // lv_screen_load() or equivalent EEZ function
    // ui_load_screen(screen_id);

    ESP_LOGI(TAG, "Screen changed to %d", screen_id);
}

int ui_bindings_get_current_screen(void)
{
    return s_current_screen;
}

void ui_bindings_set_clock(uint8_t hour, uint8_t minute)
{
    snprintf(s_clock_str, sizeof(s_clock_str), "%02d:%02d", hour, minute);

    // Update clock widget
    // lv_label_set_text(ui_clock_label, s_clock_str);
}

void ui_bindings_refresh_all(void)
{
    // Force update of all values by resetting thresholds
    s_last_speed = -1.0f;
    s_last_rpm = -1.0f;
    s_last_odometer = -1.0f;
    s_last_trip_a = -1.0f;
    s_last_trip_b = -1.0f;
    s_last_voltage = -1.0f;
    s_last_indicators = 0xFF;

    // Trigger full update
    ui_bindings_update();

    ESP_LOGI(TAG, "Full UI refresh complete");
}
```

---

## Phase 7: Application Logic Layer

---

### T040: Create Navigation Module

- **Description:** Menu navigation state machine
- **Input:** Button events, settings
- **Output:**
  - `baroness-pukk/main/app/app_navigation.h`
  - `baroness-pukk/main/app/app_navigation.cpp`
- **Commands:** None (file creation)
- **Validation:** Button presses navigate menus
- **Blockers:** T034, T029

**Full File Content (`main/app/app_navigation.h`):**

```cpp
/**
 * @file app_navigation.h
 * @brief Menu navigation state machine
 *
 * Handles button input to navigate between screens and menu items:
 * - MODE button: Short press cycles screens, long press enters menu
 * - SELECT button: Short press selects/confirms, long press goes back
 * - Very long press on SELECT: Reset trip meter
 */

#pragma once

#include <stdint.h>
#include "esp_err.h"
#include "../state/state_events.h"

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Navigation state enumeration
 */
typedef enum {
    NAV_STATE_MAIN,         // Main speedo/tacho display
    NAV_STATE_TRIP,         // Trip meter display
    NAV_STATE_CLOCK,        // Clock display
    NAV_STATE_MENU,         // Settings menu
    NAV_STATE_MENU_THEME,   // Theme selection submenu
    NAV_STATE_MENU_UNITS,   // Units selection submenu
    NAV_STATE_MENU_CLOCK,   // Clock set submenu
    NAV_STATE_MENU_ABOUT,   // About/version screen
} nav_state_t;

/**
 * @brief Menu item structure
 */
typedef struct {
    const char* label;
    nav_state_t target_state;
    void (*action)(void);
} nav_menu_item_t;

/**
 * @brief Initialize navigation module
 *
 * @return ESP_OK on success
 */
esp_err_t app_navigation_init(void);

/**
 * @brief Process button event
 *
 * @param button_id Button that was pressed (BUTTON_MODE or BUTTON_SELECT)
 * @param press_type Type of press (short, long, very_long)
 */
void app_navigation_handle_button(button_id_t button_id, button_press_t press_type);

/**
 * @brief Get current navigation state
 *
 * @return Current nav_state_t
 */
nav_state_t app_navigation_get_state(void);

/**
 * @brief Navigate to specific state
 *
 * @param state Target navigation state
 */
void app_navigation_goto(nav_state_t state);

/**
 * @brief Navigate back one level
 */
void app_navigation_back(void);

/**
 * @brief Get currently selected menu index
 *
 * @return Selected menu item index (0-based)
 */
int app_navigation_get_menu_index(void);

/**
 * @brief Move menu selection up
 */
void app_navigation_menu_up(void);

/**
 * @brief Move menu selection down
 */
void app_navigation_menu_down(void);

/**
 * @brief Confirm current menu selection
 */
void app_navigation_menu_select(void);

/**
 * @brief Check if currently in a menu state
 *
 * @return true if in any menu state
 */
bool app_navigation_in_menu(void);

/**
 * @brief Get timeout for auto-return to main screen (ms)
 *
 * @return Timeout in milliseconds, 0 if disabled
 */
uint32_t app_navigation_get_timeout(void);

/**
 * @brief Reset auto-return timeout
 */
void app_navigation_reset_timeout(void);

#ifdef __cplusplus
}
#endif
```

**Full File Content (`main/app/app_navigation.cpp`):**

```cpp
/**
 * @file app_navigation.cpp
 * @brief Navigation state machine implementation
 */

#include "app_navigation.h"
#include "ui_bindings.h"
#include "app_theme.h"
#include "../state/settings.h"
#include "../state/vehicle_state.h"

#include "esp_log.h"
#include "esp_timer.h"

static const char* TAG = "navigation";

// Current navigation state
static nav_state_t s_current_state = NAV_STATE_MAIN;
static nav_state_t s_previous_state = NAV_STATE_MAIN;

// Menu state
static int s_menu_index = 0;
static int s_submenu_index = 0;

// Timeout tracking
static int64_t s_last_activity_time = 0;
static const uint32_t MENU_TIMEOUT_MS = 30000;  // 30 seconds

// Main menu items
static const nav_menu_item_t s_main_menu[] = {
    { "Theme",    NAV_STATE_MENU_THEME, NULL },
    { "Units",    NAV_STATE_MENU_UNITS, NULL },
    { "Clock",    NAV_STATE_MENU_CLOCK, NULL },
    { "About",    NAV_STATE_MENU_ABOUT, NULL },
};
static const int s_main_menu_count = sizeof(s_main_menu) / sizeof(s_main_menu[0]);

// Theme names
static const char* s_theme_names[] = {
    "Neon Mint",
    "Amber Classic",
    "Ice White",
    "Hot Pink",
    "Toxic Green",
};
static const int s_theme_count = 5;

// Unit options
static const char* s_unit_options[] = {
    "Metric (km/h)",
    "Imperial (mph)",
};
static const int s_unit_count = 2;

// Forward declarations
static void handle_main_button(button_id_t button_id, button_press_t press_type);
static void handle_trip_button(button_id_t button_id, button_press_t press_type);
static void handle_menu_button(button_id_t button_id, button_press_t press_type);
static void handle_submenu_button(button_id_t button_id, button_press_t press_type);
static void update_screen_for_state(nav_state_t state);

// Get current time in milliseconds
static int64_t get_time_ms(void)
{
    return esp_timer_get_time() / 1000;
}

esp_err_t app_navigation_init(void)
{
    ESP_LOGI(TAG, "Initializing navigation");

    s_current_state = NAV_STATE_MAIN;
    s_previous_state = NAV_STATE_MAIN;
    s_menu_index = 0;
    s_submenu_index = 0;
    s_last_activity_time = get_time_ms();

    // Set initial screen
    update_screen_for_state(s_current_state);

    ESP_LOGI(TAG, "Navigation initialized");
    return ESP_OK;
}

void app_navigation_handle_button(button_id_t button_id, button_press_t press_type)
{
    // Reset timeout on any button activity
    s_last_activity_time = get_time_ms();

    ESP_LOGD(TAG, "Button %d, press type %d, state %d",
             button_id, press_type, s_current_state);

    switch (s_current_state) {
        case NAV_STATE_MAIN:
        case NAV_STATE_CLOCK:
            handle_main_button(button_id, press_type);
            break;

        case NAV_STATE_TRIP:
            handle_trip_button(button_id, press_type);
            break;

        case NAV_STATE_MENU:
            handle_menu_button(button_id, press_type);
            break;

        case NAV_STATE_MENU_THEME:
        case NAV_STATE_MENU_UNITS:
        case NAV_STATE_MENU_CLOCK:
        case NAV_STATE_MENU_ABOUT:
            handle_submenu_button(button_id, press_type);
            break;
    }
}

static void handle_main_button(button_id_t button_id, button_press_t press_type)
{
    if (button_id == BUTTON_MODE) {
        if (press_type == PRESS_SHORT) {
            // Cycle through main displays
            if (s_current_state == NAV_STATE_MAIN) {
                app_navigation_goto(NAV_STATE_TRIP);
            } else if (s_current_state == NAV_STATE_TRIP) {
                app_navigation_goto(NAV_STATE_CLOCK);
            } else {
                app_navigation_goto(NAV_STATE_MAIN);
            }
        } else if (press_type == PRESS_LONG) {
            // Enter settings menu
            app_navigation_goto(NAV_STATE_MENU);
        }
    } else if (button_id == BUTTON_SELECT) {
        if (press_type == PRESS_SHORT) {
            // Toggle trip display or other action
            app_navigation_goto(NAV_STATE_TRIP);
        }
    }
}

static void handle_trip_button(button_id_t button_id, button_press_t press_type)
{
    if (button_id == BUTTON_MODE) {
        if (press_type == PRESS_SHORT) {
            // Cycle to next display
            app_navigation_goto(NAV_STATE_CLOCK);
        } else if (press_type == PRESS_LONG) {
            app_navigation_goto(NAV_STATE_MENU);
        }
    } else if (button_id == BUTTON_SELECT) {
        if (press_type == PRESS_SHORT) {
            // Toggle between Trip A and Trip B
            // This would toggle a display mode
        } else if (press_type == PRESS_VERY_LONG) {
            // Reset current trip meter
            vehicle_state_reset_trip_a();
            ESP_LOGI(TAG, "Trip A reset");
        }
    }
}

static void handle_menu_button(button_id_t button_id, button_press_t press_type)
{
    if (button_id == BUTTON_MODE) {
        if (press_type == PRESS_SHORT) {
            // Move down in menu
            s_menu_index = (s_menu_index + 1) % s_main_menu_count;
            ESP_LOGD(TAG, "Menu index: %d", s_menu_index);
        } else if (press_type == PRESS_LONG) {
            // Exit menu
            app_navigation_back();
        }
    } else if (button_id == BUTTON_SELECT) {
        if (press_type == PRESS_SHORT) {
            // Select current menu item
            app_navigation_menu_select();
        } else if (press_type == PRESS_LONG) {
            // Back
            app_navigation_back();
        }
    }
}

static void handle_submenu_button(button_id_t button_id, button_press_t press_type)
{
    int max_items = 0;

    switch (s_current_state) {
        case NAV_STATE_MENU_THEME:
            max_items = s_theme_count;
            break;
        case NAV_STATE_MENU_UNITS:
            max_items = s_unit_count;
            break;
        case NAV_STATE_MENU_CLOCK:
            max_items = 2;  // Hour and minute
            break;
        case NAV_STATE_MENU_ABOUT:
            max_items = 0;  // No selection
            break;
        default:
            break;
    }

    if (button_id == BUTTON_MODE) {
        if (press_type == PRESS_SHORT && max_items > 0) {
            // Cycle through submenu items
            s_submenu_index = (s_submenu_index + 1) % max_items;
        } else if (press_type == PRESS_LONG) {
            app_navigation_back();
        }
    } else if (button_id == BUTTON_SELECT) {
        if (press_type == PRESS_SHORT) {
            // Apply selection
            switch (s_current_state) {
                case NAV_STATE_MENU_THEME:
                    app_theme_set((theme_id_t)s_submenu_index);
                    settings_set_theme(s_submenu_index);
                    ESP_LOGI(TAG, "Theme set to %s", s_theme_names[s_submenu_index]);
                    break;

                case NAV_STATE_MENU_UNITS:
                    settings_set_units_metric(s_submenu_index == 0);
                    ESP_LOGI(TAG, "Units set to %s", s_unit_options[s_submenu_index]);
                    break;

                case NAV_STATE_MENU_CLOCK:
                    // Clock setting would increment hour/minute
                    break;

                case NAV_STATE_MENU_ABOUT:
                    // About screen, just go back
                    app_navigation_back();
                    break;

                default:
                    break;
            }
        } else if (press_type == PRESS_LONG) {
            app_navigation_back();
        }
    }
}

static void update_screen_for_state(nav_state_t state)
{
    // Map navigation state to UI screen
    int screen_id = 0;

    switch (state) {
        case NAV_STATE_MAIN:
            screen_id = 0;  // Main speedo screen
            break;
        case NAV_STATE_TRIP:
            screen_id = 0;  // Same screen, different mode
            break;
        case NAV_STATE_CLOCK:
            screen_id = 0;  // Same screen, clock mode
            break;
        case NAV_STATE_MENU:
        case NAV_STATE_MENU_THEME:
        case NAV_STATE_MENU_UNITS:
        case NAV_STATE_MENU_CLOCK:
            screen_id = 1;  // Menu screen
            break;
        case NAV_STATE_MENU_ABOUT:
            screen_id = 2;  // About screen
            break;
    }

    ui_bindings_set_screen(screen_id);
}

nav_state_t app_navigation_get_state(void)
{
    return s_current_state;
}

void app_navigation_goto(nav_state_t state)
{
    s_previous_state = s_current_state;
    s_current_state = state;
    s_last_activity_time = get_time_ms();

    // Reset submenu index when entering new state
    s_submenu_index = 0;

    // If entering theme submenu, set index to current theme
    if (state == NAV_STATE_MENU_THEME) {
        s_submenu_index = settings_get_theme();
    } else if (state == NAV_STATE_MENU_UNITS) {
        s_submenu_index = settings_get_units_metric() ? 0 : 1;
    }

    update_screen_for_state(state);
    ESP_LOGI(TAG, "Navigation: %d -> %d", s_previous_state, s_current_state);
}

void app_navigation_back(void)
{
    nav_state_t target = NAV_STATE_MAIN;

    switch (s_current_state) {
        case NAV_STATE_MENU:
            target = NAV_STATE_MAIN;
            break;
        case NAV_STATE_MENU_THEME:
        case NAV_STATE_MENU_UNITS:
        case NAV_STATE_MENU_CLOCK:
        case NAV_STATE_MENU_ABOUT:
            target = NAV_STATE_MENU;
            break;
        case NAV_STATE_TRIP:
        case NAV_STATE_CLOCK:
            target = NAV_STATE_MAIN;
            break;
        default:
            target = NAV_STATE_MAIN;
            break;
    }

    app_navigation_goto(target);
}

int app_navigation_get_menu_index(void)
{
    return s_menu_index;
}

void app_navigation_menu_up(void)
{
    if (s_menu_index > 0) {
        s_menu_index--;
    } else {
        s_menu_index = s_main_menu_count - 1;
    }
}

void app_navigation_menu_down(void)
{
    s_menu_index = (s_menu_index + 1) % s_main_menu_count;
}

void app_navigation_menu_select(void)
{
    if (s_current_state == NAV_STATE_MENU && s_menu_index < s_main_menu_count) {
        nav_state_t target = s_main_menu[s_menu_index].target_state;
        app_navigation_goto(target);
    }
}

bool app_navigation_in_menu(void)
{
    return s_current_state >= NAV_STATE_MENU;
}

uint32_t app_navigation_get_timeout(void)
{
    if (!app_navigation_in_menu()) {
        return 0;
    }
    return MENU_TIMEOUT_MS;
}

void app_navigation_reset_timeout(void)
{
    s_last_activity_time = get_time_ms();
}
```

---

### T041: Create Theme Module

- **Description:** Color theme management
- **Input:** lv_conf.h, settings
- **Output:**
  - `baroness-pukk/main/app/app_theme.h`
  - `baroness-pukk/main/app/app_theme.cpp`
- **Commands:** None (file creation)
- **Validation:** Theme changes apply to UI
- **Blockers:** T029

**5 Preset Themes:**
```c
static const theme_colors_t THEMES[5] = {
    { 0x00FF88, 0x00FFFF, 0x0A0A0A },  // Neon Mint
    { 0xFFAA00, 0xFF6600, 0x0A0A0A },  // Amber Classic
    { 0xFFFFFF, 0x00AAFF, 0x0A0A0A },  // Ice White
    { 0xFF0080, 0xFF00FF, 0x0A0A0A },  // Hot Pink
    { 0x00FF00, 0x88FF00, 0x0A0A0A },  // Toxic Green
};
```

**Full File Content (`main/app/app_theme.h`):**

```cpp
/**
 * @file app_theme.h
 * @brief Color theme management for Pukk dashboard
 *
 * Provides 5 preset themes and applies them to LVGL styles:
 * - Neon Mint (default)
 * - Amber Classic
 * - Ice White
 * - Hot Pink
 * - Toxic Green
 */

#pragma once

#include <stdint.h>
#include "esp_err.h"
#include "lvgl.h"

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Theme identifier enumeration
 */
typedef enum {
    THEME_NEON_MINT = 0,
    THEME_AMBER_CLASSIC,
    THEME_ICE_WHITE,
    THEME_HOT_PINK,
    THEME_TOXIC_GREEN,
    THEME_COUNT
} theme_id_t;

/**
 * @brief Theme color structure
 */
typedef struct {
    uint32_t primary;       // Main accent color (gauges, highlights)
    uint32_t secondary;     // Secondary accent color (glow, effects)
    uint32_t background;    // Background color
    uint32_t text;          // Primary text color
    uint32_t text_dim;      // Dimmed text color
    uint32_t indicator_on;  // Indicator active color
    uint32_t indicator_off; // Indicator inactive color
    uint32_t warning;       // Warning color
    uint32_t danger;        // Danger/critical color
} theme_colors_t;

/**
 * @brief Initialize theme module
 *
 * Loads theme from settings and applies to LVGL.
 *
 * @return ESP_OK on success
 */
esp_err_t app_theme_init(void);

/**
 * @brief Set and apply a theme
 *
 * @param theme_id Theme to apply
 * @return ESP_OK on success, ESP_ERR_INVALID_ARG if invalid theme
 */
esp_err_t app_theme_set(theme_id_t theme_id);

/**
 * @brief Get current theme ID
 *
 * @return Current theme_id_t
 */
theme_id_t app_theme_get_current(void);

/**
 * @brief Get theme name string
 *
 * @param theme_id Theme to get name for
 * @return Theme name string
 */
const char* app_theme_get_name(theme_id_t theme_id);

/**
 * @brief Get theme colors
 *
 * @param theme_id Theme to get colors for
 * @return Pointer to theme_colors_t structure
 */
const theme_colors_t* app_theme_get_colors(theme_id_t theme_id);

/**
 * @brief Get current theme colors
 *
 * @return Pointer to current theme_colors_t
 */
const theme_colors_t* app_theme_get_current_colors(void);

/**
 * @brief Apply current theme to all UI elements
 *
 * Call this to refresh UI after theme change.
 */
void app_theme_apply(void);

/**
 * @brief Get LVGL color from theme primary
 *
 * @return lv_color_t for primary color
 */
lv_color_t app_theme_color_primary(void);

/**
 * @brief Get LVGL color from theme secondary
 *
 * @return lv_color_t for secondary color
 */
lv_color_t app_theme_color_secondary(void);

/**
 * @brief Get LVGL color from theme background
 *
 * @return lv_color_t for background color
 */
lv_color_t app_theme_color_background(void);

/**
 * @brief Get LVGL color from theme text
 *
 * @return lv_color_t for text color
 */
lv_color_t app_theme_color_text(void);

#ifdef __cplusplus
}
#endif
```

**Full File Content (`main/app/app_theme.cpp`):**

```cpp
/**
 * @file app_theme.cpp
 * @brief Theme module implementation
 */

#include "app_theme.h"
#include "../state/settings.h"

#include "esp_log.h"
#include "lvgl.h"

static const char* TAG = "theme";

// Theme definitions
static const theme_colors_t s_themes[THEME_COUNT] = {
    // THEME_NEON_MINT
    {
        .primary       = 0x00FF88,
        .secondary     = 0x00FFFF,
        .background    = 0x0A0A0A,
        .text          = 0x00FF88,
        .text_dim      = 0x006644,
        .indicator_on  = 0x00FF88,
        .indicator_off = 0x333333,
        .warning       = 0xFFAA00,
        .danger        = 0xFF0000,
    },
    // THEME_AMBER_CLASSIC
    {
        .primary       = 0xFFAA00,
        .secondary     = 0xFF6600,
        .background    = 0x0A0A0A,
        .text          = 0xFFAA00,
        .text_dim      = 0x885500,
        .indicator_on  = 0xFFAA00,
        .indicator_off = 0x333333,
        .warning       = 0xFFFF00,
        .danger        = 0xFF0000,
    },
    // THEME_ICE_WHITE
    {
        .primary       = 0xFFFFFF,
        .secondary     = 0x00AAFF,
        .background    = 0x0A0A0A,
        .text          = 0xFFFFFF,
        .text_dim      = 0x888888,
        .indicator_on  = 0xFFFFFF,
        .indicator_off = 0x333333,
        .warning       = 0xFFAA00,
        .danger        = 0xFF0000,
    },
    // THEME_HOT_PINK
    {
        .primary       = 0xFF0080,
        .secondary     = 0xFF00FF,
        .background    = 0x0A0A0A,
        .text          = 0xFF0080,
        .text_dim      = 0x880044,
        .indicator_on  = 0xFF0080,
        .indicator_off = 0x333333,
        .warning       = 0xFFAA00,
        .danger        = 0xFF0000,
    },
    // THEME_TOXIC_GREEN
    {
        .primary       = 0x00FF00,
        .secondary     = 0x88FF00,
        .background    = 0x0A0A0A,
        .text          = 0x00FF00,
        .text_dim      = 0x008800,
        .indicator_on  = 0x00FF00,
        .indicator_off = 0x333333,
        .warning       = 0xFFAA00,
        .danger        = 0xFF0000,
    },
};

// Theme names
static const char* s_theme_names[THEME_COUNT] = {
    "Neon Mint",
    "Amber Classic",
    "Ice White",
    "Hot Pink",
    "Toxic Green",
};

// Current theme
static theme_id_t s_current_theme = THEME_NEON_MINT;

// LVGL style references (would be set during UI initialization)
static lv_style_t* s_style_main = NULL;
static lv_style_t* s_style_text = NULL;
static lv_style_t* s_style_indicator = NULL;

esp_err_t app_theme_init(void)
{
    ESP_LOGI(TAG, "Initializing theme module");

    // Load theme from settings
    int saved_theme = settings_get_theme();
    if (saved_theme >= 0 && saved_theme < THEME_COUNT) {
        s_current_theme = (theme_id_t)saved_theme;
    } else {
        s_current_theme = THEME_NEON_MINT;
    }

    ESP_LOGI(TAG, "Theme initialized: %s", s_theme_names[s_current_theme]);

    // Apply theme to UI
    app_theme_apply();

    return ESP_OK;
}

esp_err_t app_theme_set(theme_id_t theme_id)
{
    if (theme_id >= THEME_COUNT) {
        ESP_LOGE(TAG, "Invalid theme ID: %d", theme_id);
        return ESP_ERR_INVALID_ARG;
    }

    if (theme_id == s_current_theme) {
        return ESP_OK;
    }

    s_current_theme = theme_id;
    ESP_LOGI(TAG, "Theme changed to: %s", s_theme_names[s_current_theme]);

    // Apply new theme
    app_theme_apply();

    return ESP_OK;
}

theme_id_t app_theme_get_current(void)
{
    return s_current_theme;
}

const char* app_theme_get_name(theme_id_t theme_id)
{
    if (theme_id >= THEME_COUNT) {
        return "Unknown";
    }
    return s_theme_names[theme_id];
}

const theme_colors_t* app_theme_get_colors(theme_id_t theme_id)
{
    if (theme_id >= THEME_COUNT) {
        theme_id = THEME_NEON_MINT;
    }
    return &s_themes[theme_id];
}

const theme_colors_t* app_theme_get_current_colors(void)
{
    return &s_themes[s_current_theme];
}

void app_theme_apply(void)
{
    const theme_colors_t* colors = &s_themes[s_current_theme];

    // Apply to LVGL default theme
    lv_display_t* disp = lv_display_get_default();
    if (disp == NULL) {
        ESP_LOGW(TAG, "No display available for theme application");
        return;
    }

    // Create or update theme
    lv_theme_t* theme = lv_theme_default_init(
        disp,
        lv_color_hex(colors->primary),
        lv_color_hex(colors->secondary),
        true,  // Dark mode
        LV_FONT_DEFAULT
    );

    if (theme != NULL) {
        lv_display_set_theme(disp, theme);
    }

    // Update individual styles if they exist
    if (s_style_main != NULL) {
        lv_style_set_bg_color(s_style_main, lv_color_hex(colors->background));
    }

    if (s_style_text != NULL) {
        lv_style_set_text_color(s_style_text, lv_color_hex(colors->text));
    }

    if (s_style_indicator != NULL) {
        lv_style_set_bg_color(s_style_indicator, lv_color_hex(colors->indicator_on));
    }

    // Force screen refresh
    lv_obj_t* screen = lv_screen_active();
    if (screen != NULL) {
        lv_obj_invalidate(screen);
    }

    ESP_LOGI(TAG, "Theme applied: primary=0x%06lX, secondary=0x%06lX",
             colors->primary, colors->secondary);
}

lv_color_t app_theme_color_primary(void)
{
    return lv_color_hex(s_themes[s_current_theme].primary);
}

lv_color_t app_theme_color_secondary(void)
{
    return lv_color_hex(s_themes[s_current_theme].secondary);
}

lv_color_t app_theme_color_background(void)
{
    return lv_color_hex(s_themes[s_current_theme].background);
}

lv_color_t app_theme_color_text(void)
{
    return lv_color_hex(s_themes[s_current_theme].text);
}
```

---

### T042: Create Alerts Module

- **Description:** Alert state management and display
- **Input:** vehicle_state, hal_mcp23017
- **Output:**
  - `baroness-pukk/main/app/app_alerts.h`
  - `baroness-pukk/main/app/app_alerts.cpp`
- **Commands:** None (file creation)
- **Validation:** Alerts display correctly
- **Blockers:** T028, T039

**Full File Content (`main/app/app_alerts.h`):**

```cpp
/**
 * @file app_alerts.h
 * @brief Alert state management and display
 *
 * Manages dashboard alerts and warnings:
 * - Low voltage warning
 * - High temperature warning
 * - Overspeed warning
 * - Service reminders
 */

#pragma once

#include <stdint.h>
#include "esp_err.h"

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Alert severity levels
 */
typedef enum {
    ALERT_NONE = 0,
    ALERT_INFO,         // Informational (blue/white)
    ALERT_WARNING,      // Warning (amber/yellow)
    ALERT_CRITICAL,     // Critical (red)
} alert_severity_t;

/**
 * @brief Alert type enumeration
 */
typedef enum {
    ALERT_TYPE_NONE = 0,
    ALERT_TYPE_LOW_VOLTAGE,
    ALERT_TYPE_HIGH_TEMP,
    ALERT_TYPE_OVERSPEED,
    ALERT_TYPE_SERVICE_DUE,
    ALERT_TYPE_CUSTOM,
    ALERT_TYPE_COUNT
} alert_type_t;

/**
 * @brief Alert structure
 */
typedef struct {
    alert_type_t type;
    alert_severity_t severity;
    const char* message;
    uint32_t timestamp_ms;
    bool acknowledged;
} alert_t;

/**
 * @brief Alert configuration thresholds
 */
typedef struct {
    float low_voltage_threshold;    // Volts (default: 11.5V)
    float high_voltage_threshold;   // Volts (default: 15.0V)
    float overspeed_threshold;      // km/h (default: 120 km/h)
    uint32_t service_interval_km;   // km (default: 5000 km)
} alert_config_t;

/**
 * @brief Initialize alerts module
 *
 * @param config Alert configuration (NULL for defaults)
 * @return ESP_OK on success
 */
esp_err_t app_alerts_init(const alert_config_t* config);

/**
 * @brief Process vehicle state and update alerts
 *
 * Should be called periodically (e.g., at 1Hz).
 * Checks voltage, temperature, speed against thresholds.
 */
void app_alerts_update(void);

/**
 * @brief Get current active alert
 *
 * @param alert Pointer to store alert (NULL to just check if any active)
 * @return true if there is an active unacknowledged alert
 */
bool app_alerts_get_active(alert_t* alert);

/**
 * @brief Get alert count by severity
 *
 * @param severity Severity level to count
 * @return Number of active alerts at this severity
 */
int app_alerts_count_by_severity(alert_severity_t severity);

/**
 * @brief Acknowledge current alert
 *
 * Dismisses the alert from display but keeps it in history.
 */
void app_alerts_acknowledge(void);

/**
 * @brief Acknowledge all alerts
 */
void app_alerts_acknowledge_all(void);

/**
 * @brief Raise a custom alert
 *
 * @param severity Alert severity
 * @param message Alert message (must remain valid until cleared)
 */
void app_alerts_raise(alert_severity_t severity, const char* message);

/**
 * @brief Clear a specific alert type
 *
 * @param type Alert type to clear
 */
void app_alerts_clear(alert_type_t type);

/**
 * @brief Clear all alerts
 */
void app_alerts_clear_all(void);

/**
 * @brief Check if a specific alert type is active
 *
 * @param type Alert type to check
 * @return true if this alert type is currently active
 */
bool app_alerts_is_active(alert_type_t type);

/**
 * @brief Set alert configuration
 *
 * @param config New configuration
 */
void app_alerts_set_config(const alert_config_t* config);

/**
 * @brief Get current alert configuration
 *
 * @return Pointer to current configuration
 */
const alert_config_t* app_alerts_get_config(void);

#ifdef __cplusplus
}
#endif
```

**Full File Content (`main/app/app_alerts.cpp`):**

```cpp
/**
 * @file app_alerts.cpp
 * @brief Alert module implementation
 */

#include "app_alerts.h"
#include "ui_bindings.h"
#include "../state/vehicle_state.h"
#include "../state/settings.h"

#include "esp_log.h"
#include "esp_timer.h"

static const char* TAG = "alerts";

// Maximum number of simultaneous alerts
#define MAX_ALERTS 8

// Alert state
static alert_t s_alerts[MAX_ALERTS];
static int s_alert_count = 0;
static int s_current_alert_index = -1;

// Configuration
static alert_config_t s_config = {
    .low_voltage_threshold = 11.5f,
    .high_voltage_threshold = 15.0f,
    .overspeed_threshold = 120.0f,
    .service_interval_km = 5000.0f,
};

// Alert messages
static const char* ALERT_MSG_LOW_VOLTAGE = "LOW BATTERY";
static const char* ALERT_MSG_HIGH_VOLTAGE = "HIGH VOLTAGE";
static const char* ALERT_MSG_HIGH_TEMP = "ENGINE HOT";
static const char* ALERT_MSG_OVERSPEED = "OVERSPEED";
static const char* ALERT_MSG_SERVICE = "SERVICE DUE";

// Hysteresis values to prevent alert flickering
#define VOLTAGE_HYSTERESIS  0.3f
#define SPEED_HYSTERESIS    5.0f

// State for hysteresis
static bool s_low_voltage_active = false;
static bool s_overspeed_active = false;

// Get current time in milliseconds
static uint32_t get_time_ms(void)
{
    return (uint32_t)(esp_timer_get_time() / 1000);
}

// Find alert by type
static int find_alert_by_type(alert_type_t type)
{
    for (int i = 0; i < s_alert_count; i++) {
        if (s_alerts[i].type == type) {
            return i;
        }
    }
    return -1;
}

// Add or update an alert
static void add_alert(alert_type_t type, alert_severity_t severity, const char* message)
{
    int index = find_alert_by_type(type);

    if (index >= 0) {
        // Update existing alert
        s_alerts[index].severity = severity;
        s_alerts[index].message = message;
        return;
    }

    if (s_alert_count >= MAX_ALERTS) {
        ESP_LOGW(TAG, "Alert queue full, dropping oldest");
        // Shift alerts down
        for (int i = 0; i < MAX_ALERTS - 1; i++) {
            s_alerts[i] = s_alerts[i + 1];
        }
        s_alert_count = MAX_ALERTS - 1;
    }

    // Add new alert
    s_alerts[s_alert_count].type = type;
    s_alerts[s_alert_count].severity = severity;
    s_alerts[s_alert_count].message = message;
    s_alerts[s_alert_count].timestamp_ms = get_time_ms();
    s_alerts[s_alert_count].acknowledged = false;
    s_alert_count++;

    ESP_LOGI(TAG, "Alert raised: %s (severity %d)", message, severity);

    // Update current alert index if this is first or higher priority
    if (s_current_alert_index < 0 ||
        severity > s_alerts[s_current_alert_index].severity) {
        s_current_alert_index = s_alert_count - 1;
    }

    // Update UI
    ui_bindings_show_alert(severity, message);
}

// Remove an alert by index
static void remove_alert_at(int index)
{
    if (index < 0 || index >= s_alert_count) {
        return;
    }

    // Shift remaining alerts
    for (int i = index; i < s_alert_count - 1; i++) {
        s_alerts[i] = s_alerts[i + 1];
    }
    s_alert_count--;

    // Update current index
    if (s_alert_count == 0) {
        s_current_alert_index = -1;
        ui_bindings_show_alert(ALERT_NONE, NULL);
    } else if (s_current_alert_index >= s_alert_count) {
        s_current_alert_index = s_alert_count - 1;
    }
}

esp_err_t app_alerts_init(const alert_config_t* config)
{
    ESP_LOGI(TAG, "Initializing alerts module");

    // Clear all alerts
    s_alert_count = 0;
    s_current_alert_index = -1;
    s_low_voltage_active = false;
    s_overspeed_active = false;

    // Apply configuration
    if (config != NULL) {
        s_config = *config;
    }

    ESP_LOGI(TAG, "Alerts initialized (low_v=%.1f, high_v=%.1f, overspeed=%.0f)",
             s_config.low_voltage_threshold,
             s_config.high_voltage_threshold,
             s_config.overspeed_threshold);

    return ESP_OK;
}

void app_alerts_update(void)
{
    vehicle_state_t state;
    vehicle_state_get(&state);

    // Check low voltage with hysteresis
    if (!s_low_voltage_active) {
        if (state.battery_voltage < s_config.low_voltage_threshold) {
            s_low_voltage_active = true;
            add_alert(ALERT_TYPE_LOW_VOLTAGE, ALERT_WARNING, ALERT_MSG_LOW_VOLTAGE);
        }
    } else {
        if (state.battery_voltage > s_config.low_voltage_threshold + VOLTAGE_HYSTERESIS) {
            s_low_voltage_active = false;
            app_alerts_clear(ALERT_TYPE_LOW_VOLTAGE);
        }
    }

    // Check high voltage (critical)
    if (state.battery_voltage > s_config.high_voltage_threshold) {
        if (!app_alerts_is_active(ALERT_TYPE_LOW_VOLTAGE)) {
            add_alert(ALERT_TYPE_LOW_VOLTAGE, ALERT_CRITICAL, ALERT_MSG_HIGH_VOLTAGE);
        }
    }

    // Check temperature warning from MCP23017 input
    if (state.temp_warning) {
        if (!app_alerts_is_active(ALERT_TYPE_HIGH_TEMP)) {
            add_alert(ALERT_TYPE_HIGH_TEMP, ALERT_CRITICAL, ALERT_MSG_HIGH_TEMP);
        }
    } else {
        app_alerts_clear(ALERT_TYPE_HIGH_TEMP);
    }

    // Check overspeed with hysteresis
    if (!s_overspeed_active) {
        if (state.speed_kmh > s_config.overspeed_threshold) {
            s_overspeed_active = true;
            add_alert(ALERT_TYPE_OVERSPEED, ALERT_WARNING, ALERT_MSG_OVERSPEED);
        }
    } else {
        if (state.speed_kmh < s_config.overspeed_threshold - SPEED_HYSTERESIS) {
            s_overspeed_active = false;
            app_alerts_clear(ALERT_TYPE_OVERSPEED);
        }
    }

    // Check service interval
    float last_service = settings_get_last_service_km();
    if (state.odometer_km - last_service > s_config.service_interval_km) {
        if (!app_alerts_is_active(ALERT_TYPE_SERVICE_DUE)) {
            add_alert(ALERT_TYPE_SERVICE_DUE, ALERT_INFO, ALERT_MSG_SERVICE);
        }
    }
}

bool app_alerts_get_active(alert_t* alert)
{
    // Find highest priority unacknowledged alert
    int best_index = -1;
    alert_severity_t best_severity = ALERT_NONE;

    for (int i = 0; i < s_alert_count; i++) {
        if (!s_alerts[i].acknowledged && s_alerts[i].severity > best_severity) {
            best_severity = s_alerts[i].severity;
            best_index = i;
        }
    }

    if (best_index < 0) {
        return false;
    }

    if (alert != NULL) {
        *alert = s_alerts[best_index];
    }

    return true;
}

int app_alerts_count_by_severity(alert_severity_t severity)
{
    int count = 0;
    for (int i = 0; i < s_alert_count; i++) {
        if (s_alerts[i].severity == severity && !s_alerts[i].acknowledged) {
            count++;
        }
    }
    return count;
}

void app_alerts_acknowledge(void)
{
    alert_t active;
    if (app_alerts_get_active(&active)) {
        int index = find_alert_by_type(active.type);
        if (index >= 0) {
            s_alerts[index].acknowledged = true;
            ESP_LOGI(TAG, "Alert acknowledged: %s", s_alerts[index].message);

            // Show next unacknowledged alert or hide
            if (app_alerts_get_active(&active)) {
                ui_bindings_show_alert(active.severity, active.message);
            } else {
                ui_bindings_show_alert(ALERT_NONE, NULL);
            }
        }
    }
}

void app_alerts_acknowledge_all(void)
{
    for (int i = 0; i < s_alert_count; i++) {
        s_alerts[i].acknowledged = true;
    }
    ui_bindings_show_alert(ALERT_NONE, NULL);
    ESP_LOGI(TAG, "All alerts acknowledged");
}

void app_alerts_raise(alert_severity_t severity, const char* message)
{
    add_alert(ALERT_TYPE_CUSTOM, severity, message);
}

void app_alerts_clear(alert_type_t type)
{
    int index = find_alert_by_type(type);
    if (index >= 0) {
        ESP_LOGI(TAG, "Alert cleared: %s", s_alerts[index].message);
        remove_alert_at(index);
    }
}

void app_alerts_clear_all(void)
{
    s_alert_count = 0;
    s_current_alert_index = -1;
    s_low_voltage_active = false;
    s_overspeed_active = false;
    ui_bindings_show_alert(ALERT_NONE, NULL);
    ESP_LOGI(TAG, "All alerts cleared");
}

bool app_alerts_is_active(alert_type_t type)
{
    return find_alert_by_type(type) >= 0;
}

void app_alerts_set_config(const alert_config_t* config)
{
    if (config != NULL) {
        s_config = *config;
        ESP_LOGI(TAG, "Alert config updated");
    }
}

const alert_config_t* app_alerts_get_config(void)
{
    return &s_config;
}
```

---

### T043: Update main.cpp with Full Initialization

- **Description:** Wire all subsystems together in app_main()
- **Input:** All modules
- **Output:** Updated `baroness-pukk/main/main.cpp`
- **Commands:** None (file modification)
- **Validation:** Application boots and runs
- **Blockers:** T032-T042

**Initialization Sequence:**
1. NVS init
2. I2C init
3. PSRAM check
4. Display init
5. HAL init (MCP23017, PCNT, FRAM, RTC, ADC)
6. Settings load
7. Odometer load
8. UI init
9. Task creation
10. Main loop

**Full File Content (`main/main.cpp`):**

```cpp
/**
 * @file main.cpp
 * @brief Pukk Motorcycle Dashboard - Main Application Entry
 *
 * Baroness Project - Waveshare ESP32-S3-LCD-3.16
 *
 * Initialization sequence:
 * 1. Early init (NVS, logging)
 * 2. Hardware init (I2C, GPIO, display)
 * 3. HAL init (peripherals)
 * 4. State init (settings, odometer, vehicle state)
 * 5. Application init (UI, theme, navigation, alerts)
 * 6. Task creation (display, sensors, input, persistence)
 * 7. Main loop (LVGL tick, watchdog)
 */

#include <stdio.h>
#include <string.h>

// FreeRTOS
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/semphr.h"

// ESP-IDF
#include "esp_log.h"
#include "esp_err.h"
#include "esp_system.h"
#include "esp_heap_caps.h"
#include "esp_timer.h"
#include "nvs_flash.h"
#include "driver/gpio.h"

// LVGL
#include "lvgl.h"

// Board configuration
#include "board_config.h"

// HAL layer
#include "hal/hal_i2c.h"
#include "hal/hal_display.h"
#include "hal/hal_mcp23017.h"
#include "hal/hal_pcnt.h"
#include "hal/hal_fram.h"
#include "hal/hal_rtc.h"
#include "hal/hal_adc.h"
#include "hal/hal_nvs.h"

// State layer
#include "state/vehicle_state.h"
#include "state/settings.h"
#include "state/odometer.h"

// Sensor layer
#include "sensors/speed_sensor.h"
#include "sensors/tach_sensor.h"

// Application layer
#include "app/ui_bindings.h"
#include "app/app_navigation.h"
#include "app/app_theme.h"
#include "app/app_alerts.h"

// Tasks
#include "tasks/task_display.h"
#include "tasks/task_sensors.h"
#include "tasks/task_input.h"
#include "tasks/task_persistence.h"

// EEZ Studio UI (user-provided)
#include "ui/ui.h"

static const char* TAG = "main";

// Application version
#define APP_VERSION_MAJOR   1
#define APP_VERSION_MINOR   0
#define APP_VERSION_PATCH   0

// LVGL tick timer
static esp_timer_handle_t s_lvgl_tick_timer = NULL;

// LVGL mutex for thread safety
static SemaphoreHandle_t s_lvgl_mutex = NULL;

// Forward declarations
static esp_err_t init_nvs(void);
static esp_err_t init_hardware(void);
static esp_err_t init_hal(void);
static esp_err_t init_state(void);
static esp_err_t init_application(void);
static esp_err_t start_tasks(void);
static void lvgl_tick_callback(void* arg);
static void print_memory_info(void);

/**
 * @brief LVGL tick timer callback
 */
static void IRAM_ATTR lvgl_tick_callback(void* arg)
{
    (void)arg;
    lv_tick_inc(1);  // 1ms tick
}

/**
 * @brief Initialize NVS flash
 */
static esp_err_t init_nvs(void)
{
    ESP_LOGI(TAG, "Initializing NVS...");

    esp_err_t ret = nvs_flash_init();
    if (ret == ESP_ERR_NVS_NO_FREE_PAGES || ret == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        ESP_LOGW(TAG, "NVS partition needs erase");
        ESP_ERROR_CHECK(nvs_flash_erase());
        ret = nvs_flash_init();
    }

    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "NVS init failed: %s", esp_err_to_name(ret));
        return ret;
    }

    ESP_LOGI(TAG, "NVS initialized");
    return ESP_OK;
}

/**
 * @brief Initialize hardware interfaces
 */
static esp_err_t init_hardware(void)
{
    esp_err_t ret;

    ESP_LOGI(TAG, "Initializing hardware...");

    // Check PSRAM
    size_t psram_size = heap_caps_get_total_size(MALLOC_CAP_SPIRAM);
    if (psram_size == 0) {
        ESP_LOGE(TAG, "PSRAM not available!");
        return ESP_ERR_NO_MEM;
    }
    ESP_LOGI(TAG, "PSRAM available: %u bytes", psram_size);

    // Initialize I2C bus
    ret = hal_i2c_init();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "I2C init failed");
        return ret;
    }

    // Initialize LVGL
    lv_init();
    ESP_LOGI(TAG, "LVGL initialized (v%d.%d.%d)",
             LVGL_VERSION_MAJOR, LVGL_VERSION_MINOR, LVGL_VERSION_PATCH);

    // Create LVGL mutex
    s_lvgl_mutex = xSemaphoreCreateMutex();
    if (s_lvgl_mutex == NULL) {
        ESP_LOGE(TAG, "Failed to create LVGL mutex");
        return ESP_ERR_NO_MEM;
    }

    // Initialize display
    ret = hal_display_init(NULL);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Display init failed");
        return ret;
    }

    // Create LVGL tick timer (1ms)
    esp_timer_create_args_t timer_args = {
        .callback = lvgl_tick_callback,
        .arg = NULL,
        .dispatch_method = ESP_TIMER_TASK,
        .name = "lvgl_tick",
    };
    ret = esp_timer_create(&timer_args, &s_lvgl_tick_timer);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to create LVGL tick timer");
        return ret;
    }
    esp_timer_start_periodic(s_lvgl_tick_timer, 1000);  // 1ms

    ESP_LOGI(TAG, "Hardware initialized");
    return ESP_OK;
}

/**
 * @brief Initialize HAL peripherals
 */
static esp_err_t init_hal(void)
{
    esp_err_t ret;

    ESP_LOGI(TAG, "Initializing HAL peripherals...");

    // MCP23017 IO Expander
    ret = hal_mcp23017_init();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "MCP23017 init failed");
        return ret;
    }

    // PCNT for speed/tach
    ret = hal_pcnt_init();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "PCNT init failed");
        return ret;
    }

    // FRAM for odometer storage
    ret = hal_fram_init();
    if (ret != ESP_OK) {
        ESP_LOGW(TAG, "FRAM init failed - odometer will use NVS");
        // Non-fatal, continue
    }

    // RTC for clock
    ret = hal_rtc_init();
    if (ret != ESP_OK) {
        ESP_LOGW(TAG, "RTC init failed - clock may not work");
        // Non-fatal, continue
    }

    // ADC for voltage sensing
    ret = hal_adc_init();
    if (ret != ESP_OK) {
        ESP_LOGW(TAG, "ADC init failed - voltage sensing disabled");
        // Non-fatal, continue
    }

    // NVS wrapper
    ret = hal_nvs_init();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "HAL NVS init failed");
        return ret;
    }

    ESP_LOGI(TAG, "HAL peripherals initialized");
    return ESP_OK;
}

/**
 * @brief Initialize state management
 */
static esp_err_t init_state(void)
{
    esp_err_t ret;

    ESP_LOGI(TAG, "Initializing state management...");

    // Vehicle state container
    ret = vehicle_state_init();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Vehicle state init failed");
        return ret;
    }

    // Settings from NVS
    ret = settings_init();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Settings init failed");
        return ret;
    }

    // Odometer from FRAM
    ret = odometer_init();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Odometer init failed");
        return ret;
    }

    // Load odometer into vehicle state
    float odo_km = odometer_get_km();
    vehicle_state_set_odometer(odo_km);
    ESP_LOGI(TAG, "Odometer loaded: %.1f km", odo_km);

    // Initialize sensors with settings
    speed_sensor_config_t speed_cfg = {
        .wheel_circumference_mm = settings_get_wheel_circumference(),
        .pulses_per_rev = settings_get_speed_pulses(),
    };
    speed_sensor_init(&speed_cfg);

    tach_sensor_config_t tach_cfg = {
        .cylinders = settings_get_cylinders(),
        .strokes = settings_get_strokes(),
    };
    tach_sensor_init(&tach_cfg);

    ESP_LOGI(TAG, "State management initialized");
    return ESP_OK;
}

/**
 * @brief Initialize application layer
 */
static esp_err_t init_application(void)
{
    esp_err_t ret;

    ESP_LOGI(TAG, "Initializing application...");

    // Lock LVGL for UI init
    if (xSemaphoreTake(s_lvgl_mutex, pdMS_TO_TICKS(1000)) != pdTRUE) {
        ESP_LOGE(TAG, "Failed to acquire LVGL mutex");
        return ESP_ERR_TIMEOUT;
    }

    // Initialize EEZ Studio UI
    ui_init();
    ESP_LOGI(TAG, "EEZ Studio UI initialized");

    // Release LVGL mutex
    xSemaphoreGive(s_lvgl_mutex);

    // Theme module
    ret = app_theme_init();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Theme init failed");
        return ret;
    }

    // UI bindings
    ret = ui_bindings_init();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "UI bindings init failed");
        return ret;
    }

    // Navigation
    ret = app_navigation_init();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Navigation init failed");
        return ret;
    }

    // Alerts
    ret = app_alerts_init(NULL);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Alerts init failed");
        return ret;
    }

    ESP_LOGI(TAG, "Application initialized");
    return ESP_OK;
}

/**
 * @brief Start FreeRTOS tasks
 */
static esp_err_t start_tasks(void)
{
    esp_err_t ret;

    ESP_LOGI(TAG, "Starting tasks...");

    // Pass LVGL mutex to display task
    task_display_config_t disp_cfg = {
        .lvgl_mutex = s_lvgl_mutex,
    };
    ret = task_display_start(&disp_cfg);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Display task start failed");
        return ret;
    }

    // Sensor task
    ret = task_sensors_start();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Sensor task start failed");
        return ret;
    }

    // Input task
    ret = task_input_start();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Input task start failed");
        return ret;
    }

    // Persistence task
    ret = task_persistence_start();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Persistence task start failed");
        return ret;
    }

    ESP_LOGI(TAG, "All tasks started");
    return ESP_OK;
}

/**
 * @brief Print memory information
 */
static void print_memory_info(void)
{
    ESP_LOGI(TAG, "=== Memory Info ===");
    ESP_LOGI(TAG, "Free heap: %lu bytes", esp_get_free_heap_size());
    ESP_LOGI(TAG, "Min free heap: %lu bytes", esp_get_minimum_free_heap_size());
    ESP_LOGI(TAG, "PSRAM free: %u bytes",
             heap_caps_get_free_size(MALLOC_CAP_SPIRAM));
    ESP_LOGI(TAG, "PSRAM largest block: %u bytes",
             heap_caps_get_largest_free_block(MALLOC_CAP_SPIRAM));
}

/**
 * @brief Application main entry point
 */
extern "C" void app_main(void)
{
    ESP_LOGI(TAG, "=================================");
    ESP_LOGI(TAG, "  Pukk Motorcycle Dashboard");
    ESP_LOGI(TAG, "  Baroness Project v%d.%d.%d",
             APP_VERSION_MAJOR, APP_VERSION_MINOR, APP_VERSION_PATCH);
    ESP_LOGI(TAG, "=================================");

    esp_err_t ret;

    // Phase 1: Early initialization
    ret = init_nvs();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Early init failed, halting");
        while (1) { vTaskDelay(pdMS_TO_TICKS(1000)); }
    }

    // Phase 2: Hardware initialization
    ret = init_hardware();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Hardware init failed, halting");
        while (1) { vTaskDelay(pdMS_TO_TICKS(1000)); }
    }

    // Phase 3: HAL initialization
    ret = init_hal();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "HAL init failed, halting");
        while (1) { vTaskDelay(pdMS_TO_TICKS(1000)); }
    }

    // Phase 4: State initialization
    ret = init_state();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "State init failed, halting");
        while (1) { vTaskDelay(pdMS_TO_TICKS(1000)); }
    }

    // Phase 5: Application initialization
    ret = init_application();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Application init failed, halting");
        while (1) { vTaskDelay(pdMS_TO_TICKS(1000)); }
    }

    // Phase 6: Start tasks
    ret = start_tasks();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Task start failed, halting");
        while (1) { vTaskDelay(pdMS_TO_TICKS(1000)); }
    }

    // Print memory status
    print_memory_info();

    ESP_LOGI(TAG, "=================================");
    ESP_LOGI(TAG, "  Initialization Complete!");
    ESP_LOGI(TAG, "=================================");

    // Main loop - watchdog and diagnostics
    uint32_t loop_count = 0;
    while (1) {
        vTaskDelay(pdMS_TO_TICKS(10000));  // 10 second interval

        loop_count++;

        // Periodic diagnostics (every minute)
        if (loop_count % 6 == 0) {
            print_memory_info();

            // Read RTC time
            uint8_t hour, minute, second;
            if (hal_rtc_get_time(&hour, &minute, &second) == ESP_OK) {
                ESP_LOGI(TAG, "RTC Time: %02d:%02d:%02d", hour, minute, second);
            }

            // Get vehicle state summary
            vehicle_state_t state;
            vehicle_state_get(&state);
            ESP_LOGI(TAG, "Speed: %.1f km/h, RPM: %.0f, Odo: %.1f km, Batt: %.1fV",
                     state.speed_kmh, state.rpm, state.odometer_km, state.battery_voltage);
        }
    }
}
```

---

## Phase 8: Build Hardening

---

### T044: Configure Release Build

- **Description:** Optimize for production
- **Input:** sdkconfig.defaults
- **Output:** Updated `baroness-pukk/sdkconfig.defaults`
- **Commands:** None (file modification)
- **Validation:** Binary size reduced, performance improved
- **Blockers:** T043

**Release Optimizations:**
```ini
CONFIG_COMPILER_OPTIMIZATION_SIZE=y
CONFIG_LOG_DEFAULT_LEVEL_WARN=y
CONFIG_BOOTLOADER_LOG_LEVEL_WARN=y
```

---

### T045: Full Build Test

- **Description:** Complete build with all components
- **Input:** All source files
- **Output:** `build/baroness-pukk.bin`
- **Commands:**
```bash
cd baroness-pukk
idf.py fullclean
idf.py build
ls -la build/baroness-pukk.bin
```
- **Validation:**
  - Exit code 0
  - Binary exists
  - Binary size < 1.5MB
- **Blockers:** T044

---

### T046: Flash Test Command

- **Description:** Generate flash command for hardware testing
- **Input:** Build output
- **Output:** Flash command documented
- **Commands:**
```bash
idf.py -p /dev/ttyUSB0 flash monitor
```
- **Validation:** Command documented in README
- **Blockers:** T045

---

## Phase 9: Documentation

---

### T047: Create README.md

- **Description:** Project documentation with build instructions
- **Input:** All project files
- **Output:** `baroness-pukk/README.md`
- **Commands:** None (file creation)
- **Validation:** README covers all required sections
- **Blockers:** T046

**README Sections:**
1. Project Overview
2. Hardware Requirements
3. Pin Mapping Reference
4. Build Instructions
5. Flash Procedure
6. Configuration Options
7. Troubleshooting

**Full File Content (`README.md`):**

```markdown
# Pukk - Motorcycle Dashboard

A custom digital instrument cluster for motorcycles, built on the Waveshare ESP32-S3-LCD-3.16 development board.

**Project Baroness** - Part of the custom motorcycle electronics suite.

## Features

- **820×320 TFT Display** - High-resolution RGB565 display with 5 colour themes
- **Speedometer** - Pulse counter input with configurable wheel circumference
- **Tachometer** - RPM display with configurable cylinder/stroke settings
- **Odometer** - FRAM-backed wear-leveled storage for reliable mileage tracking
- **Trip Meters** - Dual trip counters (A/B) with reset functionality
- **Clock** - RTC-backed time display with battery backup
- **Indicators** - High beam, neutral, turn signals, temperature warning
- **Battery Voltage** - Real-time voltage monitoring with alerts
- **Themes** - Neon Mint, Amber Classic, Ice White, Hot Pink, Toxic Green

## Hardware Requirements

### Main Board
- **Waveshare ESP32-S3-LCD-3.16**
  - ESP32-S3 dual-core @ 240MHz
  - 16MB Flash, 8MB PSRAM (Octal)
  - 3.16" ST7701S TFT display (820×320 RGB565)
  - USB-C for programming and power

### External Components
| Component | Part Number | I2C Address | Description |
|-----------|-------------|-------------|-------------|
| IO Expander | MCP23017 | 0x20 | Buttons and indicator inputs |
| FRAM | MB85RC256V | 0x50 | 32KB for odometer storage |
| RTC | PCF85063 | 0x51 | Real-time clock with backup |

### Sensors
| Signal | GPIO | Description |
|--------|------|-------------|
| Speed | GPIO0 | Hall effect or reed switch pulse |
| Tach | GPIO43 | Ignition coil pulse signal |
| Voltage | GPIO44 | Battery voltage via divider |

### Pin Connections

See [docs/PIN_MAPPING.md](docs/PIN_MAPPING.md) for detailed wiring information.

## Build Instructions

### Prerequisites

1. **ESP-IDF v5.5+** - Install from [Espressif](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/get-started/)
2. **Python 3.8+** - Required for ESP-IDF tools
3. **Git** - For cloning and submodules

### Setup

```bash
# Clone the repository
git clone https://github.com/your-repo/baroness-pukk.git
cd baroness-pukk

# Set up ESP-IDF environment
. $IDF_PATH/export.sh

# Set target to ESP32-S3
idf.py set-target esp32s3

# Configure project
idf.py menuconfig
```

### Build

```bash
# Build the project
idf.py build

# Flash to device (adjust port as needed)
idf.py -p /dev/ttyUSB0 flash

# Monitor serial output
idf.py -p /dev/ttyUSB0 monitor
```

### Build + Flash + Monitor (Combined)

```bash
idf.py -p /dev/ttyUSB0 flash monitor
```

## Configuration

### Vehicle Settings

Edit `main/state/settings.cpp` defaults or modify via the on-screen menu:

| Setting | Default | Description |
|---------|---------|-------------|
| Wheel Circumference | 2000mm | Wheel circumference in mm |
| Speed Pulses | 1 | Pulses per wheel revolution |
| Cylinders | 2 | Engine cylinder count |
| Strokes | 4 | Engine stroke count (2 or 4) |
| Theme | Neon Mint | Display colour theme |
| Units | Metric | km/h or mph |

### Build Options

Key options in `sdkconfig.defaults`:

```ini
# PSRAM configuration
CONFIG_ESP32S3_SPIRAM_SUPPORT=y
CONFIG_SPIRAM_MODE_OCT=y

# Display settings
CONFIG_LV_COLOR_DEPTH_16=y
CONFIG_LV_HOR_RES_MAX=820
CONFIG_LV_VER_RES_MAX=320

# Performance
CONFIG_FREERTOS_HZ=1000
CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_240=y
```

## Button Controls

| Button | Short Press | Long Press (1s) | Very Long (3s) |
|--------|-------------|-----------------|----------------|
| MODE | Cycle screens | Enter menu | - |
| SELECT | Select/Confirm | Go back | Reset trip |

## Colour Themes

| Theme | Primary | Secondary |
|-------|---------|-----------|
| Neon Mint | #00FF88 | #00FFFF |
| Amber Classic | #FFAA00 | #FF6600 |
| Ice White | #FFFFFF | #00AAFF |
| Hot Pink | #FF0080 | #FF00FF |
| Toxic Green | #00FF00 | #88FF00 |

## Troubleshooting

### Display Issues
- **Blank screen**: Check backlight GPIO (PIN_LCD_BACKLIGHT)
- **Garbled display**: Verify PSRAM is enabled and detected
- **Wrong colours**: Ensure RGB565 format in lv_conf.h

### Sensor Issues
- **No speed reading**: Check PCNT configuration and GPIO0 connection
- **Erratic readings**: Add 10nF decoupling capacitor to sensor input
- **Wrong speed**: Recalibrate wheel circumference

### I2C Issues
- **Device not found**: Check I2C address and pull-up resistors (4.7kΩ)
- **Communication errors**: Reduce I2C clock speed in board_config.h

### Memory Issues
- **Crashes on boot**: Check PSRAM detection in logs
- **LVGL buffer errors**: Increase LVGL buffer size or reduce draw area

## Licence

Proprietary - Baroness Project

## Version History

- **1.0.0** - Initial release with core functionality
```

---

### T048: Create Pin Mapping Reference

- **Description:** Detailed GPIO and I2C pin documentation
- **Input:** board_config.h
- **Output:** `baroness-pukk/docs/PIN_MAPPING.md`
- **Commands:**
```bash
mkdir -p baroness-pukk/docs
```
- **Validation:** All pins documented
- **Blockers:** T007

**Full File Content (`docs/PIN_MAPPING.md`):**

```markdown
# Pin Mapping Reference

Complete GPIO and I2C pin assignments for the Pukk motorcycle dashboard.

## Board: Waveshare ESP32-S3-LCD-3.16

### Display Interface (ST7701S RGB Parallel)

The display uses a 16-bit RGB parallel interface. These pins are directly connected on the board and should not be used for other purposes.

| Signal | GPIO | Description |
|--------|------|-------------|
| PCLK | GPIO46 | Pixel clock |
| HSYNC | GPIO39 | Horizontal sync |
| VSYNC | GPIO41 | Vertical sync |
| DE | GPIO40 | Data enable |
| D0 (B0) | GPIO45 | Blue bit 0 |
| D1 (B1) | GPIO48 | Blue bit 1 |
| D2 (B2) | GPIO47 | Blue bit 2 |
| D3 (B3) | GPIO21 | Blue bit 3 |
| D4 (B4) | GPIO14 | Blue bit 4 |
| D5 (G0) | GPIO13 | Green bit 0 |
| D6 (G1) | GPIO12 | Green bit 1 |
| D7 (G2) | GPIO11 | Green bit 2 |
| D8 (G3) | GPIO10 | Green bit 3 |
| D9 (G4) | GPIO9 | Green bit 4 |
| D10 (G5) | GPIO16 | Green bit 5 |
| D11 (R0) | GPIO17 | Red bit 0 |
| D12 (R1) | GPIO18 | Red bit 1 |
| D13 (R2) | GPIO8 | Red bit 2 |
| D14 (R3) | GPIO3 | Red bit 3 |
| D15 (R4) | GPIO42 | Red bit 4 |
| Backlight | GPIO1 | PWM backlight control |

### I2C Bus

Standard I2C bus for external peripherals.

| Signal | GPIO | Description |
|--------|------|-------------|
| SDA | GPIO15 | I2C data line |
| SCL | GPIO7 | I2C clock line |

**I2C Configuration:**
- Speed: 400kHz (Fast Mode)
- Pull-up resistors: 4.7kΩ to 3.3V (external)
- Timeout: 1000ms

### I2C Device Addresses

| Address | Device | Description |
|---------|--------|-------------|
| 0x20 | MCP23017 | 16-bit IO expander for buttons/indicators |
| 0x50 | MB85RC256V | 32KB FRAM for odometer storage |
| 0x51 | PCF85063 | RTC for timekeeping |

### Sensor Inputs

| Function | GPIO | Type | Description |
|----------|------|------|-------------|
| Speed Sensor | GPIO0 | PCNT | Wheel speed pulse input |
| Tach Sensor | GPIO43 | PCNT | Engine RPM pulse input |
| Voltage Sense | GPIO44 | ADC | Battery voltage (via divider) |

**Speed Sensor Notes:**
- Input: Hall effect or reed switch output
- Pull-up: Internal 10kΩ enabled
- Edge detection: Both rising and falling
- Debounce: Software filter applied

**Tach Sensor Notes:**
- Input: Ignition coil signal (via optocoupler recommended)
- Maximum frequency: ~500Hz (15,000 RPM @ 2 pulses/rev)
- Protection: Clamp diodes recommended

**Voltage Sensor Notes:**
- Divider ratio: 4.03:1 (12V in → 3.3V max)
- Resistor values: R1 = 30kΩ, R2 = 10kΩ
- Input range: 0-16V
- Resolution: ~4mV per ADC count

### MCP23017 IO Expander (0x20)

#### Port A - Indicator Inputs (Active Low)

| Pin | Bit | Signal | Description |
|-----|-----|--------|-------------|
| GPA0 | 0 | High Beam | High beam indicator |
| GPA1 | 1 | Neutral | Neutral gear indicator |
| GPA2 | 2 | Left Turn | Left turn signal |
| GPA3 | 3 | Right Turn | Right turn signal |
| GPA4 | 4 | Temp Warn | Engine temperature warning |
| GPA5 | 5 | Reserved | Future use |
| GPA6 | 6 | Reserved | Future use |
| GPA7 | 7 | Reserved | Future use |

#### Port B - Button Inputs (Active Low)

| Pin | Bit | Signal | Description |
|-----|-----|--------|-------------|
| GPB0 | 0 | MODE | Mode button (cycle screens) |
| GPB1 | 1 | SELECT | Select button (confirm/back) |
| GPB2 | 2 | Reserved | Future use |
| GPB3 | 3 | Reserved | Future use |
| GPB4 | 4 | Reserved | Future use |
| GPB5 | 5 | Reserved | Future use |
| GPB6 | 6 | Reserved | Future use |
| GPB7 | 7 | Reserved | Future use |

**MCP23017 Configuration:**
- Inputs with internal pull-ups enabled (100kΩ)
- Interrupt on change disabled (polled at 100Hz)
- IOCON.BANK = 0 (sequential register addressing)

### FRAM Memory Map (MB85RC256V - 32KB)

| Address Range | Size | Purpose |
|---------------|------|---------|
| 0x0000-0x0027 | 40 bytes | Odometer storage (8 slots × 5 bytes) |
| 0x0028-0x004F | 40 bytes | Trip A storage (8 slots × 5 bytes) |
| 0x0050-0x0077 | 40 bytes | Trip B storage (8 slots × 5 bytes) |
| 0x0078-0x00FF | 136 bytes | Reserved |
| 0x0100-0x7FFF | 32512 bytes | Future use |

**Odometer Slot Format (5 bytes):**
```
[0] - Slot index (0-7)
[1] - Distance LSB (meters × 100)
[2] - Distance byte 2
[3] - Distance byte 3
[4] - CRC8 checksum
```

### RTC Registers (PCF85063)

| Address | Register | Description |
|---------|----------|-------------|
| 0x00 | Control_1 | Oscillator, correction |
| 0x01 | Control_2 | Alarms, interrupts |
| 0x02 | Offset | Frequency calibration |
| 0x03 | RAM_byte | User RAM |
| 0x04 | Seconds | BCD 0-59 |
| 0x05 | Minutes | BCD 0-59 |
| 0x06 | Hours | BCD 0-23 (24h mode) |
| 0x07 | Days | BCD 1-31 |
| 0x08 | Weekdays | 0-6 |
| 0x09 | Months | BCD 1-12 |
| 0x0A | Years | BCD 0-99 |

### Power Considerations

| Circuit | Voltage | Current (typical) | Notes |
|---------|---------|-------------------|-------|
| ESP32-S3 | 3.3V | 150mA | From USB or regulator |
| Display | 3.3V | 40mA | Backlight PWM duty dependent |
| MCP23017 | 3.3V | <1mA | IO expander |
| FRAM | 3.3V | <100µA | Very low power |
| RTC | 3.3V | <25µA | Battery backup recommended |

### Connector Pinout

**Main Harness (10-pin)**

| Pin | Signal | Wire Colour | Description |
|-----|--------|-------------|-------------|
| 1 | +12V | Red | Vehicle power |
| 2 | GND | Black | Ground |
| 3 | SPEED | White | Speed sensor signal |
| 4 | TACH | Yellow | Tach signal |
| 5 | HIGH | Blue | High beam indicator |
| 6 | NEUT | Green | Neutral indicator |
| 7 | L_TURN | Orange | Left turn signal |
| 8 | R_TURN | Orange/White | Right turn signal |
| 9 | TEMP | Brown | Temperature warning |
| 10 | NC | - | Not connected |

### Schematic Notes

1. **Power Input** - Use a 12V to 5V/3A buck converter, then 3.3V LDO for ESP32
2. **Sensor Inputs** - Add 10nF capacitors for noise filtering
3. **Tach Input** - Use optocoupler (e.g., 6N137) for isolation from ignition
4. **I2C Bus** - Keep traces short, add 4.7kΩ pull-ups to 3.3V
5. **ESD Protection** - Add TVS diodes on all external connections
```

---

### T049: Final Validation

- **Description:** Verify all success criteria met
- **Input:** Complete project
- **Output:** Validation report
- **Commands:**
```bash
cd baroness-pukk
idf.py build 2>&1 | tee build.log
grep -E "(error|warning)" build.log || echo "Clean build!"
```
- **Validation:**
  - [ ] All source files compile without errors
  - [ ] Binary < 1.5MB
  - [ ] LVGL UI code integrated
  - [ ] All HAL drivers present
  - [ ] All tasks defined
  - [ ] Documentation complete
- **Blockers:** T047, T048

---

## Task Summary

| Phase | Tasks | Description |
|-------|-------|-------------|
| 1 | T001-T011 | Environment & Project Setup |
| 2 | T012-T024 | Hardware Abstraction Layer |
| 3 | T025-T027 | Sensor Processing |
| 4 | T028-T031 | State Management |
| 5 | T032-T035 | FreeRTOS Tasks |
| 6 | T036-T038 | Display & LVGL |
| 7 | T039-T045 | Application Logic (inc. Splash & Settings screens) |
| 8 | T046-T048 | Build Hardening |
| 9 | T049-T051 | Documentation |

**Total Tasks:** 51

---

## Execution Notes

### Decision Points

1. **SquareLine Studio Assets (T038):** This task requires user-provided assets from SquareLine Studio 1.6.0. If not available, create placeholder UI with basic LVGL widgets.

2. **MCP23017 Not Present (T015):** If external IO expander not connected, log warning and continue with mock inputs for development.

3. **FRAM Not Present (T019):** If FRAM not connected, fall back to NVS for odometer storage (with warning about write cycles).

### Parallel Execution

The following tasks can run in parallel:
- T012-T018 (HAL headers)
- T025-T027 (Sensor modules)
- T040-T042 (App modules)

### Critical Path

```
T001 → T007 → T012 → T013 → T014 → T015 → T034 → T043 → T045 → T049
         ↓
       T036 → T037 → T038 → T039 → T032
```

---

## Success Criteria Checklist

- [ ] **SC1:** All source files compile via `idf.py build` (exit code 0)
- [ ] **SC2:** LVGL UI renders on 820×320 display
- [ ] **SC3:** Speed sensor input handled (MCP23017 GPA0, software pulse counting)
- [ ] **SC4:** Tach sensor input handled (MCP23017 GPA1, software pulse counting)
- [ ] **SC5:** Indicator inputs via MCP23017 (GPA2-6)
- [ ] **SC6:** Button inputs via MCP23017 (GPB0-1)
- [ ] **SC7:** Odometer persists in FRAM (MB85RC256V)
- [ ] **SC8:** Settings persist in NVS
- [ ] **SC9:** Binary flashable to ESP32-S3
- [ ] **SC10:** Boot time < 2 seconds to UI display

---

## Outstanding Tasks (T019-T049)

The following tasks require full file content to be added. Each task should follow the same format as T001-T018 with complete, compilable code.

### Phase 2 Remainder: HAL Layer

**T019: FRAM HAL Implementation**
- File: `main/hal/hal_fram.cpp`
- Implement MB85RC256V I2C FRAM driver
- Functions: init, read, write, read_u32, write_u32

**T020: RTC HAL Header**
- File: `main/hal/hal_rtc.h`
- PCF85063 RTC interface definition

**T021: RTC HAL Implementation**
- File: `main/hal/hal_rtc.cpp`
- Implement PCF85063 time read/write

**T022: MCP23017 Pulse Counter**
- Files: `main/hal/hal_mcp_pulse.h`, `main/hal/hal_mcp_pulse.cpp`
- Software pulse counting via MCP23017 interrupt-on-change
- Handles speed sensor (GPA0) and tach sensor (GPA1)
- Uses GPIO44 for INTA interrupt line

**T023: NVS HAL**
- Files: `main/hal/hal_nvs.h`, `main/hal/hal_nvs.cpp`
- Settings storage wrapper

### Phase 3: Sensor Processing

**T025: Speed Sensor Module**
- Files: `main/sensors/speed_sensor.h`, `main/sensors/speed_sensor.cpp`
- Convert MCP23017 pulse count to km/h using software frequency calculation
- Formula: `speed_kmh = (pulse_count / sample_period_s) * wheel_circumference_mm * 3.6 / (pulses_per_rev * 1000)`
- Track accumulated distance for odometer

**T026: Tach Sensor Module**
- Files: `main/sensors/tach_sensor.h`, `main/sensors/tach_sensor.cpp`
- Convert MCP23017 pulse count to RPM using software frequency calculation
- Formula: `rpm = (pulse_count / sample_period_s) * 60 / pulses_per_rev`

**T027: Signal Filter Module**
- Files: `main/sensors/signal_filter.h`, `main/sensors/signal_filter.cpp`
- EMA (Exponential Moving Average) filter class

### Phase 4: State Management

**T028: Vehicle State Module**
- Files: `main/state/vehicle_state.h`, `main/state/vehicle_state.cpp`
- Thread-safe state container with mutex

**T029: Settings Module**
- Files: `main/state/settings.h`, `main/state/settings.cpp`
- Load/save settings from NVS

**T030: Odometer Module**
- Files: `main/state/odometer.h`, `main/state/odometer.cpp`
- FRAM-backed wear-leveled storage (8 slots × 5 bytes with CRC)

**T031: State Events Header**
- File: `main/state/state_events.h`
- Event types for inter-task communication

### Phase 5: FreeRTOS Tasks

**T032: Display Task**
- Files: `main/tasks/task_display.h`, `main/tasks/task_display.cpp`
- 30 FPS LVGL rendering loop

**T033: Sensor Task**
- Files: `main/tasks/task_sensors.h`, `main/tasks/task_sensors.cpp`
- 10Hz sampling loop, updates vehicle state

**T034: Input Task**
- Files: `main/tasks/task_input.h`, `main/tasks/task_input.cpp`
- 100Hz MCP23017 polling, button debouncing

**T035: Persistence Task**
- Files: `main/tasks/task_persistence.h`, `main/tasks/task_persistence.cpp`
- Background odometer writes (every 1km or 60s)

### Phase 6: Display & LVGL

**T036: Display HAL Header**
- File: `main/hal/hal_display.h`
- ST7701S RGB display interface

**T037: Display HAL Implementation**
- File: `main/hal/hal_display.cpp`
- RGB parallel interface with PSRAM triple buffering
- 820×320 landscape rotation

### Phase 7: Application Logic

**T039: UI Bindings**
- Files: `main/app/ui_bindings.h`, `main/app/ui_bindings.cpp`
- Bridge vehicle_state to LVGL widgets
- Note: Single `ui_IconIndicator` flashes for both left AND right turn signals

**T040: Navigation Module**
- Files: `main/app/app_navigation.h`, `main/app/app_navigation.cpp`
- Menu state machine, button event handling
- Screen transitions: Splash → Main ↔ Settings

**Two-Button Input Logic (MODE + SELECT):**

| Context | MODE Short | MODE Long (2s) | SELECT Short | SELECT Long (2s) |
|---------|------------|----------------|--------------|------------------|
| **Splash** | Skip to dash | Skip to dash | Skip to dash | Skip to dash |
| **Dashboard** | Cycle container (Tacho↔Odo) | Enter Settings | Cycle widget (TripA→TripB→Odo→Clock) | Reset trip (show confirm) |
| **Trip Reset Confirm** | Cancel | Cancel | Confirm reset | Cancel |
| **Settings Menu** | Next item ↓ | Back / Exit to dash | Enter / Toggle / Confirm | Back one level |
| **Settings Value Edit** | Increment value | Exit without save | Confirm value | Decrement value |

**Button Timing:**
- Short press: < 500ms
- Long press: ≥ 2000ms
- Debounce: 20ms

**State Machine:**
```
SPLASH ──(timeout/button)──► DASHBOARD ◄──(MODE long)──► SETTINGS
                                 │                            │
                                 └──(SELECT long)──► TRIP_RESET_CONFIRM
```

**T041: Theme Module**
- Files: `main/app/app_theme.h`, `main/app/app_theme.cpp`
- 5 preset themes (Neon Mint, Amber Classic, Ice White, Hot Pink, Toxic Green)

**T042: Alerts Module**
- Files: `main/app/app_alerts.h`, `main/app/app_alerts.cpp`
- Alert state management

**T043: Update main.cpp**
- Full initialization sequence with all subsystems

**T044: Splash Screen (Code-Based)**
- Files: `main/app/screen_splash.h`, `main/app/screen_splash.cpp`
- Programmatic LVGL screen (no SquareLine export)
- Content:
  - "BARONESS MOTO CO" in red font (large, centered)
  - Dark background
  - Optional: Brief fade-in animation
- Behaviour:
  - Display for 1-2 seconds on boot
  - Auto-transition to main dashboard
  - Skip on any button press
- Red colour: #FF0000 or theme-appropriate red

**T045: Settings Screen (Code-Based)**
- Files: `main/app/screen_settings.h`, `main/app/screen_settings.cpp`
- Programmatic LVGL menu (no SquareLine export)
- Navigation (see T040 button logic table):
  - MODE short: Next menu item
  - MODE long: Back one level (exit to dash from top)
  - SELECT short: Enter submenu / Toggle / Confirm
  - SELECT long: Back one level
- Menu structure:
  ```
  SETTINGS
  ├── Theme ────────► [Neon Mint] [Amber] [Ice] [Pink] [Toxic]
  ├── Units ─────────► Speed: [km/h | mph]
  │                    Clock: [24h | 12h]
  ├── Calibration ──► Wheel: [2000] mm
  │                    Speed PPR: [1]
  │                    Tach PPR: [1]
  │                    Cylinders: [4]
  │                    Redline: [10000] RPM
  ├── Trip ─────────► Reset Trip A? [Yes/No]
  │                    Reset Trip B? [Yes/No]
  └── System ───────► Factory Reset? [Confirm]
                       About (version, build date)
  ```
- Visual style: Monospace font, highlight current item, theme colours
- Changes saved to NVS immediately
- Exit returns to main dashboard with transition animation

### Phase 9: Documentation

**T047: README.md**
- Build instructions, hardware requirements, pin mapping

**T048: PIN_MAPPING.md**
- Detailed GPIO reference
