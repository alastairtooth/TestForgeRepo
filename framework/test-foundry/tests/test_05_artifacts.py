"""
Suite 5: Artifact Validation

Tests artifact generation and validation using fixtures.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))

from assertions import TestAssertions
from fixtures import FixtureManager


PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
VALIDATE_ARTIFACTS = PROJECT_ROOT / ".claude" / "skills" / "foundry" / "pipeline-skill" / "scripts" / "validate-artifacts.py"


class ArtifactTests:
    """Test suite for artifact validation."""

    def __init__(self):
        self.assertions = TestAssertions("Artifact Validation")
        self.fixtures = FixtureManager()

    def run_all(self) -> dict:
        """Run all artifact tests."""
        self.test_5_1_output_fixture_complete()
        self.test_5_2_all_artifacts_present()
        self.test_5_3_audit_log_format()
        self.test_5_4_test_report_format()
        self.test_5_5_input_preserved()
        return self.assertions.get_summary()

    def test_5_1_output_fixture_complete(self) -> None:
        """Test 5.1: Output fixture has complete structure."""
        output_dir = self.fixtures.get_output_folder("test-auto-valid-v23")

        if not output_dir.exists():
            self.assertions.record_fail(
                "5.1", "Output fixture complete",
                f"Output fixture not found: {output_dir}"
            )
            return

        # Check for engram file
        engram_file = output_dir / "test-auto-valid-v23.engram"
        artifacts_dir = output_dir / "artifacts"

        if engram_file.exists() and artifacts_dir.exists():
            self.assertions.record_pass(
                "5.1", "Output fixture complete",
                "Engram and artifacts folder present"
            )
        else:
            missing = []
            if not engram_file.exists():
                missing.append("engram file")
            if not artifacts_dir.exists():
                missing.append("artifacts folder")
            self.assertions.record_fail(
                "5.1", "Output fixture complete",
                f"Missing: {', '.join(missing)}"
            )

    def test_5_2_all_artifacts_present(self) -> None:
        """Test 5.2: All 4 required artifacts are present."""
        output_dir = self.fixtures.get_output_folder("test-auto-valid-v23")
        artifacts_dir = output_dir / "artifacts"

        required = [
            "01-audit-log.md",
            "02-test-report.md",
            "03-portrait-prompt.md",
            "04-executive-summary.md",
        ]

        missing = []
        for artifact in required:
            if not (artifacts_dir / artifact).exists():
                missing.append(artifact)

        if not missing:
            self.assertions.record_pass(
                "5.2", "All artifacts present",
                f"All {len(required)} artifacts found"
            )
        else:
            self.assertions.record_fail(
                "5.2", "All artifacts present",
                f"Missing: {', '.join(missing)}"
            )

    def test_5_3_audit_log_format(self) -> None:
        """Test 5.3: Audit log has correct format."""
        output_dir = self.fixtures.get_output_folder("test-auto-valid-v23")
        audit_log = output_dir / "artifacts" / "01-audit-log.md"

        if not audit_log.exists():
            self.assertions.record_fail(
                "5.3", "Audit log format",
                "Audit log not found"
            )
            return

        content = audit_log.read_text()

        # Check for required sections
        required_sections = ["Phase Summary", "Quality Gates"]
        missing = [s for s in required_sections if s not in content]

        if not missing:
            self.assertions.record_pass(
                "5.3", "Audit log format",
                "Required sections present"
            )
        else:
            self.assertions.record_fail(
                "5.3", "Audit log format",
                f"Missing sections: {', '.join(missing)}"
            )

    def test_5_4_test_report_format(self) -> None:
        """Test 5.4: Test report has correct format."""
        output_dir = self.fixtures.get_output_folder("test-auto-valid-v23")
        test_report = output_dir / "artifacts" / "02-test-report.md"

        if not test_report.exists():
            self.assertions.record_fail(
                "5.4", "Test report format",
                "Test report not found"
            )
            return

        content = test_report.read_text()

        # Check for required elements
        has_results = "Test Results" in content
        has_rating = "EL Rating" in content or "EL99" in content

        if has_results and has_rating:
            self.assertions.record_pass(
                "5.4", "Test report format",
                "Results and rating sections present"
            )
        else:
            missing = []
            if not has_results:
                missing.append("Test Results")
            if not has_rating:
                missing.append("EL Rating")
            self.assertions.record_fail(
                "5.4", "Test report format",
                f"Missing: {', '.join(missing)}"
            )

    def test_5_5_input_preserved(self) -> None:
        """Test 5.5: Input file preserved in artifacts/input/."""
        output_dir = self.fixtures.get_output_folder("test-auto-valid-v23")
        input_dir = output_dir / "artifacts" / "input"

        if not input_dir.exists():
            self.assertions.record_fail(
                "5.5", "Input preserved",
                "artifacts/input/ folder not found"
            )
            return

        # Check for any files in input
        input_files = list(input_dir.iterdir())

        if input_files:
            self.assertions.record_pass(
                "5.5", "Input preserved",
                f"Input preserved: {input_files[0].name}"
            )
        else:
            self.assertions.record_fail(
                "5.5", "Input preserved",
                "No files in artifacts/input/"
            )


if __name__ == "__main__":
    tests = ArtifactTests()
    results = tests.run_all()

    print(f"\n=== Suite 5: {results['suite']} ===")
    for r in results["results"]:
        status = "✓" if r["passed"] else "✗"
        print(f"  {status} {r['test_id']}: {r['name']}")
    print(f"\n{results['passed']}/{results['total']} passed")
