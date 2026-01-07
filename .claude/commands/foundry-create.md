/foundry-create [prompt] - Create a new engram interactively

## Usage

```
/foundry-create [description or name]
```

Runs the interactive character creation flow:
1. Parse constraints from prompt
2. Detect REAL vs FICTIONAL
3. Run calibration (FICTIONAL) or research (REAL)
4. Generate intent file
5. Process through full pipeline

## Examples

```
# Fictional characters
/foundry-create "A forensic accountant in Manchester"
/foundry-create "Victorian detective specialising in art forgery"

# Real people
/foundry-create "Mo Gawdat"
/foundry-create "Steve Jobs in his NeXT era"
```

## Output

Creates files in `foundry/input/[real|fictional]/` then processes through pipeline.

## See Also

- `/foundry` - Process existing engram
- `/foundry-backlog` - Batch processing
