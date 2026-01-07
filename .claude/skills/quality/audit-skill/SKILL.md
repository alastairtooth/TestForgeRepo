---
name: audit-skill
description: /audit-quality [type] - Check project against best practices (project)
---

# Quality Audit Skill

Audit project files against best-practices checklists.

## When to Use

- "Check if READMEs follow best practices"
- "Audit the skills in this project"
- "Are my scripts following conventions?"
- Before major releases or reviews
- After creating new skills, commands, or scripts

## Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `type` | What to audit: `readme`, `skill`, `command`, `script`, `all` | `all` |

## Instructions

When this skill is invoked:

1. **Run the audit script:**
   ```bash
   python3 .claude/skills/quality/audit-skill/scripts/audit.py --type [type]
   ```

2. **Review the report** - Shows passed, issues, and missing items

3. **Offer to fix issues:**
   - "Found X issues. Would you like me to fix them?"
   - If yes, read the relevant best-practices guide
   - Create or update files to comply

4. **For fixes, always:**
   - Read `.claude/best-practices/[type].md` first
   - Follow the checklist and structure
   - Preserve existing content where possible

## Examples

```
/audit-quality                  # Audit everything
/audit-quality readme           # Check READMEs only
/audit-quality skill            # Check SKILL.md files
/audit-quality command          # Check command files
/audit-quality script           # Check scripts
```

## Audit Checks

### README (`readme`)

- Title clearly states what this is
- One-paragraph description of purpose
- Structure/contents overview
- Links to related documentation
- Scannable formatting (headers, bullets, tables)

### Skill (`skill`)

- Frontmatter with name and description
- Description starts with `/command-name`
- "When to Use" section with trigger phrases
- "Instructions" section with numbered steps
- "Examples" section
- "See Also" section

### Command (`command`)

- First line is `/command-name [args] - description`
- Usage section with syntax
- Examples section
- Listed in `/engram-help`

### Script (`script`)

- Shebang line present
- Executable permissions
- Supports `--help`
- Documented in `scripts/README.md`

## Output Format

The script outputs a markdown report:

```markdown
# Quality Audit Report

## README Files

### Passed (5)
- foundry/README.md
- library/README.md

### Issues (2)
- framework/README.md: Missing "Contents" section

### Missing (1)
- .claude/README.md: Folder has no README
```

## Templates

Report output format is defined in `templates/audit-report-template.md`.

```
.claude/skills/quality/audit-skill/
├── SKILL.md
├── scripts/
│   └── audit.py
└── templates/
    └── audit-report-template.md
```

## See Also

- `.claude/best-practices/` - The checklists used for auditing
- `library/check-skill` - Library-specific health checks
