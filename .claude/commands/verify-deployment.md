/verify-deployment [slug] - Verify complete engram deployment (12-point checklist)

## Usage

```
/verify-deployment [slug]
```

## Examples

```
/verify-deployment alistair-drummond-forensic-accountant
> Checking deployment...
> Library: 6/6 checks passed
> Foundry: 5/5 checks passed
> Deployment complete

/verify-deployment incomplete-engram
> Library: 4/6 checks passed
> Missing: headshot, user manual
```

## Checks Performed

### Library (6 checks)
1. Engram file exists
2. Headshot exists
3. Psychometrics JSON exists
4. User manual exists
5. Entry in index.csv
6. Validation block with EL rating

### Foundry (5 checks)
1. 01-audit-log.md exists
2. 02-test-report.md exists
3. 03-portrait-prompt.md exists
4. 04-executive-summary.md exists
5. Source files in artifacts/input/

## Instructions

When this command is invoked, run:

```bash
python3 scripts/verify-deployment.py [slug]
```

## See Also

- `/foundry` - Run the full pipeline
- `/user-guide` - Generate user guide if missing
