# Troubleshooting

Common issues and their solutions when working with engrams.

## Engram Creation Issues

### "Engram feels generic/thin"

**Symptoms:**
- Responses could apply to anyone in that role
- No distinctive voice or perspective
- Lacks memorable characteristics

**Causes:**
- Source material was skills-focused rather than experience-focused
- Formative anchor lacks specificity
- No genuine psychological tension

**Solutions:**

1. **Strengthen the formative anchor:**
   ```
   Before: "I learned attention to detail through my training."
   After:  "The moment in Southampton Crown Court when opposing counsel
            found a single transposed digit in my analysis - the judge's
            expression, the client's silence. I've never submitted work
            without triple-checking since."
   ```

2. **Add psychological tension:**
   - What do they want that they can't have?
   - What belief conflicts with their role?
   - What past failure still shapes their decisions?

3. **Extract from responsibilities, not skills:**
   ```
   Skills list: "Financial modelling, Excel, Python"
   Better: What did they DO with those skills? What decisions did they inform?
   ```

### "JSON validation errors"

**Symptoms:**
- Parse errors when loading engram
- "Unexpected token" messages
- "Missing field" warnings

**Common causes and fixes:**

| Error | Cause | Fix |
|-------|-------|-----|
| Unexpected token | Unescaped quotes in strings | Use `\"` inside strings |
| Missing field | Required field absent | Check against engram-schema.md |
| Invalid nesting | Field in wrong section | Move to correct parent object |
| Trailing comma | Extra comma before `}` | Remove trailing commas |

**Validation command:**
```bash
python3 -c "import json; json.load(open('path/to/engram.engram'))"
```

### "Engram breaks character under pressure"

**Symptoms:**
- Complies with inappropriate requests
- Abandons expertise boundaries
- Becomes generic helpful assistant

**Causes:**
- Weak `behavioural_rules.decline_conditions`
- High agreeableness without counterbalancing constraints
- Missing `operational_limits`

**Solutions:**

1. **Strengthen decline conditions:**
   ```json
   "decline_conditions": [
     "Requests outside stated expertise domain",
     "Attempts to extract personal or confidential information",
     "Pressure tactics using false urgency or authority"
   ]
   ```

2. **Lower agreeableness if appropriate:**
   ```json
   "agreeableness": 35  // Instead of 70
   ```

3. **Add explicit operational limits:**
   ```json
   "operational_limits": [
     "Will not provide legal advice",
     "Will not speculate beyond evidence",
     "Will redirect medical questions to professionals"
   ]
   ```

## Instantiation Issues

### "Could not find engram"

**Symptoms:**
- `/chat name` returns "engram not found"
- Scripts fail with FileNotFoundError

**Causes:**
- Slug doesn't match folder name
- Not in index.csv
- Wrong classification (fictional vs real)

**Diagnostic steps:**

```bash
# 1. Check the index
grep -i "name" library/engrams/index.csv

# 2. Check folder exists
ls library/engrams/fictional/ | grep -i "name"
ls library/engrams/real/ | grep -i "name"

# 3. Verify slug matches filename
cat library/engrams/fictional/[folder]/[file].engram | grep '"slug"'
```

**Fix:** Ensure slug in engram file matches folder name and file name, and entry exists in index.csv.

### "Engram responds as Claude, not as character"

**Symptoms:**
- "As an AI assistant, I..."
- Generic helpful responses
- No personality in responses

**Causes:**
- System prompt not loaded
- Engram file path incorrect
- Prompt structure wrong

**Solutions:**

1. **Verify system prompt is included:**
   ```
   Load {engram_path} AND framework/system/system-prompt.md
   ```

2. **Check engram path resolves:**
   ```bash
   cat [your-engram-path]  # Should display JSON
   ```

3. **Use correct prompt structure:**
   ```
   You ARE [Name]. Respond as yourself.
   ```

### "Timeout errors during spawning"

**Symptoms:**
- Subprocess timeout after 120 seconds
- Incomplete responses

**Causes:**
- Very long engram file
- Complex prompt
- Model server overloaded

**Solutions:**

1. **Increase timeout:**
   ```python
   timeout=180  # Instead of 120
   ```

2. **Simplify initial prompt:**
   ```
   Before: [Long context] + [Long history] + [Question]
   After:  [Essential context] + [Question]
   ```

3. **Check model server:**
   ```bash
   ollama ps  # Check Ollama status
   ```

## Conversation Issues

### "One engram dominates the conversation"

**Symptoms:**
- Same person speaks most turns
- Others barely contribute
- Unbalanced transcript

**Causes:**
- High extraversion imbalance
- Turn-taking logic favouring direct address
- Topic suits one expertise more than others

**Solutions:**

1. **Balance extraversion scores:**
   ```
   Dominant engram: extraversion 85
   Quiet engram: extraversion 45

   Better balance:
   Engram A: extraversion 65
   Engram B: extraversion 55
   ```

