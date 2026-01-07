/user-guide [engram] - Generate psychometric user guide for an engram

## Usage

```
/user-guide [slug]           # By slug
/user-guide [name]           # By display name
/user-guide [path]           # By file path
```

## Examples

```
/user-guide vera-montrose
/user-guide "Darren Benson"
/user-guide foundry/output/new-engram/new-engram.engram
```

## Output

Creates in the library folder:
- `[slug]-psychometrics.json` - Test results (Big Five, MBTI, Enneagram, Clifton)
- `[slug]-user-manual.md` - User guide

View in library: http://localhost:8000 → [Name] → User Guide tab

## Instructions

When this command is invoked, run:

```bash
python3 .claude/skills/library/user-manual-skill/scripts/user_manual.py --engram "[argument]" --run-tests -v
```

## See Also

- `/start-library` - Browse at http://localhost:8000
- `/foundry` - Full pipeline (includes user guide)
