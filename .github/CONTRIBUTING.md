# Contributing to Engram Framework

**The Standard for Verified Cognitive Engineering**

We welcome contributions that advance the science of legible, engineered synthetic identity. This is **heavy infrastructure**, not a chatbot playground. We hold contributors to a fiduciary standard of quality.

## 1. The "No-Slop" Policy (AI Usage)

**We do not accept "Blind AI" code.**

We use AI tools extensively (Claude, Cursor, Gemini), but we do not accept code that has been pasted blindly from an LLM.
*   **The Rule:** You must understand every line you submit.
*   **The Test:** If asked "Why does this line exist?", "AI wrote it" is an immediate rejection.
*   **Vetting:** AI is great for scaffolding, but terrible for the specific architectural constraints of *this* framework (sovereign identity vs. context).

## 2. The Evidence Requirement

**No Transcript = No Merge.**

Because this framework deals with non-deterministic psychology, unit tests are not enough.
*   **Logic Changes:** If you change the Compiler, Schema, or Agent Logic, you must provide a **transcript** of an engram running the new code.
*   **Evidence:** Show the engram *resisting* a pressure test or *correctly* using a new affordance.
*   **Location:** Paste the transcript link or snippet in your Pull Request description.

## 3. Pull Request Process

1.  **DCO Sign-off:** We require a Developer Certificate of Origin.
    *   Commit with `git commit -s` to sign off.
    *   This certifies you have the right to submit this code under the GNU AGPLv3 license.
2.  **Description:** Explain the *architectural impact*, not just the code change.
3.  **Clean History:** Squash your "wip" commits before requesting review.

## 4. Development Standards

*   **Code Style:** Python (Black), JSON (Standard indentation, no trailing commas).
*   **Documentation:** Updates to `docs/` are mandatory for any user-facing change.
*   **Tone:** See [Documentation Standards](../docs/standards/documentation.md). No corporate fluff.

## 5. Quick Start

```bash
# Clone repository
git clone https://github.com/engram-labs/engram-framework.git

# Install dependencies
pip install -r scripts/requirements.txt

# Run the Test Suite (The ultimate arbiter of truth)
python3 .claude/skills/framework/test-skill/scripts/engram_test_suite.py --list
```
