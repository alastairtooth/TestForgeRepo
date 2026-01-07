# ENGRAM LABS: Brand Identity & Style Guide

**Version:** 1.0.0
**Status:** Active
**Date:** December 2025

-----

## 1\. Core Philosophy

**Identity, Engineered.**
Engram Labs is not a creative agency; it is a heavy industry facility for cognitive architecture. Our aesthetic is **"The Vault."**

  * **Keywords:** Fiduciary, Infrastructure, High-Fidelity, Solid-State, Permanent.
  * **Anti-Patterns:** No gradients, no soft shadows, no rounded corners, no "friendly" AI illustrations, no biological metaphors.

-----

## 2\. Visual Identity

### The Emblem

The logo is a solid block of brushed tungsten/steel with a deeply debossed "E". It represents a permanent, immutable mark of identity.

  * **Primary Usage:** The full square block.
  * **Site Icon (Favicon):** The square block containing the "E" (no text).
  * **Context:** Always displayed against a dark background (`#1A1A1A`).

### Color Palette (The Vault Scheme)

| Role | Name | Hex | Usage |
| :--- | :--- | :--- | :--- |
| **Background** | **The Void** | `#1A1A1A` | Main page background. Not black, but a deep charcoal. |
| **Primary Text** | **Signal White** | `#FFFFFF` | Headlines, critical inputs, active states. |
| **Secondary Text** | **Technical Grey** | `#A0A0A0` | Sub-headlines, body copy, labels. |
| **Interface** | **Brushed Steel** | `#3C3C3C` | Buttons, form backgrounds. |
| **Borders** | **Frame Grey** | `#555555` | Input borders, structural lines. |
| **Accent (Action)** | **Molten Orange** | `#F25C05` | Hover states, error messages. |
| **Accent (Success)** | **Terminal Green** | `#33FF57` | Success messages, system confirmations. |

-----

## 3\. Typography System

### Primary Font: Manrope

  * **Usage:** Headlines, Body Copy.
  * **Weights:** Bold (700/800) for Headlines, Regular (400) for Body.
  * **Character:** Industrial, geometric, highly legible.

### Secondary Font: Fira Code

  * **Usage:** Buttons, Input Fields, Labels, System Messages.
  * **Weights:** Bold (700) for Buttons, Regular (400) for Inputs.
  * **Styling:** Always use **UPPERCASE** with `letter-spacing: 1px`.

-----

## 4\. UI Component Engineering

### The "Capsule" Input

The signature interaction element is the **Input/Button Fusion**. They appear as a single mechanical tool.

  * **Structure:** Flex row, zero gap, flush alignment.
  * **Height:** Fixed `56px` (Heavy).
  * **Borders:** Input has `2px solid #555555` (Top, Left, Bottom). Right border is removed to merge with the button.
  * **Corners:** `0px` Border Radius. Sharp edges only.

### System Messages

  * **Error:**
      * Color: Molten Orange (`#F25C05`).
      * Font: Fira Code, Uppercase.
      * Format: `> INPUT REQUIRED` (No icons).
  * **Success:**
      * Container: Dark Void background, Terminal Green border (`1px solid #33FF57`).
      * Text: Terminal Green (`#33FF57`), Fira Code.
      * Format: `> IDENTITY LOGGED.`

-----

## 5\. Production CSS (The Vault Code)

Use this complete CSS block to replicate the "Engram Vault" form style on any WordPress site using WPForms.

