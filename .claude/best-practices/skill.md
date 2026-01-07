# Best Practices: Skills

## Template

Start from the template to ensure compliance:

```bash
cp .claude/templates/skill/SKILL.md .claude/skills/[domain]/[name]-skill/SKILL.md
```

Then replace all `{{placeholders}}` with actual values.

## Checklist

Before considering a skill complete:

- [ ] `SKILL.md` exists with frontmatter (name, description)
- [ ] Description starts with `/skill-name` and explains when to use
- [ ] Clear "When to Use" section with trigger phrases
- [ ] Step-by-step instructions the AI can follow
- [ ] Examples with expected inputs/outputs
- [ ] Scripts (if any) have `--help` and are executable
- [ ] Templates (if any) use `{{placeholder}}` syntax and `-template` suffix
- [ ] Related skills/commands listed in "See Also"
- [ ] Folder follows naming: `[name]-skill/`

## Structure

### Required: SKILL.md

```markdown
---
name: example-skill
description: /example - Brief description of what this does (project)
---

# [Name] Skill

One-line summary.

## When to Use

- "Trigger phrase one"
- "Trigger phrase two"
- When user asks about X

## Instructions

Step-by-step what the AI should do:

1. First step
2. Second step
3. Third step

## Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `arg1` | What it does | value |

## Examples

```
/example foo        # Does X
/example bar --flag # Does Y
```

## See Also

- `related-skill` - Brief description
- `/related-command` - Brief description
```

### Optional: scripts/

```
[name]-skill/
├── SKILL.md
└── scripts/
    ├── main.py
    └── lib/
```

### Optional: templates/

For skills that generate reports, artifacts, or structured output:

```
[name]-skill/
├── SKILL.md
├── scripts/
└── templates/
    ├── report-template.md
    └── summary-template.md
```

**When to use templates:**

- Skill generates markdown reports or summaries
- Output format needs to be consistent and maintainable
- Non-developers may need to update output structure
- Validation or quality checks depend on output format

**Template conventions:**

| Convention | Example |
|------------|---------|
| Use `{{placeholder}}` syntax | `{{engram_name}}`, `{{test_date}}` |
| Suffix with `-template` | `audit-log-template.md` |
| Include comments for complex sections | `<!-- Repeat for each test -->` |
| Keep templates self-documenting | Add section headers even if brief |

**Example template:**

```markdown
# {{report_type}}: {{subject_name}}

**Generated:** {{date}}
**Status:** {{status_badge}}

## Summary

{{executive_summary}}

## Details

<!-- Repeat for each item -->
| Item | Result |
|------|--------|
| {{item_name}} | {{item_result}} |
```

**Benefits:**

- Output changes don't require code modifications
- Easy to review and update report structure
- Clear separation between logic and presentation
- Simplifies validation (check template compliance)

## Examples

### Good

```markdown
## When to Use

- "Run tests on this engram"
- "Check if the engram passes validation"
- When user wants to verify engram quality before deployment
```

### Bad

```markdown
## When to Use

This skill is used for testing.
```

(Too vague, no trigger phrases)

## Anti-patterns

| Pattern | Problem | Fix |
|---------|---------|-----|
| No frontmatter | Won't be discovered | Add `---` block with name/description |
| Vague description | AI won't know when to invoke | Start with `/command` + specific triggers |
| Wall of text instructions | Hard to follow | Numbered steps, clear actions |
| Missing examples | Unclear usage | Add 2-3 concrete examples |
| Hardcoded paths | Breaks portability | Use relative paths or config |
| No error handling docs | AI doesn't know failure modes | Document what can go wrong |
| Inline report formats | Hard to maintain output structure | Use `templates/` folder with `.md` files |
| Undocumented placeholders | Template users don't know valid values | List placeholders in SKILL.md or template comments |

## Naming Convention

- Folder: `[descriptive-name]-skill/`
- Always use `-skill` suffix
- Group by area: `engram/`, `foundry/`, `library/`, `scenario/`, `framework/`

## Scripts

If the skill includes scripts:

- Must be executable (`chmod +x`)
- Must support `--help`
- Use `scripts/lib/config.py` for configuration
- Handle errors gracefully with clear messages
- Output should be parseable (JSON for data, Markdown for reports)
