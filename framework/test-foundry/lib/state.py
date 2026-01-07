"""
State Management for Foundry Tests

Provides snapshot and restore functionality to ensure tests leave the system
exactly as it was found. All test files use the 'test-auto-' prefix.
"""

import os
import json
import shutil
import tempfile
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field


# Project root (framework/test-foundry/lib -> root)
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent

# Test file prefix - all test artifacts use this
TEST_PREFIX = "test-auto-"

# Paths relative to project root
FOUNDRY_INPUT = PROJECT_ROOT / "foundry" / "input"
FOUNDRY_OUTPUT = PROJECT_ROOT / "foundry" / "output"
LIBRARY_ENGRAMS = PROJECT_ROOT / "library" / "engrams"
INDEX_CSV = LIBRARY_ENGRAMS / "index.csv"


@dataclass
class StateSnapshot:
    """
    Captures and restores system state before/after tests.

    Usage:
        snapshot = StateSnapshot()
        snapshot.capture()
        try:
            run_tests()
        finally:
            snapshot.restore()
            snapshot.cleanup()
    """

    temp_dir: Optional[Path] = None
    index_backup: Optional[str] = None
    captured: bool = False

    def __post_init__(self):
        self.temp_dir = Path(tempfile.mkdtemp(prefix="foundry-test-"))

    def capture(self) -> None:
        """Capture current state of all test-relevant locations."""
        if self.captured:
            raise RuntimeError("State already captured")

        # Check for existing test-auto files (previous run not cleaned up)
        existing = self.find_test_files()
        if existing:
            raise RuntimeError(
                f"Found {len(existing)} existing test-auto-* files from previous run. "
                f"Clean up manually or run with --force-cleanup first:\n"
                + "\n".join(f"  - {f}" for f in existing[:5])
                + (f"\n  ... and {len(existing) - 5} more" if len(existing) > 5 else "")
            )

        # Backup index.csv
        if INDEX_CSV.exists():
            self.index_backup = INDEX_CSV.read_text()

        self.captured = True

    def restore(self) -> None:
        """Restore state to pre-test snapshot."""
        if not self.captured:
            return

        # Restore index.csv
        if self.index_backup is not None:
            INDEX_CSV.write_text(self.index_backup)

    def cleanup(self) -> list[Path]:
        """Remove all test-auto-* files created during tests."""
        removed = []

        # Clean foundry/input
        for subdir in ["fictional", "real"]:
            input_dir = FOUNDRY_INPUT / subdir
            if input_dir.exists():
                for item in input_dir.iterdir():
                    if item.name.startswith(TEST_PREFIX):
                        if item.is_dir():
                            shutil.rmtree(item)
                        else:
                            item.unlink()
                        removed.append(item)

        # Clean foundry/output
        if FOUNDRY_OUTPUT.exists():
            for item in FOUNDRY_OUTPUT.iterdir():
                if item.name.startswith(TEST_PREFIX):
                    if item.is_dir():
                        shutil.rmtree(item)
                    else:
                        item.unlink()
                    removed.append(item)

        # Clean library/engrams (both fictional and real)
        for subdir in ["fictional", "real"]:
            lib_dir = LIBRARY_ENGRAMS / subdir
            if lib_dir.exists():
                for item in lib_dir.iterdir():
                    if item.name.startswith(TEST_PREFIX):
                        if item.is_dir():
                            shutil.rmtree(item)
                        else:
                            item.unlink()
                        removed.append(item)

        # Clean temp directory
        if self.temp_dir and self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

        return removed

    def find_test_files(self) -> list[Path]:
        """Find all test-auto-* files in test-relevant locations."""
        found = []

        # Check foundry/input
        for subdir in ["fictional", "real"]:
            input_dir = FOUNDRY_INPUT / subdir
            if input_dir.exists():
                for item in input_dir.iterdir():
                    if item.name.startswith(TEST_PREFIX):
                        found.append(item)

        # Check foundry/output
        if FOUNDRY_OUTPUT.exists():
            for item in FOUNDRY_OUTPUT.iterdir():
                if item.name.startswith(TEST_PREFIX):
                    found.append(item)

        # Check library/engrams
        for subdir in ["fictional", "real"]:
            lib_dir = LIBRARY_ENGRAMS / subdir
            if lib_dir.exists():
                for item in lib_dir.iterdir():
                    if item.name.startswith(TEST_PREFIX):
                        found.append(item)

        return found


def force_cleanup() -> list[Path]:
    """Force cleanup of any test-auto-* files without capturing state first."""
    snapshot = StateSnapshot()
    return snapshot.cleanup()


if __name__ == "__main__":
    # CLI for manual cleanup
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--cleanup":
        removed = force_cleanup()
        if removed:
            print(f"Cleaned up {len(removed)} test files:")
            for f in removed:
                print(f"  - {f}")
        else:
            print("No test files found to clean up.")
    else:
        # Show current state
        snapshot = StateSnapshot()
        found = snapshot.find_test_files()
        if found:
            print(f"Found {len(found)} test-auto-* files:")
            for f in found:
                print(f"  - {f}")
            print("\nRun with --cleanup to remove them.")
        else:
            print("No test-auto-* files found. System is clean.")
