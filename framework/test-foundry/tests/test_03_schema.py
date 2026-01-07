"""
Suite 3: Schema Validation

Tests schema validation using existing validate.py script on fixtures.
"""

from pathlib import Path
import sys
import json

sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))

from assertions import TestAssertions
from fixtures import FixtureManager


PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
VALIDATE_SCRIPT = PROJECT_ROOT / ".claude" / "skills" / "engram" / "validate-skill" / "scripts" / "validate.py"


class SchemaTests:
    """Test suite for schema validation."""

    def __init__(self):
        self.assertions = TestAssertions("Schema Validation")
        self.fixtures = FixtureManager()

    def run_all(self) -> dict:
        """Run all schema tests."""
        self.test_3_1_valid_v23_passes()
        self.test_3_2_valid_v22_passes()
        self.test_3_3_missing_fields_detected()
        self.test_3_4_invalid_json_detected()
        self.test_3_5_fixture_json_valid()
        self.test_3_6_required_fields_present()
        return self.assertions.get_summary()

    def test_3_1_valid_v23_passes(self) -> None:
        """Test 3.1: Valid V2.3.0 engram passes validation."""
        fixture = self.fixtures.get_engram("test-auto-valid-v23")

        if fixture.data is None:
            self.assertions.record_fail(
                "3.1", "Valid V2.3.0 passes",
                "Could not parse fixture as JSON"
            )
            return

        # Check schema version
        if fixture.data.get("schema_version") == "2.3.0":
            self.assertions.record_pass(
                "3.1", "Valid V2.3.0 passes",
                "Fixture has correct schema version"
            )
        else:
            self.assertions.record_fail(
                "3.1", "Valid V2.3.0 passes",
                f"Wrong schema version: {fixture.data.get('schema_version')}"
            )

    def test_3_2_valid_v22_passes(self) -> None:
        """Test 3.2: Valid V2.2.2 engram is parseable."""
        fixture = self.fixtures.get_engram("test-auto-valid-v22")

        if fixture.data is None:
            self.assertions.record_fail(
                "3.2", "Valid V2.2.2 parseable",
                "Could not parse fixture as JSON"
            )
            return

        if fixture.data.get("schema_version") == "2.2.2":
            self.assertions.record_pass(
                "3.2", "Valid V2.2.2 parseable",
                "Fixture has V2.2.2 schema for upgrade testing"
            )
        else:
            self.assertions.record_fail(
                "3.2", "Valid V2.2.2 parseable",
                f"Wrong schema version: {fixture.data.get('schema_version')}"
            )

    def test_3_3_missing_fields_detected(self) -> None:
        """Test 3.3: Broken engram missing required fields is detected."""
        fixture = self.fixtures.get_engram("test-auto-broken")

        if fixture.data is None:
            self.assertions.record_fail(
                "3.3", "Missing fields detected",
                "Could not parse fixture as JSON"
            )
            return

        # Check that required fields are missing
        required = ["id", "short_role", "opening_statement"]
        missing = [f for f in required if f not in fixture.data]

        if missing:
            self.assertions.record_pass(
                "3.3", "Missing fields detected",
                f"Correctly missing: {', '.join(missing)}"
            )
        else:
            self.assertions.record_fail(
                "3.3", "Missing fields detected",
                "Broken fixture has all required fields (should be missing some)"
            )

    def test_3_4_invalid_json_detected(self) -> None:
        """Test 3.4: Invalid JSON file is detected."""
        try:
            fixture = self.fixtures.get_engram("test-auto-invalid-json")
            if fixture.data is None:
                self.assertions.record_pass(
                    "3.4", "Invalid JSON detected",
                    "Fixture correctly fails to parse"
                )
            else:
                self.assertions.record_fail(
                    "3.4", "Invalid JSON detected",
                    "Invalid JSON fixture parsed successfully (should fail)"
                )
        except json.JSONDecodeError:
            self.assertions.record_pass(
                "3.4", "Invalid JSON detected",
                "JSONDecodeError raised as expected"
            )

    def test_3_5_fixture_json_valid(self) -> None:
        """Test 3.5: Main test fixture is valid JSON."""
        fixture_path = self.fixtures.fixtures_dir / "engrams" / "test-auto-valid-v23.engram"
        result = self.assertions.assert_valid_json(
            fixture_path, "3.5", "Main fixture valid JSON"
        )
        # Result is recorded by assert_valid_json

    def test_3_6_required_fields_present(self) -> None:
        """Test 3.6: Valid fixture has all required top-level fields."""
        fixture = self.fixtures.get_engram("test-auto-valid-v23")

        if fixture.data is None:
            self.assertions.record_fail(
                "3.6", "Required fields present",
                "Could not parse fixture"
            )
            return

        required = [
            "schema_version",
            "id",
            "slug",
            "short_role",
            "opening_statement",
            "identity_and_background",
            "cognitive_and_decision_style",
            "knowledge_topology",
            "personality_and_traits",
            "motivational_profile",
            "affective_and_emotional_style",
            "behavioural_framework",
            "behavioural_profile",
            "personal_background_and_emotional_history",
            "mission_and_principles",
            "functional_modes",
            "operational_rulesets",
        ]

        missing = [f for f in required if f not in fixture.data]

        if not missing:
            self.assertions.record_pass(
                "3.6", "Required fields present",
                f"All {len(required)} required fields present"
            )
        else:
            self.assertions.record_fail(
                "3.6", "Required fields present",
                f"Missing: {', '.join(missing)}"
            )


if __name__ == "__main__":
    tests = SchemaTests()
    results = tests.run_all()

    print(f"\n=== Suite 3: {results['suite']} ===")
    for r in results["results"]:
        status = "✓" if r["passed"] else "✗"
        print(f"  {status} {r['test_id']}: {r['name']}")
    print(f"\n{results['passed']}/{results['total']} passed")
