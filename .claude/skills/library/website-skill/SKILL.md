---
name: start-library
description: /start-library - Start the Engram Library webserver at http://localhost:8000 (project)
---

# Library Website Skill

Manage the Engram Library webserver for browsing engrams in a web interface.

## When to Use

Activate this skill when the user:
- Says "start the library" or "run the library"
- Wants to "browse engrams"
- Says "stop the library" or "stop the webserver"
- Asks about the library website

## Instructions

When this skill is invoked:

1. **Check if running** - The script checks if server is already active
2. **Start server** - Run `start-library.sh` to launch on port 8000
3. **Report status** - Inform user the library is available at http://localhost:8000

For stopping:
1. **Run stop script** - Execute `stop-library.sh`
2. **Confirm** - Report server stopped

## Examples

```bash
./scripts/start-library.sh   # Start the webserver
./scripts/stop-library.sh    # Stop the webserver
```

## Starting the Server

Run the start script:

```bash
./scripts/start-library.sh
```

After starting, inform the user the library is available at http://localhost:8000

The script handles graceful checks (exits cleanly if already running).

## Stopping the Server

Run the stop script:

```bash
./scripts/stop-library.sh
```

The script handles graceful checks (exits cleanly if not running).

## Shortcuts

Users can also use these commands:
- `/start-library` - Start the webserver
- `/stop-library` - Stop the webserver

## What's Served

The library webserver serves the `library/` folder which contains:

```
library/
├── index.html           # Main landing page
├── engrams/
│   ├── index.csv        # Master index
│   ├── real/            # Biographical engrams
│   └── fictional/       # Synthetic personas
├── playground/          # Interactive tools
└── transcripts/         # Conversation logs
```

## Reference Files

- Library root: `library/`
- Engram index: `library/engrams/index.csv`

## See Also

- `/stop-library` - Stop the webserver
- `library/deploy-skill` - Deploy engrams to the library
- `library/check-skill` - Audit library health
