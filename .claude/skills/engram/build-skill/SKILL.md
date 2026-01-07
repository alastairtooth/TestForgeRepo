---
name: build-skill
description: /foundry-create [prompt] - Create a new engram interactively (project)
---

# Build Engram Skill

Create structured intent files from brief descriptions, ready for Foundry processing.

## When to Use

Activate this skill when the user:
- Says "make engram", "create engram", "add engram"
- Provides a name or description to turn into an engram
- Wants to add someone to the foundry pipeline
- Asks to create an intent file

## Examples

```
/foundry "Alan Sugar in 1984"
/foundry "A Victorian street urchin who grew up to be a detective"
/foundry "My colleague Sarah Chen, senior product manager at Acme Corp"
/foundry "Paul Smith, Product Manager"
```

## Instructions

When this skill is invoked:

1. **Check for existing items** - Look in `foundry/input/` for pending files
2. **Parse and classify** - Extract name, role, era, and classification hints
3. **Determine classification** - Real vs fictional (ask if ambiguous)
4. **Disambiguate** - For real people, verify identity with web search
5. **Check library** - Warn if similar slug already exists
6. **Create intent file** - Save to `foundry/input/[real|fictional]/[slug].intent.md`
7. **Confirm next steps** - Tell user to run `/foundry` or `/foundry-backlog`

## Workflow

### Step 0: Check for Existing Pipeline Items

Check `foundry/input/real/` and `foundry/input/fictional/` for existing `.intent.md` or `.engram` files.

**If files exist**, ask the user:
```
There are existing items in the Foundry pipeline:
- [list files]

What would you like to do?
1. Add alongside - Keep existing items and add this one
2. Replace all - Clear the pipeline and add only this new engram
3. Cancel - Don't add anything
```

### Step 1: Parse and Classify

Parse the intent to extract:
- Classification hint (if "real" or "fictional" prefix provided)
- Name (if provided)
- Role/occupation (if implied)
- Era/time period (if specified)
- Any other context clues

### Step 2: Determine Classification

**Clearly REAL (no need to ask):**
- Famous historical figures (Winston Churchill, Alan Sugar)
- Public figures with unique identifiers (title, company, era)
- User explicitly said "real" or "my colleague/friend/boss"

**Clearly FICTIONAL (no need to ask):**
- Literary/film characters (Sherlock Holmes, Darth Vader)
- User explicitly said "fictional" or described a character concept
- Fantastical elements (wizard, starship captain)

**AMBIGUOUS - YOU MUST ASK:**
- Common names without context ("Paul Smith", "Sarah Jones")
- Generic role descriptions ("a product manager", "a consultant")

When ambiguous, ask:
```
Is this a real person or a fictional persona?
- If REAL: Do you have additional details to identify them?
- If FICTIONAL: I'll create a unique character based on the description.
```

### Step 3: Disambiguate (REAL People Only)

- Search to check for multiple matches
- If multiple famous people share the name, ask which one
- If it's a private individual, ask for distinguishing details

### Step 4: Check for Existing Library Entry

Before creating the intent file, check `library/engrams/index.csv` for matching or similar slugs.

**If potential duplicate found**, warn the user:
```
"[Name]" (or similar) already exists in the library.
1. Continue anyway - Create intent file
2. Version now - Use a different slug (e.g., alan-sugar-entrepreneur-1984)
3. Cancel - Don't create this intent file
```

### Step 5: Create the Intent File

Use the template from `templates/intent-template.md`.

Save to the correct location:
- Real people: `foundry/input/real/[slug].intent.md`
- Fictional: `foundry/input/fictional/[slug].intent.md`
- Slug format: `name-role` (e.g., `alan-sugar-entrepreneur`)

**For real people:** Do a web search to gather basic facts (birth year, known roles, key achievements) to enrich the intent file.

### Step 6: Confirm and Next Steps

Show the user the created intent file path and summary.

Tell them: "Intent file created. Run `/foundry [path]` or `/foundry-backlog` to process it into a full engram."

## 🚨 MANDATORY: Full Pipeline Completion

**DO NOT** consider the engram complete until ALL of these steps are done:

```
1. CREATE    → foundry/input/[slug].engram (or .intent.md)     ✓ This skill
2. VALIDATE  → Run foundry pipeline (10 phases)                → /foundry or /foundry-backlog
3. OUTPUT    → foundry/output/[slug]/ with artifacts           → Automatic
4. DEPLOY    → library/engrams/[type]/[slug]/                  → library/deploy-skill
5. HEADSHOT  → Generate via scripts/generate_headshots.py      → Manual/auto
6. INDEX     → Update index.csv                                → library/deploy-skill
```

**Common mistake:** Skipping steps 2-3 and deploying directly to library. This results in:
- Missing foundry/output/ folder
- No artifacts (audit log, test report, portrait prompt, executive summary)
- No headshot
- Incomplete audit trail

**When creating "quick" engrams**, you must still complete all 6 steps. The foundry pipeline can be simplified but not skipped entirely.

## Completion Checklist

Before reporting an engram as "done", verify:

- [ ] `foundry/output/[slug]/[slug].engram` exists
- [ ] `foundry/output/[slug]/artifacts/01-audit-log.md` exists
- [ ] `foundry/output/[slug]/artifacts/02-test-report.md` exists
- [ ] `foundry/output/[slug]/artifacts/03-portrait-prompt.md` exists
- [ ] `foundry/output/[slug]/artifacts/04-executive-summary.md` exists
- [ ] `library/engrams/[type]/[slug]/[slug].engram` exists
- [ ] `library/engrams/[type]/[slug]/[slug]-headshot.png` exists
- [ ] Entry in `library/engrams/index.csv`

## Reference Files

- Intent schema: `framework/agent/intent-schema.md`
- Intent template: `templates/intent-template.md`
- Library index: `library/engrams/index.csv`

## See Also

- `/foundry` - Process an engram through the full Foundry pipeline
- `/foundry-backlog` - Process all pending engrams automatically
- `engram/validate-skill` - Validate engram against schema
