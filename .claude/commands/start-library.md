/start-library - Start the Engram Library webserver at http://localhost:8000

## Usage

```
/start-library
```

## Examples

```
/start-library
> Library server started at http://localhost:8000

/start-library
> Library server already running at http://localhost:8000
```

## Instructions

Run the start script:

```bash
./scripts/start-library.sh
```

The script handles:
- Checking if the server is already running
- Starting the Python HTTP server on port 8000
- Running in the background

After running, inform the user the library is available at http://localhost:8000

## See Also

- `.claude/skills/library/website-skill/SKILL.md` - Full documentation
- `/stop-library` - Stop the webserver
