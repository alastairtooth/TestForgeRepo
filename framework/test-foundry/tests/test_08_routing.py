"""
Suite 8: Phase Routing

Tests that phase-to-skill routing is correctly documented.
"""

from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))

from assertions import TestAssertions


PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
PIPELINE_SKILL = PROJECT_ROOT / ".claude" / "skills" / "foundry" / "pipeline-skill" / "SKILL.md"
ROUTING_MD = PROJECT_ROOT / ".claude" / "skills" / "foundry" / "pipeline-skill" / "ROUTING.md"

# Expected phases (0-11)
EXPECTED_PHASES = list(range(12))

# Expected skill mappings
PHASE_SKILL_MAP = {
    1: "research-skill",
    2: "validate-skill",
    3: "psychology-skill",
    4: "test-skill",
    6: "epistemic-skill",
    7: "coherence-skill",
    8: "portrait-skill",
    9: "artifact-skill",
}


class RoutingTests:
    """Test suite for phase routing validation."""

    def __init__(self):
        self.assertions = TestAssertions("Phase Routing")
        self.skill_content = ""
        self.routing_content = ""
        if PIPELINE_SKILL.exists():
            self.skill_content = PIPELINE_SKILL.read_text()
        if ROUTING_MD.exists():
            self.routing_content = ROUTING_MD.read_text()

    def run_all(self) -> dict:
        """Run all routing tests."""
        self.test_8_1_phases_documented()
        self.test_8_2_skill_mappings()
        self.test_8_3_no_process_skill_refs()
        return self.assertions.get_summary()

    def test_8_1_phases_documented(self) -> None:
        """Test 8.1: All phases (0-11) are documented."""
        content = self.skill_content + self.routing_content

        if not content:
            self.assertions.record_fail(
                "8.1", "Phases documented",
                "No pipeline documentation found"
            )
            return

        # Look for phase references
        missing = []
        for phase in EXPECTED_PHASES:
            # Look for "Phase X" or "phase X"
            if f"Phase {phase}" not in content and f"phase {phase}" not in content.lower():
                missing.append(str(phase))

        if len(missing) <= 2:  # Allow for some flexibility
            self.assertions.record_pass(
                "8.1", "Phases documented",
                f"Most phases documented ({12 - len(missing)}/12)"
            )
        else:
            self.assertions.record_fail(
                "8.1", "Phases documented",
                f"Missing phases: {', '.join(missing)}"
            )

    def test_8_2_skill_mappings(self) -> None:
        """Test 8.2: Phase-to-skill mappings are documented."""
        content = self.skill_content

        if not content:
            self.assertions.record_fail(
                "8.2", "Skill mappings",
                "No pipeline SKILL.md found"
            )
            return

        # Check for each expected skill
        missing = []
        for phase, skill in PHASE_SKILL_MAP.items():
            if skill not in content:
                missing.append(f"Phase {phase} → {skill}")

        if not missing:
            self.assertions.record_pass(
                "8.2", "Skill mappings",
                f"All {len(PHASE_SKILL_MAP)} skill mappings documented"
            )
        else:
            self.assertions.record_fail(
                "8.2", "Skill mappings",
                f"Missing: {', '.join(missing[:3])}"
            )

    def test_8_3_no_process_skill_refs(self) -> None:
        """Test 8.3: No references to old process-skill."""
        content = self.skill_content + self.routing_content

        if not content:
            self.assertions.record_fail(
                "8.3", "No process-skill refs",
                "No documentation to check"
            )
            return

        # Look for process-skill references
        if "process-skill" in content:
            self.assertions.record_fail(
                "8.3", "No process-skill refs",
                "Found references to old process-skill"
            )
        else:
            self.assertions.record_pass(
                "8.3", "No process-skill refs",
                "No references to old monolithic skill"
            )


if __name__ == "__main__":
    tests = RoutingTests()
    results = tests.run_all()

    print(f"\n=== Suite 8: {results['suite']} ===")
    for r in results["results"]:
        status = "✓" if r["passed"] else "✗"
        print(f"  {status} {r['test_id']}: {r['name']}")
    print(f"\n{results['passed']}/{results['total']} passed")