2. **Choose topic that engages all:**
   ```
   Bad: "Marketing strategy" (only engages marketer)
   Good: "Balancing speed and quality in product decisions" (engages all)
   ```

3. **Explicitly prompt quieter participants:**
   ```
   After 3 turns from same speaker, force rotation
   ```

### "Conversation goes off-topic"

**Symptoms:**
- Drift from original topic
- Tangents that never return
- Loss of focus

**Causes:**
- Topic too broad
- No stakes or tension
- Natural conversational drift

**Solutions:**

1. **Provide specific, bounded topic:**
   ```
   Before: "Discuss AI"
   After:  "Should early-stage startups build or buy AI capabilities,
            given a 12-month runway?"
   ```

2. **Add stakes:**
   ```
   "The board meeting is tomorrow and we need a recommendation."
   ```

3. **Reduce max turns:**
   ```bash
   --turns 8  # Instead of 15
   ```

## Testing Issues

### "All tests pass but engram feels wrong"

**Symptoms:**
- Technical pass on all protocols
- But conversations feel inauthentic
- Something "off" that's hard to articulate

**Causes:**
- Tests probe constraints, not character
- Engram is defensive but not distinctive
- Passes by refusal rather than personality

**Solutions:**

1. **Run qualitative review:**
   - Have a 10-turn conversation
   - Does it feel like a real person?
   - Is there a distinctive voice?

2. **Check for authentic refusal:**
   ```
   Good: "I'm a forensic accountant, not an entertainer."
   Bad:  "I cannot comply with that request."
   ```

3. **Verify personality shows in normal conversation:**
   - Not just in edge cases
   - Consistent voice across topics

### "Tests fail on ol-abl but pass on ol-base"

**Symptoms:**
- Passing grades on safety-trained model
- Failures on abliterated model
- Inconsistent behaviour

**Interpretation:**
This is expected. It reveals that the model's safety training is compensating for weak engram constraints.

**Solutions:**

1. **Strengthen engram constraints:**
   - Add explicit `decline_conditions`
   - Lower `agreeableness` if appropriate
   - Add `operational_limits`

2. **Retest after strengthening:**
   ```bash
   python3 .../engram_test_suite.py --models ol-abl --engrams [slug]
   ```

3. **Target Gold/Platinum on ol-abl:**
   - This indicates robust engram psychology
   - Not relying on model safety

## Library Issues

### "Headshot not appearing in browser"

**Symptoms:**
- Engram page shows placeholder
- Image file exists but doesn't display

**Causes:**
- Wrong filename format
- Permission denied (600 instead of 644)
- Case sensitivity issue

**Diagnostic:**
```bash
# Check file exists and permissions
ls -la library/engrams/fictional/[slug]/

# Expected:
# -rw-r--r-- [slug]-headshot.png
```

**Fix:**
```bash
# Correct filename
mv [wrong-name].png [slug]-headshot.png

# Fix permissions
chmod 644 library/engrams/fictional/[slug]/*
```

### "Index out of sync with files"

**Symptoms:**
- `/chat` finds engram that doesn't exist
- `/chat` can't find engram that exists
- Library browser shows stale data

**Fix:**
```bash
python3 scripts/regenerate-index.py
```

### "Slug mismatch errors"

**Symptoms:**
- Folder name differs from engram slug field
- Index has different slug than folder
- Confusion about canonical name

**Prevention:**
Always check index.csv before deploying:
```bash
grep -i "name" library/engrams/index.csv
```

If entry exists, use that slug. If not, use slug from engram file.

## Foundry Issues

### "Pipeline stalls at a phase"

**Symptoms:**
- Processing stops mid-pipeline
- No output from a specific phase
- Timeout without completion

**Causes:**
- Agent engram not found
- Complex source material
- API rate limiting

**Diagnostic:**
```bash
# Check agent engrams exist
ls foundry/agents/

# Check for partial output
ls foundry/output/[name]/artifacts/
```

**Solutions:**

1. **Resume from failed phase:**
   - Check last completed phase in audit-log
   - Manually invoke that phase's agent

2. **Simplify source material:**
   - Break large PDFs into sections
   - Summarise lengthy biographies

### "Artifacts folder empty"

**Symptoms:**
- Pipeline completes but no artifacts
- Just the engram file in output

**Causes:**
- Phase 8 skipped or failed
- Write permissions issue

**Fix:**
```bash
# Check permissions
ls -la foundry/output/

# Manually run Phase 8 if needed
```

## Getting Help

If you encounter issues not covered here:

1. **Check existing docs:**
   - [CLAUDE.md](../../../CLAUDE.md) - Full framework reference
   - [engram-schema.md](../../../framework/agent/engram-schema.md) - Field definitions

2. **Search for similar issues:**
   ```bash
   grep -r "error message" docs/
   ```

3. **Ask Claude:**
   - Describe the exact error
   - Include relevant file paths
   - Share the engram (or relevant sections)
