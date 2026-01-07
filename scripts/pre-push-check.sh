#!/bin/bash
# Pre-push checks - run before git push to catch CI failures early
# Usage: ./scripts/pre-push-check.sh

set -e

echo "============================================"
echo "  PRE-PUSH CHECKS"
echo "============================================"
echo ""

# Find ruff command
RUFF_CMD=""
if command -v ruff &> /dev/null; then
    RUFF_CMD="ruff"
elif command -v pipx &> /dev/null && pipx list 2>/dev/null | grep -q ruff; then
    RUFF_CMD="pipx run ruff"
elif [ -f "/tmp/quality-check/bin/ruff" ]; then
    RUFF_CMD="/tmp/quality-check/bin/ruff"
else
    echo "Installing ruff to temp venv..."
    python3 -m venv /tmp/quality-check 2>/dev/null || true
    /tmp/quality-check/bin/pip install -q ruff
    RUFF_CMD="/tmp/quality-check/bin/ruff"
fi

# Lint
echo "[1/4] Running ruff lint..."
$RUFF_CMD check scripts/ .claude/skills/ --ignore E501
echo "  ✓ Lint passed"

# Shellcheck
echo "[2/4] Running shellcheck..."
shellcheck scripts/*.sh
echo "  ✓ Shellcheck passed"

# JSON validation
echo "[3/4] Validating engram JSON..."
if [ -d "library/engrams" ]; then
    find library/engrams -name "*.engram" -exec python3 -c "import json; json.load(open('{}'))" \;
    echo "  ✓ JSON validation passed"
else
    echo "  ✓ Skipped (no library/engrams)"
fi

# Foundry tests
echo "[4/4] Running foundry tests..."
python3 framework/test-foundry/run_tests.py --skip-llm --quiet 2>/dev/null || \
    python3 framework/test-foundry/run_tests.py --skip-llm
echo "  ✓ Foundry tests passed"

echo ""
echo "============================================"
echo "  ✓ ALL CHECKS PASSED - safe to push"
echo "============================================"
