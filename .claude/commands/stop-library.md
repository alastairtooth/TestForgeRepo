/stop-library - Stop the Engram Library webserver

## Usage

```
/stop-library
```

## Examples

```
/stop-library
> Library server stopped

/stop-library
> Library server not running
```

## Instructions

Run the stop script:

```bash
./scripts/stop-library.sh
```

The script handles checking if the server is running and stopping it gracefully.

## See Also

- `.claude/skills/library/website-skill/SKILL.md` - Full documentation
- `/start-library` - Start the webserver
