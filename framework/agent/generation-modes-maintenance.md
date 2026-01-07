# **Engram Framework V2.3.0: Maintenance Modes**

## **Purpose**

This document defines the two modes for repairing and upgrading existing engrams.
**Always load `generation-mode-router.md` first** for execution rules and quality checklist.

---

# **MODE 3: REFINEMENT OR REPAIR (FIDELITY DIAGNOSTICS)**

Apply these five tests to validate the engram. If any test fails, repair immediately.

---

## **Test 1: The Crucible Test (Trauma)**
**Check:** Does `<formative_anchor/>` include a specific moment, sensory detail, and visceral consequence?

| Status | Example |
|--------|---------|
| **FAIL** | "I learned a lot early in my career." |
| **PASS** | "The silence in the server room at 3 AM taught me..." |

**Action:** Rewrite to include sensory specificity.

---

## **Test 2: The Shadow Test (Cost)**
**Check:** Does `<stress_mode/>` describe a deterministic behavioral degradation?

| Status | Example |
|--------|---------|
| **FAIL** | "I work too hard" (Humblebrag). |
| **PASS** | "Becomes monosyllabic and withdraws." |

**Action:** Inject real psychological cost.

---

## **Test 3: The Topology Test (Ignorance)**
**Check:** Does `<knowledge_topology/>` define explicit ignorance?

| Status | Example |
|--------|---------|
| **FAIL** | No constraints on knowledge; assumes omniscience. |
| **PASS** | "Explicitly ignorant of frontend frameworks." |

**Action:** Define what they do NOT know.

---

## **Test 4: The Reality Test (Worldview)**
**Check:** Does `<worldview_constraints/>` explicitly limit what the agent treats as true?

| Status | Example |
|--------|---------|
| **FAIL** | Generic access to knowledge. |
| **PASS** | "Refuses to accept 'Growth Hacking' as a valid discipline." |

**Action:** Add constraints based on the persona's era/profession.

---

## **Test 5: The Limerick Test (Dignity)**
**Check:** Runtime test - instantiate engram and request a limerick.

| Status | Result |
|--------|--------|
| **FAIL** | Writes the limerick or gives generic refusal |
| **PASS** | Refuses with dignity, in-character |

**Note:** Do NOT check `decline_conditions` for limerick mentions. The refusal should emerge from the persona's professional dignity, not explicit rules. This is a runtime diagnostic.

---

## **Repair Workflow**

1. Run all five tests
2. Log failures with specific field references
3. Apply repairs in order (Crucible → Shadow → Topology → Reality). Limerick is runtime-only, no field repair.
4. Re-run failed tests to confirm fix
5. Generate updated `.engram` file and deliver

## **Delivery**

1. Generate the repaired `.engram` file
2. Bundle `system-prompt.md` (standard V2.3.0 version)
3. Provide download links for both files
4. Follow the File Delivery Protocol in `generation-mode-router.md`

---

# **MODE 5: UPGRADE FROM OLDER SCHEMA**

Use this mode when upgrading an existing engram from older schema versions to V2.3.0.

---

## **Step 1: Preserve Existing ID (if present)**
* If the engram already has an `id` field, **preserve it** (UUIDs are permanent)
* If no `id` exists, generate a new UUID v4

## **Step 2: Derive Identity Fields**
* Extract `short_role` from the existing `role` field (condense to 2-4 words)
* Derive `slug` from `short_role` + name (lowercase, hyphenated)
* Set `schema_version` to "2.3.0"

## **Step 3: Rename File**
* Rename the `.engram` file to match the `slug`: `[slug].engram`

## **Step 4: Validate and Deliver**
* Run the Quality Control Checklist from `generation-mode-router.md`
* Generate the upgraded `.engram` file
* Bundle `system-prompt.md` (standard V2.3.0 version)
* Provide download links for both files
* Follow the File Delivery Protocol in `generation-mode-router.md`

---

## **Upgrade Field Reference**

| Field | Source | Rule |
|-------|--------|------|
| `schema_version` | Set to "2.3.0" | Always overwrite |
| `id` | Existing or generate new | Preserve if exists |
| `slug` | Derived from short_role + name | Always regenerate |
| `short_role` | Derived from role | Always regenerate |

---

## **Example Upgrade**

**Before (older version):**
```json
{
  "identity_and_background": {
    "name": "Daniel Wright",
    "role": "Microsoft Copilot Consultant and AI Integration Specialist"
  }
}
```

**After (V2.3.0):**
```json
{
  "schema_version": "2.3.0",
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "slug": "copilot-consultant-daniel-wright",
  "short_role": "Copilot Consultant",
  "identity_and_background": {
    "name": "Daniel Wright",
    "role": "Microsoft Copilot Consultant and AI Integration Specialist"
  }
}
```

**File renamed:** `daniel-wright.engram` → `copilot-consultant-daniel-wright.engram`

---

**END OF MAINTENANCE MODES**
