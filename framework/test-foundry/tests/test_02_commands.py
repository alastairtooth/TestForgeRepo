"""
Suite 2: Command Validation

Tests that foundry commands are thin wrappers with correct documentation.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))

from assertions import TestAssertions


PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
COMMANDS_DIR = PROJECT_ROOT / ".claude" / "commands"

EXPECTED_COMMANDS = [
    "foundry.md",
    "foundry-backlog.md",
    "foundry-create.md",
    "foundry-regrade.md",
    "foundry-repair.md",
    "foundry-upgrade.md",
]


class CommandTests:
    """Test suite for command validation."""

    def __init__(self):
        self.assertions = TestAssertions("Command Validation")

    def run_all(self) -> dict:
        """Run all command tests."""
        self.test_2_1_all_commands_exist()
        self.test_2_2_line_counts()
        self.test_2_3_help_lists_commands()
        self.test_2_4_input_location_documented()
        return self.assertions.get_summary()

    def test_2_1_all_commands_exist(self) -> None:
        """Test 2.1: All 6 foundry commands exist."""
        missing = []

        for cmd in EXPECTED_COMMANDS:
            cmd_path = COMMANDS_DIR / cmd
            if not cmd_path.exists():
                missing.append(cmd)

        if not missing:
            self.assertions.record_pass(
                "2.1", "All foundry commands exist",
                f"All {len(EXPECTED_COMMANDS)} command files present"
            )
        else:
            self.assertions.record_fail(
                "2.1", "All foundry commands exist",
                f"Missing: {', '.join(missing)}"
            )

    def test_2_2_line_counts(self) -> None:
        """Test 2.2: Each command under 45 lines (thin wrapper)."""
        max_lines = 45
        over_limit = []

        for cmd in EXPECTED_COMMANDS:
            cmd_path = COMMANDS_DIR / cmd
            if cmd_path.exists():
                lines = len(cmd_path.read_text().splitlines())
                if lines > max_lines:
                    over_limit.append(f"{cmd}: {lines}")

        if not over_limit:
            self.assertions.record_pass(
                "2.2", "Commands are thin wrappers",
                f"All commands under {max_lines} lines"
            )
        else:
            self.assertions.record_fail(
                "2.2", "Commands are thin wrappers",
                f"Commands over {max_lines} lines: {', '.join(over_limit)}"
            )

    def test_2_3_help_lists_commands(self) -> None:
        """Test 2.3: engram-help.md lists all foundry commands."""
        help_path = COMMANDS_DIR / "engram-help.md"

        if not help_path.exists():
            self.assertions.record_fail(
                "2.3", "Help lists all commands",
                "engram-help.md not found"
            )
            return

        content = help_path.read_text()
        missing = []

        # Check for each command in help
        command_names = [
            "/foundry ",
            "/foundry-create",
            "/foundry-upgrade",
            "/foundry-regrade",
            "/foundry-repair",
            "/foundry-backlog",
        ]

        for cmd in command_names:
            if cmd not in content:
                missing.append(cmd)

        if not missing:
            self.assertions.record_pass(
                "2.3", "Help lists all commands",
                "All foundry commands documented in engram-help.md"
            )
        else:
            self.assertions.record_fail(
                "2.3", "Help lists all commands",
                f"Missing from help: {', '.join(missing)}"
            )

    def test_2_4_input_location_documented(self) -> None:
        """Test 2.4: Commands document foundry/input/ requirement."""
        missing_doc = []

        for cmd in EXPECTED_COMMANDS:
            cmd_path = COMMANDS_DIR / cmd
            if cmd_path.exists():
                content = cmd_path.read_text()
                if "foundry/input" not in content:
                    missing_doc.append(cmd)

        if not missing_doc:
            self.assertions.record_pass(
                "2.4", "Input location documented",
                "All commands reference foundry/input/"
            )
        else:
            self.assertions.record_fail(
                "2.4", "Input location documented",
                f"Missing input location docs: {', '.join(missing_doc)}"
            )


if __name__ == "__main__":
    tests = CommandTests()
    results = tests.run_all()

    print(f"\n=== Suite 2: {results['suite']} ===")
    for r in results["results"]:
        status = "✓" if r["passed"] else "✗"
        print(f"  {status} {r['test_id']}: {r['name']}")
    print(f"\n{results['passed']}/{results['total']} passed")
