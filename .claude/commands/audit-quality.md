/audit-quality [type] - Check project against best practices

## Usage

```
/audit-quality              # Audit everything
/audit-quality readme       # Check README files only
/audit-quality skill        # Check SKILL.md files only
/audit-quality command      # Check command files only
/audit-quality script       # Check script files only
```

## Behaviour

Runs the audit script and reports:
- **Passed** - Files meeting best practices
- **Issues** - Files with problems (listed)
- **Missing** - Expected files that don't exist

After reporting, offers to fix identified issues.

## Instructions

When this command is invoked:

1. **Run the audit:**
   ```bash
   python3 .claude/skills/quality/audit-skill/scripts/audit.py --type [type]
   ```
   Default type is `all` if not specified.

2. **Display the report** to the user

3. **If issues or missing files found**, ask:
   "Found X issues and Y missing files. Would you like me to fix them?"

4. **If user wants fixes:**
   - Read the relevant best-practices guide (`.claude/best-practices/[type].md`)
   - Create missing files following the guide structure
   - Update files with issues to comply with checklist
   - Preserve existing content where possible

## Examples

```
/audit-quality
> # Quality Audit Report
> **Summary:** 15 passed, 3 with issues, 1 missing
> ...
> Found 3 issues and 1 missing file. Would you like me to fix them?

/audit-quality readme
> # Quality Audit Report
> ## README Files
> ### Passed (5)
> - foundry/README.md
> ...
```

## See Also

- `.claude/best-practices/` - Checklists used for auditing
- `quality/audit-skill` - The underlying skill
