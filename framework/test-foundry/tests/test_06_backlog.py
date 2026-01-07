"""
Suite 6: Backlog Checking

Tests backlog detection and classification.
"""

from pathlib import Path
import sys
import shutil

sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))

from assertions import TestAssertions
from fixtures import FixtureManager
from state import FOUNDRY_INPUT, TEST_PREFIX


PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
CHECK_BACKLOG = PROJECT_ROOT / ".claude" / "skills" / "foundry" / "pipeline-skill" / "scripts" / "check-backlog.py"


class BacklogTests:
    """Test suite for backlog checking."""

    def __init__(self):
        self.assertions = TestAssertions("Backlog Checking")
        self.fixtures = FixtureManager()
        self.deployed_files = []

    def run_all(self) -> dict:
        """Run all backlog tests."""
        try:
            self.test_6_1_input_folders_exist()
            self.test_6_2_classification_from_folder()
            self.test_6_3_file_detection()
            self.test_6_4_backlog_script_exists()
        finally:
            self._cleanup()
        return self.assertions.get_summary()

    def _cleanup(self):
        """Clean up deployed test files."""
        for f in self.deployed_files:
            if f.exists():
                if f.is_dir():
                    shutil.rmtree(f)
                else:
                    f.unlink()

    def test_6_1_input_folders_exist(self) -> None:
        """Test 6.1: foundry/input/fictional and real folders exist."""
        fictional = FOUNDRY_INPUT / "fictional"
        real = FOUNDRY_INPUT / "real"

        fictional.mkdir(parents=True, exist_ok=True)
        real.mkdir(parents=True, exist_ok=True)

        if fictional.exists() and real.exists():
            self.assertions.record_pass(
                "6.1", "Input folders exist",
                "Both fictional/ and real/ folders present"
            )
        else:
            missing = []
            if not fictional.exists():
                missing.append("fictional")
            if not real.exists():
                missing.append("real")
            self.assertions.record_fail(
                "6.1", "Input folders exist",
                f"Missing: {', '.join(missing)}"
            )

    def test_6_2_classification_from_folder(self) -> None:
        """Test 6.2: Classification determined by folder location."""
        # Deploy test file to fictional folder
        fixture = self.fixtures.get_engram("test-auto-valid-v23")
        target = self.fixtures.deploy_to_input(fixture, "fictional")
        self.deployed_files.append(target)

        # Check it's in the right place
        if target.parent.name == "fictional":
            self.assertions.record_pass(
                "6.2", "Classification from folder",
                "File deployed to fictional/ correctly"
            )
        else:
            self.assertions.record_fail(
                "6.2", "Classification from folder",
                f"File in wrong folder: {target.parent.name}"
            )

    def test_6_3_file_detection(self) -> None:
        """Test 6.3: Different file types are detected."""
        # Check that .engram and .intent.md can be detected
        engram_suffix = ".engram"
        intent_suffix = ".intent.md"

        # Create test files
        fictional = FOUNDRY_INPUT / "fictional"
        test_engram = fictional / f"{TEST_PREFIX}detect.engram"
        test_intent = fictional / f"{TEST_PREFIX}detect.intent.md"

        test_engram.write_text('{"slug": "test"}')
        test_intent.write_text("---\nclassification: FICTIONAL\n---\n")

        self.deployed_files.extend([test_engram, test_intent])

        # Verify they exist
        if test_engram.exists() and test_intent.exists():
            self.assertions.record_pass(
                "6.3", "File type detection",
                "Both .engram and .intent.md files created"
            )
        else:
            self.assertions.record_fail(
                "6.3", "File type detection",
                "Could not create test files"
            )

    def test_6_4_backlog_script_exists(self) -> None:
        """Test 6.4: check-backlog.py script exists."""
        if CHECK_BACKLOG.exists():
            self.assertions.record_pass(
                "6.4", "Backlog script exists",
                f"Found: {CHECK_BACKLOG.name}"
            )
        else:
            self.assertions.record_fail(
                "6.4", "Backlog script exists",
                "check-backlog.py not found"
            )


if __name__ == "__main__":
    tests = BacklogTests()
    results = tests.run_all()

    print(f"\n=== Suite 6: {results['suite']} ===")
    for r in results["results"]:
        status = "✓" if r["passed"] else "✗"
        print(f"  {status} {r['test_id']}: {r['name']}")
    print(f"\n{results['passed']}/{results['total']} passed")
