#!/usr/bin/env python3
"""
Foundry Test Suite Runner

Runs all automated tests for the refactored foundry architecture.
Ensures system state is preserved and restored after tests.

Usage:
    python3 run_tests.py              # Run all tests
    python3 run_tests.py --suite 1    # Run specific suite
    python3 run_tests.py --verbose    # Verbose output
    python3 run_tests.py --skip-llm   # Skip LLM-dependent tests
"""

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

# Add lib to path
sys.path.insert(0, str(Path(__file__).parent / "lib"))

from state import StateSnapshot, force_cleanup
from tests.test_01_structure import StructureTests
from tests.test_02_commands import CommandTests
from tests.test_03_schema import SchemaTests
from tests.test_04_modes import ModeTests
from tests.test_05_artifacts import ArtifactTests
from tests.test_06_backlog import BacklogTests
from tests.test_07_index import IndexTests
from tests.test_08_routing import RoutingTests
from tests.test_09_cleanup import CleanupTests
from tests.test_10_errors import ErrorTests


# Test suites in order
SUITES = [
    ("1", "Structure", StructureTests),
    ("2", "Commands", CommandTests),
    ("3", "Schema", SchemaTests),
    ("4", "Modes", ModeTests),
    ("5", "Artifacts", ArtifactTests),
    ("6", "Backlog", BacklogTests),
    ("7", "Index", IndexTests),
    ("8", "Routing", RoutingTests),
    ("9", "Cleanup", CleanupTests),
    ("10", "Errors", ErrorTests),
]


def print_header():
    """Print test suite header."""
    print("\n" + "=" * 60)
    print("  FOUNDRY TEST SUITE")
    print("  Automated testing for the refactored foundry architecture")
    print("=" * 60 + "\n")


def print_suite_header(suite_num: str, name: str):
    """Print suite header."""
    print(f"\n--- Suite {suite_num}: {name} ---")


def print_result(test_id: str, name: str, passed: bool, verbose: bool = False, message: str = ""):
    """Print a single test result."""
    status = "✓" if passed else "✗"
    color_start = "\033[92m" if passed else "\033[91m"
    color_end = "\033[0m"

    print(f"  {color_start}{status}{color_end} {test_id}: {name}")
    if verbose and message:
        print(f"      {message}")


def run_suite(suite_class, verbose: bool = False) -> dict:
    """Run a single test suite."""
    tests = suite_class()
    return tests.run_all()


def run_all_tests(
    suites_to_run: list = None,
    verbose: bool = False,
    skip_llm: bool = False
) -> dict:
    """
    Run all test suites.

    Args:
        suites_to_run: List of suite numbers to run (default: all)
        verbose: Whether to print detailed output
        skip_llm: Whether to skip LLM-dependent tests

    Returns:
        dict with overall results
    """
    print_header()

    # State management
    snapshot = StateSnapshot()

    try:
        print("Checking system state...")
        snapshot.capture()
        print("✓ State captured\n")

    except RuntimeError as e:
        print(f"\n✗ Cannot start tests: {e}")
        print("\nRun with --force-cleanup to remove stale test files.")
        return {"error": str(e)}

    all_results = []
    total_passed = 0
    total_failed = 0
    start_time = time.time()

    try:
        for suite_num, suite_name, suite_class in SUITES:
            # Skip if not in requested suites
            if suites_to_run and suite_num not in suites_to_run:
                continue

            print_suite_header(suite_num, suite_name)

            results = run_suite(suite_class, verbose)
            all_results.append(results)

            # Print results
            for r in results["results"]:
                print_result(r["test_id"], r["name"], r["passed"], verbose, r.get("message", ""))

            # Count
            total_passed += results["passed"]
            total_failed += results["failed"]

            print(f"  {results['passed']}/{results['total']} passed")

    except Exception as e:
        print(f"\n✗ Test error: {e}")
        import traceback
        traceback.print_exc()

    finally:
        # Always cleanup
        print("\n" + "-" * 60)
        print("Cleaning up test artifacts...")
        removed = snapshot.cleanup()
        if removed:
            print(f"  Removed {len(removed)} test files")
        else:
            print("  No test files to remove")

        print("Restoring system state...")
        snapshot.restore()
        print("✓ State restored")

    # Summary
    elapsed = time.time() - start_time
    total = total_passed + total_failed

    print("\n" + "=" * 60)
    print("  RESULTS")
    print("=" * 60)
    print(f"\n  Total:  {total} tests")
    print(f"  Passed: {total_passed}")
    print(f"  Failed: {total_failed}")
    print(f"  Time:   {elapsed:.2f}s")

    if total_failed == 0:
        print("\n  ✓ ALL TESTS PASSED")
    else:
        print(f"\n  ✗ {total_failed} TESTS FAILED")

    print("\n" + "=" * 60 + "\n")

    return {
        "total": total,
        "passed": total_passed,
        "failed": total_failed,
        "time": elapsed,
        "suites": all_results,
        "timestamp": datetime.now().isoformat(),
    }


def main():
    parser = argparse.ArgumentParser(description="Foundry Test Suite Runner")
    parser.add_argument(
        "--suite", "-s",
        type=str,
        nargs="+",
        help="Run specific suite(s) by number (e.g., 1 2 3)"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose output"
    )
    parser.add_argument(
        "--skip-llm",
        action="store_true",
        help="Skip LLM-dependent tests"
    )
    parser.add_argument(
        "--report",
        type=str,
        help="Save results to JSON file"
    )
    parser.add_argument(
        "--force-cleanup",
        action="store_true",
        help="Force cleanup of stale test files before running"
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available test suites"
    )

    args = parser.parse_args()

    # List suites
    if args.list:
        print("\nAvailable test suites:")
        for num, name, _ in SUITES:
            print(f"  {num}: {name}")
        print()
        return

    # Force cleanup
    if args.force_cleanup:
        print("Forcing cleanup of stale test files...")
        removed = force_cleanup()
        if removed:
            print(f"Removed {len(removed)} files")
        else:
            print("No stale files found")
        print()

    # Run tests
    results = run_all_tests(
        suites_to_run=args.suite,
        verbose=args.verbose,
        skip_llm=args.skip_llm
    )

    # Save report
    if args.report and "error" not in results:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        with open(report_path, "w") as f:
            json.dump(results, f, indent=2)
        print(f"Report saved to: {report_path}")

    # Exit code
    if "error" in results:
        sys.exit(2)
    elif results.get("failed", 0) > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
