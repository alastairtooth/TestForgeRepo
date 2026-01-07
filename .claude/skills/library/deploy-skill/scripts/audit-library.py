#!/usr/bin/env python3
"""
Full Library Audit

Runs all library quality checks and produces a comprehensive report.

Usage:
    python3 audit-library.py
    python3 audit-library.py --fix  # Attempt automatic fixes
"""

import csv
import json
import sys
from pathlib import Path

LIBRARY_ROOT = Path("library/engrams")
INDEX_PATH = LIBRARY_ROOT / "index.csv"


class LibraryAuditor:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.info = []

    def audit_all(self) -> bool:
        """Run all audits."""
        self.check_index_exists()
        self.check_folder_structure()
        self.check_slug_consistency()
        self.check_headshots()
        self.check_index_sync()
        self.check_permissions()

        return len(self.errors) == 0

    def check_index_exists(self):
        """Verify index.csv exists."""
        if not INDEX_PATH.exists():
            self.errors.append("index.csv not found")
        else:
            self.info.append(f"index.csv found at {INDEX_PATH}")

    def check_folder_structure(self):
        """Verify expected folder structure."""
        expected = [
            LIBRARY_ROOT / "real",
            LIBRARY_ROOT / "fictional"
        ]

        for folder in expected:
            if not folder.exists():
                self.warnings.append(f"Expected folder missing: {folder}")
            else:
                count = len(list(folder.iterdir()))
                self.info.append(f"{folder.name}/: {count} engram folders")

    def check_slug_consistency(self):
        """Check that slug field matches folder and file names."""
        for classification in ["real", "fictional"]:
            folder = LIBRARY_ROOT / classification
            if not folder.exists():
                continue

            for engram_folder in folder.iterdir():
                if not engram_folder.is_dir():
                    continue

                engram_files = list(engram_folder.glob("*.engram"))
                if not engram_files:
                    self.warnings.append(f"No .engram file in {engram_folder}")
                    continue

                for engram_file in engram_files:
                    try:
                        with open(engram_file) as f:
                            data = json.load(f)
                            slug = data.get("slug", "")

                            folder_name = engram_folder.name
                            file_name = engram_file.stem

                            if slug != folder_name:
                                self.errors.append(
                                    f"Slug mismatch: {engram_file}\n"
                                    f"  slug='{slug}' vs folder='{folder_name}'"
                                )
                            if slug != file_name:
                                self.errors.append(
                                    f"Slug mismatch: {engram_file}\n"
                                    f"  slug='{slug}' vs filename='{file_name}'"
                                )
                    except json.JSONDecodeError:
                        self.errors.append(f"Invalid JSON: {engram_file}")

    def check_headshots(self):
        """Check headshot presence and naming."""
        missing = []
        misnamed = []

        for classification in ["real", "fictional"]:
            folder = LIBRARY_ROOT / classification
            if not folder.exists():
                continue

            for engram_folder in folder.iterdir():
                if not engram_folder.is_dir():
                    continue

                slug = engram_folder.name
                expected_headshot = engram_folder / f"{slug}-headshot.png"

                # Check for any headshot
                headshots = list(engram_folder.glob("*-headshot*.png"))

                if not headshots:
                    missing.append(slug)
                elif not expected_headshot.exists():
                    misnamed.append({
                        "slug": slug,
                        "found": [h.name for h in headshots]
                    })

        if missing:
            self.warnings.append(f"Missing headshots ({len(missing)}): {', '.join(missing[:5])}...")

        for m in misnamed:
            self.warnings.append(
                f"Headshot naming issue: {m['slug']}\n"
                f"  Expected: {m['slug']}-headshot.png\n"
                f"  Found: {', '.join(m['found'])}"
            )

    def check_index_sync(self):
        """Check that index matches actual files."""
        if not INDEX_PATH.exists():
            return

        # Load index slugs
        index_slugs = set()
        with open(INDEX_PATH) as f:
            reader = csv.DictReader(f)
            for row in reader:
                index_slugs.add(row.get("slug"))

        # Find actual folder slugs
        actual_slugs = set()
        for classification in ["real", "fictional"]:
            folder = LIBRARY_ROOT / classification
            if folder.exists():
                for engram_folder in folder.iterdir():
                    if engram_folder.is_dir() and not engram_folder.name.startswith("."):
                        actual_slugs.add(engram_folder.name)

        # Check for mismatches
        in_index_not_folder = index_slugs - actual_slugs
        in_folder_not_index = actual_slugs - index_slugs

        if in_index_not_folder:
            self.errors.append(
                f"In index but no folder: {', '.join(list(in_index_not_folder)[:5])}"
            )

        if in_folder_not_index:
            self.warnings.append(
                f"Folder exists but not in index: {', '.join(list(in_folder_not_index)[:5])}"
            )

        self.info.append(f"Index entries: {len(index_slugs)}, Actual folders: {len(actual_slugs)}")

    def check_permissions(self):
        """Check file permissions are web-accessible."""
        permission_issues = []

        for classification in ["real", "fictional"]:
            folder = LIBRARY_ROOT / classification
            if not folder.exists():
                continue

            for engram_folder in folder.iterdir():
                if not engram_folder.is_dir():
                    continue

                for f in engram_folder.iterdir():
                    if f.is_file():
                        mode = f.stat().st_mode & 0o777
                        if mode & 0o044 != 0o044:  # Not world-readable
                            permission_issues.append(str(f))

        if permission_issues:
            self.warnings.append(
                f"Permission issues ({len(permission_issues)} files not world-readable)"
            )

    def report(self):
        """Print audit report."""
        print(f"\n{'='*60}")
        print("Library Audit Report")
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

        if self.info:
            print("INFO:")
            for i in self.info:
                print(f"  ✓ {i}")
            print()

        status = "PASS" if not self.errors else "FAIL"
        print(f"Status: {status}")
        print(f"  {len(self.errors)} errors, {len(self.warnings)} warnings")


def main():
    auditor = LibraryAuditor()
    passed = auditor.audit_all()
    auditor.report()
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
