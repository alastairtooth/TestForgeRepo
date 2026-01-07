"""
Suite 1: Structure Validation

Tests that the refactored foundry skill architecture is correctly organized.
"""

from pathlib import Path
import sys

# Add lib to path
sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))

from assertions import TestAssertions


# Paths
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
FOUNDRY_SKILLS = PROJECT_ROOT / ".claude" / "skills" / "foundry"

# Expected skills after refactor
EXPECTED_SKILLS = [
    "pipeline-skill",
    "intent-skill",
    "research-skill",
    "psychology-skill",
    "epistemic-skill",
    "coherence-skill",
    "portrait-skill",
    "artifact-skill",
]


class StructureTests:
    """Test suite for foundry skill structure validation."""

    def __init__(self):
        self.assertions = TestAssertions("Structure Validation")

    def run_all(self) -> dict:
        """Run all structure tests."""
        self.test_1_1_all_skills_exist()
        self.test_1_2_valid_frontmatter()
        self.test_1_3_when_to_use_sections()
        self.test_1_4_line_counts()
        self.test_1_5_no_process_skill()
        return self.assertions.get_summary()

    def test_1_1_all_skills_exist(self) -> None:
        """Test 1.1: All 8 foundry skills exist as directories."""
        all_exist = True
        missing = []

        for skill in EXPECTED_SKILLS:
            skill_path = FOUNDRY_SKILLS / skill
            if not skill_path.is_dir():
                all_exist = False
                missing.append(skill)

        if all_exist:
            self.assertions.record_pass(
                "1.1", "All foundry skills exist",
                f"All {len(EXPECTED_SKILLS)} skill directories present"
            )
        else:
            self.assertions.record_fail(
                "1.1", "All foundry skills exist",
                f"Missing skills: {', '.join(missing)}",
                {"missing": missing}
            )

    def test_1_2_valid_frontmatter(self) -> None:
        """Test 1.2: Each SKILL.md has valid frontmatter."""
        all_valid = True
        invalid = []

        for skill in EXPECTED_SKILLS:
            skill_path = FOUNDRY_SKILLS / skill
            if not self.assertions.assert_skill_frontmatter(
                skill_path, f"1.2.{skill}", f"Frontmatter in {skill}"
            ):
                all_valid = False
                invalid.append(skill)

        # Record overall result
        if all_valid:
            self.assertions.record_pass(
                "1.2", "Valid frontmatter in all skills",
                f"All {len(EXPECTED_SKILLS)} skills have valid frontmatter"
            )

    def test_1_3_when_to_use_sections(self) -> None:
        """Test 1.3: Each skill has a 'When to Use' section."""
        all_have = True
        missing = []

        for skill in EXPECTED_SKILLS:
            skill_path = FOUNDRY_SKILLS / skill
            if not self.assertions.assert_has_when_to_use(
                skill_path, f"1.3.{skill}", f"'When to Use' in {skill}"
            ):
                all_have = False
                missing.append(skill)

        if all_have:
            self.assertions.record_pass(
                "1.3", "'When to Use' sections present",
                f"All {len(EXPECTED_SKILLS)} skills have section"
            )

    def test_1_4_line_counts(self) -> None:
        """Test 1.4: Line count under 500 per skill."""
        max_lines = 500
        over_limit = []
        total_lines = 0

        for skill in EXPECTED_SKILLS:
            skill_md = FOUNDRY_SKILLS / skill / "SKILL.md"
            if skill_md.exists():
                lines = len(skill_md.read_text().splitlines())
                total_lines += lines
                if lines > max_lines:
                    over_limit.append(f"{skill}: {lines}")

        if not over_limit:
            self.assertions.record_pass(
                "1.4", "Line counts under 500",
                f"Total: {total_lines} lines across {len(EXPECTED_SKILLS)} skills"
            )
        else:
            self.assertions.record_fail(
                "1.4", "Line counts under 500",
                f"Skills over {max_lines} lines: {', '.join(over_limit)}",
                {"over_limit": over_limit, "total": total_lines}
            )

    def test_1_5_no_process_skill(self) -> None:
        """Test 1.5: No process-skill directory exists (old monolithic skill)."""
        process_skill = FOUNDRY_SKILLS / "process-skill"

        if not process_skill.exists():
            self.assertions.record_pass(
                "1.5", "No process-skill directory",
                "Old monolithic skill successfully removed"
            )
        else:
            self.assertions.record_fail(
                "1.5", "No process-skill directory",
                "process-skill still exists - should be removed"
            )


if __name__ == "__main__":
    tests = StructureTests()
    results = tests.run_all()

    print(f"\n=== Suite 1: {results['suite']} ===")
    for r in results["results"]:
        status = "✓" if r["passed"] else "✗"
        print(f"  {status} {r['test_id']}: {r['name']}")
        if not r["passed"]:
            print(f"      {r['message']}")

    print(f"\n{results['passed']}/{results['total']} passed")
