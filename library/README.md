# Engram Library

Production engrams deployed and ready for use.

## Contents

| Folder | Purpose |
|--------|---------|
| `engrams/` | Deployed engrams by type (fictional, real) |
| `reality/` | Reality.md templates for context control |
| `transcripts/` | Conversation logs (gitignored) |

## Browsing the Library

Start the webserver to browse engrams visually:

```bash
/start-library
# Opens at http://localhost:8000
```

Stop when done:
```bash
/stop-library
```

## Engram Structure

Each deployed engram has its own folder:

```
library/engrams/fictional/vera-montrose/
├── vera-montrose.engram           # Main engram file
├── vera-montrose-headshot.png     # Portrait image
├── vera-montrose-psychometrics.json  # Big Five, MBTI, etc.
├── vera-montrose-user-manual.md   # Working guide
└── archive/                       # Previous versions
```

## Index

All engrams are indexed in `engrams/index.csv` with:

- Slug, name, demographics
- Role and workplace
- MBTI type and EL rating
- Key skills

## Deploying Engrams

Use the foundry pipeline to deploy new engrams:

```bash
/foundry [input]
# or
/foundry-create [prompt]
```

See [Library Guide](../docs/guides/engram/library.md) for deployment details.

## Related

- [Library Guide](../docs/guides/engram/library.md) - Full deployment documentation
- [Foundry Guide](../docs/guides/engram/foundry.md) - Processing pipeline
