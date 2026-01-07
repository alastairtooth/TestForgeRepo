# Templates

Starter templates for new skills, commands, scripts, and READMEs. Copy and customise.

## Contents

| Template | Use When |
|----------|----------|
| `skill/SKILL.md` | Creating a new skill in `.claude/skills/` |
| `command/command.md` | Creating a new command in `.claude/commands/` |
| `script/script.py` | Creating a Python script with argparse |
| `script/script.sh` | Creating a Bash script with --help |
| `readme/README.md` | Adding a README to a new directory |
| `copyright/COPYRIGHT-HEADERS.md` | Reference for AGPL-3.0 copyright headers |

## Usage

```bash
# Create a new skill
cp .claude/templates/skill/SKILL.md .claude/skills/[domain]/[name]-skill/SKILL.md

# Create a new command
cp .claude/templates/command/command.md .claude/commands/[name].md

# Create a new Python script
cp .claude/templates/script/script.py scripts/[name].py
chmod +x scripts/[name].py

# Create a new Bash script
cp .claude/templates/script/script.sh scripts/[name].sh
chmod +x scripts/[name].sh
```

Then replace all `{{placeholders}}` with actual values.

## Quality Checks

After creating from template, run the audit to verify compliance:

```bash
python3 .claude/skills/quality/audit-skill/scripts/audit.py --type [skill|command|script|readme]
```

## Related

- `.claude/best-practices/` - Detailed requirements for each type
- `.claude/skills/quality/audit-skill/` - Automated compliance checking
