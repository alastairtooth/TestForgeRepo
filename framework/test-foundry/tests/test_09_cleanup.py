"""
Suite 9: Cleanup Verification

Tests that cleanup procedures are documented and fixtures demonstrate them.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))

from assertions import TestAssertions
from fixtures import FixtureManager


PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
ROUTING_MD = PROJECT_ROOT / ".claude" / "skills" / "foundry" / "pipeline-skill" / "ROUTING.md"


class CleanupTests:
    """Test suite for cleanup verification."""

    def __init__(self):
        self.assertions = TestAssertions("Cleanup Verification")
        self.fixtures = FixtureManager()
        self.routing_content = ""
        if ROUTING_MD.exists():
            self.routing_content = ROUTING_MD.read_text()

    def run_all(self) -> dict:
        """Run all cleanup tests."""
        self.test_9_1_cleanup_documented()
        self.test_9_2_input_preservation_fixture()
        self.test_9_3_artifacts_input_structure()
        return self.assertions.get_summary()

    def test_9_1_cleanup_documented(self) -> None:
        """Test 9.1: Cleanup (Phase 11) is documented."""
        if not self.routing_content:
            self.assertions.record_fail(
                "9.1", "Cleanup documented",
                "ROUTING.md not found"
            )
            return

        # Look for cleanup or phase 11
        has_cleanup = "cleanup" in self.routing_content.lower()
        has_phase_11 = "Phase 11" in self.routing_content or "phase 11" in self.routing_content.lower()

        if has_cleanup or has_phase_11:
            self.assertions.record_pass(
                "9.1", "Cleanup documented",
                "Cleanup/Phase 11 documented in ROUTING.md"
            )
        else:
            self.assertions.record_fail(
                "9.1", "Cleanup documented",
                "No cleanup documentation found"
            )

    def test_9_2_input_preservation_fixture(self) -> None:
        """Test 9.2: Fixture demonstrates input preservation."""
        output_dir = self.fixtures.get_output_folder("test-auto-valid-v23")
        input_dir = output_dir / "artifacts" / "input"

        if not output_dir.exists():
            self.assertions.record_fail(
                "9.2", "Input preservation fixture",
                "Output fixture not found"
            )
            return

        if input_dir.exists() and list(input_dir.iterdir()):
            self.assertions.record_pass(
                "9.2", "Input preservation fixture",
                "artifacts/input/ contains preserved source"
            )
        else:
            self.assertions.record_fail(
                "9.2", "Input preservation fixture",
                "No preserved input in fixture"
            )

    def test_9_3_artifacts_input_structure(self) -> None:
        """Test 9.3: artifacts/input/ structure is correct."""
        output_dir = self.fixtures.get_output_folder("test-auto-valid-v23")
        input_dir = output_dir / "artifacts" / "input"

        if not input_dir.exists():
            self.assertions.record_fail(
                "9.3", "Artifacts input structure",
                "artifacts/input/ not found"
            )
            return

        # Check for intent or engram file
        files = list(input_dir.iterdir())
        valid_extensions = [".intent.md", ".engram", "-source.md"]

        has_valid = any(
            any(f.name.endswith(ext) for ext in valid_extensions)
            for f in files
        )

        if has_valid:
            self.assertions.record_pass(
                "9.3", "Artifacts input structure",
                f"Valid source file preserved: {files[0].name}"
            )
        else:
            self.assertions.record_fail(
                "9.3", "Artifacts input structure",
                f"No valid source file in artifacts/input/"
            )


if __name__ == "__main__":
    tests = CleanupTests()
    results = tests.run_all()

    print(f"\n=== Suite 9: {results['suite']} ===")
    for r in results["results"]:
        status = "✓" if r["passed"] else "✗"
        print(f"  {status} {r['test_id']}: {r['name']}")
    print(f"\n{results['passed']}/{results['total']} passed")
