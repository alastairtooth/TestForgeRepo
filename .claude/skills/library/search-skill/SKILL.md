---
name: library-search
description: /search [query] - Search engrams by name, slug, or filters (project)
---

# Library Search Skill

Fast engram lookup using `library/engrams/index.csv`. Use this instead of filesystem searches.

## When to Use

Activate this skill when:
- Looking up an engram by name or slug
- Finding engrams for `/chat`, `/chat-conversation`, `/chat-dragons-den`, `/chat-interview`
- Searching for engrams by criteria (role, nationality, MBTI, etc.)
- Listing available engrams

## Instructions

When this skill is invoked:

1. **Parse query** - Extract search term and any filter flags
2. **Search index** - Match against name, slug, or filtered columns
3. **Return results** - Output JSON with path and metadata
4. **Handle multiple matches** - Return array if multiple results

## Examples

```bash
python3 .claude/skills/library/search-skill/scripts/search.py "vera"
python3 .claude/skills/library/search-skill/scripts/search.py --list
python3 .claude/skills/library/search-skill/scripts/search.py --filter nationality=British
python3 .claude/skills/library/search-skill/scripts/search.py --random --filter classification=FICTIONAL
```

## Quick Lookup Protocol

For simple name/slug lookup (most common case):

```python
python3 .claude/skills/library/search-skill/scripts/search.py "query"
```

Returns JSON with path and metadata, or error if not found.

## Usage

```bash
# Search by name or slug (partial match OK)
python3 .claude/skills/library/search-skill/scripts/search.py "talia"
python3 .claude/skills/library/search-skill/scripts/search.py "david-smith"

# List all engrams
python3 .claude/skills/library/search-skill/scripts/search.py --list

# Filter by classification
python3 .claude/skills/library/search-skill/scripts/search.py --filter classification=FICTIONAL

# Filter by multiple criteria
python3 .claude/skills/library/search-skill/scripts/search.py --filter nationality=British --filter mbti=INTJ

# Random engram (useful for testing)
python3 .claude/skills/library/search-skill/scripts/search.py --random

# Random with filter
python3 .claude/skills/library/search-skill/scripts/search.py --random --filter classification=FICTIONAL
```

## Output Format

### Single Match
```json
{
  "found": true,
  "count": 1,
  "engrams": [{
    "slug": "talia-wainwright-deputy-editor",
    "name": "Talia Wainwright",
    "path": "library/engrams/fictional/talia-wainwright-deputy-editor/talia-wainwright-deputy-editor.engram",
    "classification": "FICTIONAL",
    "role": "Deputy Editor",
    "workplace": "Netscape Nation",
    "nationality": "British",
    "mbti": "INTJ",
    "el_rating": "EL99"
  }]
}
```

### Multiple Matches
```json
{
  "found": true,
  "count": 3,
  "engrams": [...]
}
```

### No Match
```json
{
  "found": false,
  "count": 0,
  "error": "No engram found matching 'xyz'"
}
```

## Integration with Other Skills

Other skills should use this for engram lookup:

```python
import subprocess
import json

def find_engram(query):
    result = subprocess.run(
        ["python3", ".claude/skills/library/search-skill/scripts/search.py", query],
        capture_output=True, text=True
    )
    return json.loads(result.stdout)
```

Or for Claude Code native mode, read index.csv directly:

```
1. Read library/engrams/index.csv
2. Match query against 'slug' or 'name' columns (case-insensitive)
3. Get classification (REAL/FICTIONAL) to determine subfolder
4. Construct path: library/engrams/{classification.lower()}/{slug}/{slug}.engram
```

## Columns Available for Filtering

| Column | Description | Example Values |
|--------|-------------|----------------|
| `slug` | Unique identifier | david-smith-engineering-leader |
| `name` | Display name | David Smith |
| `sex` | M/F | M, F |
| `age` | Numeric age | 52 |
| `role` | Job title | Engineering Leader |
| `workplace` | Organisation | Inchcape, Engram Labs |
| `residence` | Location | London, UK |
| `nationality` | Country | British, American |
| `classification` | REAL/FICTIONAL | REAL, FICTIONAL |
| `mbti` | Personality type | INTJ, ENFP |
| `el_rating` | Engram rating | EL99, EL98 |
| `skills` | Expertise areas | Comma-separated list |

## Reference Files

- Index: `library/engrams/index.csv`
- Engram folders: `library/engrams/real/` and `library/engrams/fictional/`

## See Also

- `/chat` - Start conversation (uses search internally)
- `/chat-conversation` - Multi-agent conversation
- `library/deploy-skill` - Deploy new engrams