```css
/* --- ENGRAM LABS: VAULT SYSTEM (Production v1.1) --- */

/* 1. MAIN CONTAINER: Center the tool */
.wpforms-inline-fields.wpforms-container {
    max-width: 550px !important;
    margin: 40px auto !important;
}

/* 2. FORM ENGINE: The Flex Grid */
.wpforms-inline-fields form {
    display: flex !important;
    flex-wrap: wrap !important;
    justify-content: center !important;
    align-items: stretch !important; /* Force equal height */
    gap: 0 !important;
}

/* 3. TITLE (LABEL): Bigger and Closer */
.wpforms-inline-fields .wpforms-head-container {
    width: 100% !important;
    flex-basis: 100% !important;
    margin-bottom: 10px !important; /* Gap control */
    padding: 0 !important;
}

.wpforms-inline-fields .wpforms-title {
    font-family: 'Fira Code', monospace !important;
    font-size: 16px !important;
    color: #CCCCCC !important;
    text-align: center !important;
    text-transform: uppercase !important;
    letter-spacing: 2px !important;
    font-weight: normal !important;
    display: block !important;
    margin: 0 !important;
    line-height: 1 !important;
}

/* 4. HIDE GHOST FIELDS */
.wpforms-inline-fields .wpforms-field-text {
    display: none !important;
}

/* 5. INPUT CONTAINER: Zero Margins for Alignment */
.wpforms-inline-fields .wpforms-field-container {
    flex: 1 1 auto !important;
    width: auto !important;
    min-width: 50% !important;
    margin: 0 !important;
    padding: 0 !important;
}

/* 6. INPUT FIELD: The Gap Killer */
.wpforms-inline-fields input[type="email"] {
    box-sizing: border-box !important;
    height: 56px !important;
    width: 100% !important;
    max-width: none !important;
    background-color: #1A1A1A !important;
    border: 2px solid #555555 !important;
    border-right: none !important; 
    border-radius: 0 !important;
    color: #ffffff !important;
    padding: 0 20px !important;
    margin: 0 !important;
    outline: none !important;
    box-shadow: none !important; 
}

/* 6B. CHROME AUTOFILL HACK (Keep it Dark) */
.wpforms-inline-fields input:-webkit-autofill,
.wpforms-inline-fields input:-webkit-autofill:hover, 
.wpforms-inline-fields input:-webkit-autofill:focus, 
.wpforms-inline-fields input:-webkit-autofill:active {
    -webkit-box-shadow: 0 0 0 100px #1A1A1A inset !important;
    -webkit-text-fill-color: #FFFFFF !important;
    transition: background-color 5000s ease-in-out 0s;
    border: 2px solid #555555 !important;
    border-right: none !important;
}

/* 6C. TYPOGRAPHY: Placeholder & Input */
.wpforms-inline-fields input::placeholder {
    font-family: 'Fira Code', monospace !important;
    text-transform: uppercase !important;
    font-size: 13px !important;
    letter-spacing: 1px !important;
    color: #666666 !important;
    opacity: 1 !important;
    line-height: normal !important;
    position: relative;
    top: -1px; /* Optical adjustment */
}
.wpforms-inline-fields input[type="email"] {
    font-family: 'Fira Code', monospace !important;
    text-transform: uppercase !important;
    font-size: 14px !important;
    letter-spacing: 1px !important;
}

/* 7. BUTTON CONTAINER: Zero Margins */
.wpforms-inline-fields .wpforms-submit-container {
    flex: 0 0 auto !important;
    margin: 0 !important;
    padding: 0 !important;
}

/* 8. BUTTON STYLING */
.wpforms-inline-fields button[type="submit"] {
    height: 56px !important;
    background-color: #3C3C3C !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 0 !important;
    padding: 0 35px !important;
    font-family: 'Fira Code', monospace !important;
    font-weight: 700 !important;
    letter-spacing: 1px !important;
    margin: 0 !important;
    cursor: pointer !important;
    vertical-align: top !important;
}

.wpforms-inline-fields button[type="submit"]:hover {
    background-color: #F25C05 !important;
}

/* 9. ERROR MESSAGE */
.wpforms-inline-fields .wpforms-error {
    width: 100% !important;
    color: #F25C05 !important;
    font-family: 'Fira Code', monospace !important;
    font-size: 11px !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
    font-style: normal !important;
    margin-top: 10px !important;
    display: block !important;
}
.wpforms-inline-fields .wpforms-error::before { display: none !important; }

/* 10. ERROR BORDER STABILITY */
.wpforms-inline-fields input.wpforms-error {
    border: 2px solid #555555 !important;
    border-right: none !important;
}
.wpforms-inline-fields input.wpforms-error:focus {
    border-color: #555555 !important;
}

/* 11. MOBILE STACK */
@media (max-width: 600px) {
    .wpforms-inline-fields form {
        flex-direction: column !important;
        gap: 10px !important;
    }
    .wpforms-inline-fields input[type="email"] {
        border-right: 2px solid #555555 !important;
    }
    .wpforms-inline-fields button[type="submit"] {
        width: 100% !important;
    }
}

/* 12. SUCCESS MESSAGE (Terminal Style) */
div.wpforms-confirmation-container-full,
div.wpforms-confirmation-container {
    background-color: #1A1A1A !important;
    border: 1px solid #33FF57 !important;
    color: #33FF57 !important;
    font-family: 'Fira Code', monospace !important;
    font-size: 14px !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
    padding: 20px !important;
    margin: 40px auto !important;
    max-width: 550px !important;
    text-align: center !important;
    box-shadow: 0 0 10px rgba(51, 255, 87, 0.1) !important;
    border-radius: 0 !important;
}
div.wpforms-confirmation-container-full p,
div.wpforms-confirmation-container p {
    margin: 0 !important;
    padding: 0 !important;
    color: #33FF57 !important;
}
```
