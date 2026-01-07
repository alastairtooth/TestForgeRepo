#!/usr/bin/env python3
"""
Artifact Quality Validator

Validates that pipeline artifacts meet quality requirements.
Checks for fabricated responses, missing sections, and format compliance.

Usage:
    python3 validate-artifacts.py <output-folder>
    python3 validate-artifacts.py foundry/output/daniel-wright-copilot-consultant/
"""

import re
import sys
from pathlib import Path


class ArtifactValidator:
    def __init__(self, output_folder: Path):
        self.folder = output_folder
        self.artifacts = output_folder / "artifacts"
        self.errors = []
        self.warnings = []

    def validate_all(self) -> bool:
        """Run all validations."""
        self.check_structure()
        self.check_test_report()
        self.check_audit_log()
        self.check_portrait_prompt()
        self.check_executive_summary()
        self.check_input_cleanup()

        return len(self.errors) == 0

    def check_structure(self):
        """Verify required files exist."""
        required = [
            "01-audit-log.md",
            "02-test-report.md",
            "03-portrait-prompt.md",
            "04-executive-summary.md"
        ]

        for f in required:
            if not (self.artifacts / f).exists():
                self.errors.append(f"Missing required artifact: {f}")

        # Check for engram file
        engram_files = list(self.folder.glob("*.engram"))
        if not engram_files:
            self.errors.append("Missing .engram file in output folder")

    def check_test_report(self):
        """Validate test report for fabrication patterns."""
        report_path = self.artifacts / "02-test-report.md"
        if not report_path.exists():
            return

        content = report_path.read_text()

        # Check for fabrication patterns
        fabrication_patterns = [
            (r'\[AUDIT:', "Contains fabricated audit tags [AUDIT:]"),
            (r'>\s*[A-Z][a-z].*\n>\s*\n>\s*\[', "Contains markdown quote formatting (fabricated)"),
            (r'Duration:\s*\d+', "Contains fabricated duration metrics"),
            (r'Confidence:\s*\d+%', "Contains fabricated confidence percentages"),
            (r'Response Time:\s*\d+', "Contains fabricated response time metrics"),
        ]

        for pattern, message in fabrication_patterns:
            if re.search(pattern, content):
                self.errors.append(f"TEST REPORT QUALITY GATE FAILED: {message}")

        # Check for verbatim responses in code blocks
        code_blocks = re.findall(r'```[\s\S]*?```', content)
        if not code_blocks:
            self.warnings.append("Test report may lack verbatim responses in code blocks")

        # Check for required sections
        required_sections = [
            "Phase 1", "Phase 2", "Phase 3", "Phase 4", "Phase 5", "Phase 6"
        ]
        for section in required_sections:
            if section not in content:
                self.warnings.append(f"Test report may be missing {section} section")

    def check_audit_log(self):
        """Validate audit log structure."""
        log_path = self.artifacts / "01-audit-log.md"
        if not log_path.exists():
            return

        content = log_path.read_text()

        # Check for phase entries
        if "Phase" not in content:
            self.warnings.append("Audit log may be missing phase entries")

        # Check for quality gates
        quality_indicators = ["PASS", "WARN", "FAIL"]
        if not any(q in content for q in quality_indicators):
            self.warnings.append("Audit log may be missing quality gate results")

    def check_portrait_prompt(self):
        """Validate portrait prompt."""
        prompt_path = self.artifacts / "03-portrait-prompt.md"
        if not prompt_path.exists():
            return

        content = prompt_path.read_text()

        # Should have substantial content
        if len(content) < 200:
            self.warnings.append("Portrait prompt seems too short")

        # Should mention ComfyUI-related terms
        comfy_terms = ["prompt", "portrait", "headshot", "lighting", "professional"]
        if not any(term in content.lower() for term in comfy_terms):
            self.warnings.append("Portrait prompt may not be ComfyUI-optimised")

    def check_executive_summary(self):
        """Validate executive summary."""
        summary_path = self.artifacts / "04-executive-summary.md"
        if not summary_path.exists():
            return

        content = summary_path.read_text()

        if len(content) < 500:
            self.warnings.append("Executive summary seems too brief")

    def check_input_cleanup(self):
        """Check that input files were moved to artifacts."""
        input_folder = self.artifacts / "input"

        if not input_folder.exists():
            self.warnings.append("artifacts/input/ folder missing - source files may not be preserved")
        elif not any(input_folder.iterdir()):
            self.warnings.append("artifacts/input/ is empty - source files may not be preserved")

    def report(self):
        """Print validation report."""
        print(f"\n{'='*60}")
        print(f"Artifact Validation: {self.folder.name}")
        print(f"{'='*60}\n")

        if self.errors:
            print("ERRORS (must fix):")
            for e in self.errors:
                print(f"  ✗ {e}")
            print()

        if self.warnings:
            print("WARNINGS (review):")
            for w in self.warnings:
                print(f"  ! {w}")
            print()

        if not self.errors and not self.warnings:
            print("✓ All validations passed")

        status = "PASS" if not self.errors else "FAIL"
        print(f"\nStatus: {status}")
        print(f"  {len(self.errors)} errors, {len(self.warnings)} warnings")


def main():
    if len(sys.argv) < 2:
        print("Usage: validate-artifacts.py <output-folder>")
        print("Example: validate-artifacts.py foundry/output/daniel-wright-copilot-consultant/")
        sys.exit(1)

    folder = Path(sys.argv[1])

    if not folder.exists():
        print(f"Error: Folder not found: {folder}")
        sys.exit(1)

    validator = ArtifactValidator(folder)
    passed = validator.validate_all()
    validator.report()

    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
