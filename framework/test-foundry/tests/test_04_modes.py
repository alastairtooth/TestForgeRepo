"""
Suite 4: Mode Detection

Tests that pipeline mode detection logic is correctly documented.
"""

from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))

from assertions import TestAssertions


PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
PIPELINE_SKILL = PROJECT_ROOT / ".claude" / "skills" / "foundry" / "pipeline-skill" / "SKILL.md"


class ModeTests:
    """Test suite for mode detection validation."""

    def __init__(self):
        self.assertions = TestAssertions("Mode Detection")
        self.skill_content = ""
        if PIPELINE_SKILL.exists():
            self.skill_content = PIPELINE_SKILL.read_text()

    def run_all(self) -> dict:
        """Run all mode detection tests."""
        self.test_4_1_create_mode_documented()
        self.test_4_2_migrate_minor_documented()
        self.test_4_3_regrade_mode_documented()
        self.test_4_4_repair_mode_documented()
        self.test_4_5_mode_detection_logic()
        return self.assertions.get_summary()

    def test_4_1_create_mode_documented(self) -> None:
        """Test 4.1: Create mode for intent files is documented."""
        if not self.skill_content:
            self.assertions.record_fail(
                "4.1", "Create mode documented",
                "pipeline-skill/SKILL.md not found"
            )
            return

        if "create" in self.skill_content.lower() and ".intent" in self.skill_content:
            self.assertions.record_pass(
                "4.1", "Create mode documented",
                "Intent file → create mode documented"
            )
        else:
            self.assertions.record_fail(
                "4.1", "Create mode documented",
                "Create mode not properly documented"
            )

    def test_4_2_migrate_minor_documented(self) -> None:
        """Test 4.2: Minor migration mode documented."""
        if not self.skill_content:
            self.assertions.record_fail(
                "4.2", "Migrate minor documented",
                "pipeline-skill/SKILL.md not found"
            )
            return

        if "migrate_minor" in self.skill_content:
            self.assertions.record_pass(
                "4.2", "Migrate minor documented",
                "migrate_minor mode documented"
            )
        else:
            self.assertions.record_fail(
                "4.2", "Migrate minor documented",
                "migrate_minor mode not found in documentation"
            )

    def test_4_3_regrade_mode_documented(self) -> None:
        """Test 4.3: Regrade mode documented."""
        if not self.skill_content:
            self.assertions.record_fail(
                "4.3", "Regrade mode documented",
                "pipeline-skill/SKILL.md not found"
            )
            return

        if "regrade" in self.skill_content.lower():
            self.assertions.record_pass(
                "4.3", "Regrade mode documented",
                "Regrade mode documented"
            )
        else:
            self.assertions.record_fail(
                "4.3", "Regrade mode documented",
                "Regrade mode not found in documentation"
            )

    def test_4_4_repair_mode_documented(self) -> None:
        """Test 4.4: Repair mode documented."""
        if not self.skill_content:
            self.assertions.record_fail(
                "4.4", "Repair mode documented",
                "pipeline-skill/SKILL.md not found"
            )
            return

        if "repair" in self.skill_content.lower():
            self.assertions.record_pass(
                "4.4", "Repair mode documented",
                "Repair mode documented"
            )
        else:
            self.assertions.record_fail(
                "4.4", "Repair mode documented",
                "Repair mode not found in documentation"
            )

    def test_4_5_mode_detection_logic(self) -> None:
        """Test 4.5: Mode detection logic is documented."""
        if not self.skill_content:
            self.assertions.record_fail(
                "4.5", "Mode detection logic",
                "pipeline-skill/SKILL.md not found"
            )
            return

        # Look for mode detection section
        if "Mode Detection" in self.skill_content or "mode detection" in self.skill_content:
            self.assertions.record_pass(
                "4.5", "Mode detection logic",
                "Mode detection section present"
            )
        else:
            self.assertions.record_fail(
                "4.5", "Mode detection logic",
                "No mode detection section found"
            )


if __name__ == "__main__":
    tests = ModeTests()
    results = tests.run_all()

    print(f"\n=== Suite 4: {results['suite']} ===")
    for r in results["results"]:
        status = "✓" if r["passed"] else "✗"
        print(f"  {status} {r['test_id']}: {r['name']}")
    print(f"\n{results['passed']}/{results['total']} passed")
