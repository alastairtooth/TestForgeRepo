"""
Test Assertions for Foundry Tests

Provides helper functions for common test assertions with clear error messages.
"""

import re
import json
import subprocess
from pathlib import Path
from typing import Any, Optional
from dataclasses import dataclass, field


# Project paths
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
SKILLS_DIR = PROJECT_ROOT / ".claude" / "skills"
COMMANDS_DIR = PROJECT_ROOT / ".claude" / "commands"


@dataclass
class TestResult:
    """Result of a single test."""
    test_id: str
    name: str
    passed: bool
    message: str = ""
    details: dict = field(default_factory=dict)


class TestAssertions:
    """Helper class for test assertions with detailed error messages."""

    def __init__(self, suite_name: str):
        self.suite_name = suite_name
        self.results: list[TestResult] = []
        self.current_test: Optional[str] = None

    def start_test(self, test_id: str, name: str) -> None:
        """Mark the start of a test."""
        self.current_test = test_id

    def record_pass(self, test_id: str, name: str, message: str = "") -> TestResult:
        """Record a passing test."""
        result = TestResult(
            test_id=test_id,
            name=name,
            passed=True,
            message=message or "Test passed"
        )
        self.results.append(result)
        return result

    def record_fail(
        self, test_id: str, name: str, message: str, details: dict = None
    ) -> TestResult:
        """Record a failing test."""
        result = TestResult(
            test_id=test_id,
            name=name,
            passed=False,
            message=message,
            details=details or {}
        )
        self.results.append(result)
        return result

    def get_summary(self) -> dict:
        """Get summary of all test results."""
        passed = sum(1 for r in self.results if r.passed)
        failed = sum(1 for r in self.results if not r.passed)
        return {
            "suite": self.suite_name,
            "total": len(self.results),
            "passed": passed,
            "failed": failed,
            "results": [
                {
                    "test_id": r.test_id,
                    "name": r.name,
                    "passed": r.passed,
                    "message": r.message,
                }
                for r in self.results
            ],
        }

    # File system assertions

    def assert_file_exists(self, path: Path, test_id: str, name: str) -> bool:
        """Assert a file exists."""
        if path.exists():
            self.record_pass(test_id, name, f"File exists: {path}")
            return True
        else:
            self.record_fail(test_id, name, f"File not found: {path}")
            return False

    def assert_dir_exists(self, path: Path, test_id: str, name: str) -> bool:
        """Assert a directory exists."""
        if path.is_dir():
            self.record_pass(test_id, name, f"Directory exists: {path}")
            return True
        else:
            self.record_fail(test_id, name, f"Directory not found: {path}")
            return False

    def assert_file_not_exists(self, path: Path, test_id: str, name: str) -> bool:
        """Assert a file does NOT exist."""
        if not path.exists():
            self.record_pass(test_id, name, f"File correctly absent: {path}")
            return True
        else:
            self.record_fail(test_id, name, f"File should not exist: {path}")
            return False

    # Content assertions

    def assert_file_contains(
        self, path: Path, pattern: str, test_id: str, name: str
    ) -> bool:
        """Assert a file contains a pattern (regex)."""
        if not path.exists():
            self.record_fail(test_id, name, f"File not found: {path}")
            return False

        content = path.read_text()
        if re.search(pattern, content, re.MULTILINE):
            self.record_pass(test_id, name, f"Pattern found in {path.name}")
            return True
        else:
            self.record_fail(
                test_id, name,
                f"Pattern not found in {path.name}",
                {"pattern": pattern}
            )
            return False

    def assert_valid_json(self, path: Path, test_id: str, name: str) -> Optional[dict]:
        """Assert a file is valid JSON and return parsed content."""
        if not path.exists():
            self.record_fail(test_id, name, f"File not found: {path}")
            return None

        try:
            data = json.loads(path.read_text())
            self.record_pass(test_id, name, f"Valid JSON: {path.name}")
            return data
        except json.JSONDecodeError as e:
            self.record_fail(
                test_id, name,
                f"Invalid JSON in {path.name}: {e}",
                {"error": str(e)}
            )
            return None

    def assert_invalid_json(self, path: Path, test_id: str, name: str) -> bool:
        """Assert a file is NOT valid JSON (for error handling tests)."""
        if not path.exists():
            self.record_fail(test_id, name, f"File not found: {path}")
            return False

        try:
            json.loads(path.read_text())
            self.record_fail(test_id, name, f"Expected invalid JSON but got valid: {path}")
            return False
        except json.JSONDecodeError:
            self.record_pass(test_id, name, f"Correctly detected invalid JSON: {path.name}")
            return True

    # Line count assertions

    def assert_line_count_under(
        self, path: Path, max_lines: int, test_id: str, name: str
    ) -> bool:
        """Assert a file has fewer than max_lines lines."""
        if not path.exists():
            self.record_fail(test_id, name, f"File not found: {path}")
            return False

        lines = len(path.read_text().splitlines())
        if lines <= max_lines:
            self.record_pass(test_id, name, f"{path.name}: {lines} lines (max {max_lines})")
            return True
        else:
            self.record_fail(
                test_id, name,
                f"{path.name}: {lines} lines exceeds max {max_lines}",
                {"lines": lines, "max": max_lines}
            )
            return False

    # Skill-specific assertions

    def assert_skill_frontmatter(
        self, skill_path: Path, test_id: str, name: str
    ) -> bool:
        """Assert a skill has valid YAML frontmatter with name and description."""
        skill_md = skill_path / "SKILL.md"
        if not skill_md.exists():
            self.record_fail(test_id, name, f"SKILL.md not found: {skill_path}")
            return False

        content = skill_md.read_text()

        # Check for frontmatter
        if not content.startswith("---"):
            self.record_fail(test_id, name, f"No frontmatter in {skill_path.name}")
            return False

        # Extract frontmatter
        parts = content.split("---", 2)
        if len(parts) < 3:
            self.record_fail(test_id, name, f"Invalid frontmatter format in {skill_path.name}")
            return False

        frontmatter = parts[1]

        # Check for required fields
        has_name = re.search(r"^name:\s*\S+", frontmatter, re.MULTILINE)
        has_desc = re.search(r"^description:\s*\S+", frontmatter, re.MULTILINE)

        if has_name and has_desc:
            self.record_pass(test_id, name, f"Valid frontmatter in {skill_path.name}")
            return True
        else:
            missing = []
            if not has_name:
                missing.append("name")
            if not has_desc:
                missing.append("description")
            self.record_fail(
                test_id, name,
                f"Missing frontmatter fields in {skill_path.name}: {', '.join(missing)}",
                {"missing": missing}
            )
            return False

    def assert_has_when_to_use(self, skill_path: Path, test_id: str, name: str) -> bool:
        """Assert a skill has a 'When to Use' section."""
        skill_md = skill_path / "SKILL.md"
        if not skill_md.exists():
            self.record_fail(test_id, name, f"SKILL.md not found: {skill_path}")
            return False

        content = skill_md.read_text()
        if "## When to Use" in content:
            self.record_pass(test_id, name, f"'When to Use' found in {skill_path.name}")
            return True
        else:
            self.record_fail(test_id, name, f"No 'When to Use' section in {skill_path.name}")
            return False

    # Script execution

    def run_script(
        self, script_path: Path, args: list[str] = None, test_id: str = "", name: str = ""
    ) -> tuple[int, str, str]:
        """
        Run a Python script and capture output.

        Returns:
            (exit_code, stdout, stderr)
        """
        cmd = ["python3", str(script_path)] + (args or [])

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60,
                cwd=PROJECT_ROOT
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return -1, "", "Script timed out"
        except Exception as e:
            return -1, "", str(e)

    def assert_script_succeeds(
        self, script_path: Path, args: list[str], test_id: str, name: str
    ) -> tuple[bool, str]:
        """Assert a script runs successfully (exit code 0)."""
        code, stdout, stderr = self.run_script(script_path, args, test_id, name)

        if code == 0:
            self.record_pass(test_id, name, f"Script succeeded: {script_path.name}")
            return True, stdout
        else:
            self.record_fail(
                test_id, name,
                f"Script failed with exit code {code}: {script_path.name}",
                {"stdout": stdout, "stderr": stderr}
            )
            return False, stderr

    def assert_script_fails(
        self, script_path: Path, args: list[str], test_id: str, name: str
    ) -> tuple[bool, str]:
        """Assert a script fails (non-zero exit code)."""
        code, stdout, stderr = self.run_script(script_path, args, test_id, name)

        if code != 0:
            self.record_pass(test_id, name, f"Script correctly failed: {script_path.name}")
            return True, stderr
        else:
            self.record_fail(
                test_id, name,
                f"Script should have failed but succeeded: {script_path.name}",
                {"stdout": stdout}
            )
            return False, stdout
