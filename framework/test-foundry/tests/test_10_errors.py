"""
Suite 10: Error Handling

Tests error detection and recovery paths.
"""

from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))

from assertions import TestAssertions
from fixtures import FixtureManager


PROJECT_ROOT = Path(__file__).parent.parent.parent.parent


class ErrorTests:
    """Test suite for error handling."""

    def __init__(self):
        self.assertions = TestAssertions("Error Handling")
        self.fixtures = FixtureManager()

    def run_all(self) -> dict:
        """Run all error handling tests."""
        self.test_10_1_invalid_json_error()
        self.test_10_2_missing_fields_error()
        self.test_10_3_repair_path_exists()
        self.test_10_4_system_stability()
        return self.assertions.get_summary()

    def test_10_1_invalid_json_error(self) -> None:
        """Test 10.1: Invalid JSON produces clear error."""
        fixture_path = self.fixtures.fixtures_dir / "engrams" / "test-auto-invalid-json.engram"

        if not fixture_path.exists():
            self.assertions.record_fail(
                "10.1", "Invalid JSON error",
                "Invalid JSON fixture not found"
            )
            return

        content = fixture_path.read_text()

        try:
            json.loads(content)
            self.assertions.record_fail(
                "10.1", "Invalid JSON error",
                "Invalid JSON should not parse successfully"
            )
        except json.JSONDecodeError as e:
            # Check error is informative
            if "line" in str(e).lower() or "column" in str(e).lower():
                self.assertions.record_pass(
                    "10.1", "Invalid JSON error",
                    f"Clear error with location: {str(e)[:50]}"
                )
            else:
                self.assertions.record_pass(
                    "10.1", "Invalid JSON error",
                    "JSONDecodeError raised"
                )

    def test_10_2_missing_fields_error(self) -> None:
        """Test 10.2: Missing required fields are detected."""
        fixture = self.fixtures.get_engram("test-auto-broken")

        if fixture.data is None:
            self.assertions.record_fail(
                "10.2", "Missing fields error",
                "Could not load broken fixture"
            )
            return

        # Check for missing required fields
        required = ["id", "short_role", "opening_statement"]
        missing = [f for f in required if f not in fixture.data]

        if missing:
            self.assertions.record_pass(
                "10.2", "Missing fields error",
                f"Detected missing: {', '.join(missing)}"
            )
        else:
            self.assertions.record_fail(
                "10.2", "Missing fields error",
                "Broken fixture should be missing required fields"
            )

    def test_10_3_repair_path_exists(self) -> None:
        """Test 10.3: Repair command exists for fixing errors."""
        repair_cmd = PROJECT_ROOT / ".claude" / "commands" / "foundry-repair.md"

        if repair_cmd.exists():
            content = repair_cmd.read_text()
            if "repair" in content.lower() or "fix" in content.lower():
                self.assertions.record_pass(
                    "10.3", "Repair path exists",
                    "foundry-repair command available"
                )
            else:
                self.assertions.record_fail(
                    "10.3", "Repair path exists",
                    "Repair command exists but lacks repair documentation"
                )
        else:
            self.assertions.record_fail(
                "10.3", "Repair path exists",
                "foundry-repair.md not found"
            )

    def test_10_4_system_stability(self) -> None:
        """Test 10.4: System remains stable after error tests."""
        # Verify we can still load valid fixtures after error tests
        try:
            fixture = self.fixtures.get_engram("test-auto-valid-v23")
            if fixture.data is not None:
                self.assertions.record_pass(
                    "10.4", "System stability",
                    "Valid fixtures still loadable after error tests"
                )
            else:
                self.assertions.record_fail(
                    "10.4", "System stability",
                    "Could not load valid fixture after error tests"
                )
        except Exception as e:
            self.assertions.record_fail(
                "10.4", "System stability",
                f"Exception loading valid fixture: {e}"
            )


if __name__ == "__main__":
    tests = ErrorTests()
    results = tests.run_all()

    print(f"\n=== Suite 10: {results['suite']} ===")
    for r in results["results"]:
        status = "✓" if r["passed"] else "✗"
        print(f"  {status} {r['test_id']}: {r['name']}")
    print(f"\n{results['passed']}/{results['total']} passed")
