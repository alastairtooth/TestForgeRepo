# Session Context: Python Best Practices Audit & Refactoring

**Date:** 2025-12-29
**Task:** Audit Python codebase against Context7 library docs and implement best practices

## What Was Done

### 1. Created Shared HTTP Client Module

**File:** `scripts/lib/http.py`

A new centralised HTTP client with:
- **Session management** - Connection pooling for efficiency
- **Automatic retries** - 3 retries on 502/503/504 gateway errors
- **Tuple timeouts** - `(connect_timeout, read_timeout)` format
- **Standard headers** - Engram Framework identification
- **Helper functions** - `openrouter_request()`, `ollama_request()`

### 2. Updated 5 Files to Use Shared HTTP Client

| File | Location |
|------|----------|
| executor.py | `.claude/skills/framework/test-skill/scripts/` |
| judge.py | `.claude/skills/framework/test-skill/scripts/` |
| psychometric.py | `.claude/skills/engram/psychometric-skill/scripts/` |
| user_manual.py | `.claude/skills/library/user-manual-skill/scripts/` |
| __init__.py | `scripts/lib/` (exports) |

**Change pattern:**
```python
# Before
import requests
response = requests.post(url, json=payload, timeout=120)

# After
from scripts.lib.http import get_session
with get_session() as session:
    response = session.post(url, json=payload, timeout=(5.0, 120.0))
```

### 3. Created Python Best Practices Document

**File:** `.claude/best-practices/python.md`

Covers:
- YAML security (always `safe_load()`)
- requests library patterns
- Pillow image processing
- Error handling guidelines
- API key security

### 4. Updated Documentation

- `.claude/best-practices/README.md` - Added python.md to table
- `.claude/best-practices/script.md` - Added cross-reference to python.md

## Testing Checklist

### Quick Validation

```bash
# Check Python syntax
python3 -m py_compile scripts/lib/http.py
python3 -m py_compile .claude/skills/framework/test-skill/scripts/executor.py
python3 -m py_compile .claude/skills/framework/test-skill/scripts/judge.py

# Check imports work
python3 -c "from scripts.lib.http import get_session, api_request, APIError; print('OK')"
```

### Functional Tests

```bash
# Run the test framework (uses executor.py and judge.py)
/framework-test viktor-volkov quick

# Run psychometric test (uses psychometric.py)
python3 .claude/skills/engram/psychometric-skill/scripts/psychometric.py --engram viktor-volkov --test bigfive -v

# Generate user manual (uses user_manual.py)
python3 .claude/skills/library/user-manual-skill/scripts/user_manual.py --engram viktor-volkov --run-tests -v
```

### Full Test Suite

```bash
# Run foundry test suite
cd framework/test-foundry && python3 run_tests.py
```

## Files NOT Changed (Already Compliant)

- `scripts/lib/config.py` - Already uses `yaml.safe_load()`
- `scripts/generate_headshots.py` - Uses Pillow with context managers
- `.claude/skills/engram/instantiate-skill/scripts/backends/ollama.py` - Uses streaming which requires direct requests

## Rollback

If issues arise, the key change is the HTTP client. To rollback:

1. Remove the `from http import get_session` imports
2. Add back `import requests`
3. Change `with get_session() as session: session.post(...)` back to `requests.post(...)`
4. Change `timeout=(5.0, 120.0)` back to `timeout=120`

## Key Audit Findings

| Area | Status | Notes |
|------|--------|-------|
| YAML Security | ✅ PASS | All uses `safe_load()` |
| HTTP Timeouts | ✅ PASS | All calls have timeouts |
| Pillow Usage | ✅ PASS | Context managers used |
| Session Reuse | ✅ FIXED | Now uses shared sessions |
| Retry Logic | ✅ FIXED | Auto-retry on gateway errors |
| Documentation | ✅ ADDED | python.md best practices |
