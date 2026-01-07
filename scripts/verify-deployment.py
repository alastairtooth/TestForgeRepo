#!/usr/bin/env python3
"""Deployment Verification Checklist.

Verifies that an engram has been fully deployed with all required files.
Run after foundry pipeline completion to ensure nothing was missed.
"""

import argparse
import json
import sys
from pathlib import Path


def check_mark(passed: bool) -> str:
    return "✓" if passed else "✗"


def verify_deployment(slug: str) -> dict:
    """Verify all deployment artifacts exist for an engram."""

    project_root = Path(__file__).parent.parent
    results = {
        "slug": slug,
        "checks": [],
        "passed": 0,
        "failed": 0,
        "warnings": 0
    }

    # Determine classification by checking both folders
    fictional_path = project_root / "library/engrams/fictional" / slug
    real_path = project_root / "library/engrams/real" / slug

    if fictional_path.exists():
        library_folder = fictional_path
        classification = "FICTIONAL"
    elif real_path.exists():
        library_folder = real_path
        classification = "REAL"
    else:
        results["checks"].append({
            "name": "Library folder exists",
            "passed": False,
            "message": "Not found in fictional/ or real/"
        })
        results["failed"] += 1
        return results

    results["classification"] = classification
    results["library_path"] = str(library_folder)

    # === LIBRARY CHECKS ===

    # 1. Engram file
    engram_file = library_folder / f"{slug}.engram"
    passed = engram_file.exists()
    results["checks"].append({
        "name": "Engram file",
        "passed": passed,
        "path": str(engram_file) if passed else None,
        "message": "Present" if passed else "MISSING"
    })
    results["passed" if passed else "failed"] += 1

    # 2. Headshot
    headshot_file = library_folder / f"{slug}-headshot.png"
    passed = headshot_file.exists()
    results["checks"].append({
        "name": "Headshot",
        "passed": passed,
        "path": str(headshot_file) if passed else None,
        "message": "Present" if passed else "MISSING"
    })
    results["passed" if passed else "failed"] += 1

    # 3. Psychometrics JSON
    psychometrics_file = library_folder / f"{slug}-psychometrics.json"
    passed = psychometrics_file.exists()
    results["checks"].append({
        "name": "Psychometrics",
        "passed": passed,
        "path": str(psychometrics_file) if passed else None,
        "message": "Present" if passed else "MISSING"
    })
    results["passed" if passed else "failed"] += 1

    # 4. User manual
    user_manual_file = library_folder / f"{slug}-user-manual.md"
    passed = user_manual_file.exists()
    results["checks"].append({
        "name": "User manual",
        "passed": passed,
        "path": str(user_manual_file) if passed else None,
        "message": "Present" if passed else "MISSING"
    })
    results["passed" if passed else "failed"] += 1

    # 5. Index entry
    index_file = project_root / "library/engrams/index.csv"
    in_index = False
    if index_file.exists():
        content = index_file.read_text()
        in_index = slug in content
    results["checks"].append({
        "name": "Index entry",
        "passed": in_index,
        "message": "Present in index.csv" if in_index else "MISSING from index.csv"
    })
    results["passed" if in_index else "failed"] += 1

    # 6. Engram validation block
    if engram_file.exists():
        try:
            engram = json.loads(engram_file.read_text())
            has_validation = "validation" in engram
            el_rating = engram.get("validation", {}).get("el_rating", "None")
            results["checks"].append({
                "name": "Validation block",
                "passed": has_validation,
                "message": f"EL Rating: {el_rating}" if has_validation else "MISSING validation block"
            })
            results["passed" if has_validation else "failed"] += 1

            # Extract MBTI for index check
            mbti = engram.get("validation", {}).get("mbti") or "Unknown"
            results["mbti"] = mbti
            results["el_rating"] = el_rating
        except Exception as e:
            results["checks"].append({
                "name": "Validation block",
                "passed": False,
                "message": f"Error reading engram: {e}"
            })
            results["failed"] += 1

    # === FOUNDRY OUTPUT CHECKS (optional but informative) ===

    foundry_output = project_root / "foundry/output" / slug
    if foundry_output.exists():
        artifacts_folder = foundry_output / "artifacts"

        artifact_files = [
            "01-audit-log.md",
            "02-test-report.md",
            "03-portrait-prompt.md",
            "04-executive-summary.md"
        ]

        for artifact in artifact_files:
            artifact_path = artifacts_folder / artifact
            passed = artifact_path.exists()
            results["checks"].append({
                "name": f"Foundry: {artifact}",
                "passed": passed,
                "message": "Present" if passed else "MISSING"
            })
            results["passed" if passed else "failed"] += 1

        # Check input preservation
        input_folder = artifacts_folder / "input"
        has_input = input_folder.exists() and any(input_folder.iterdir()) if input_folder.exists() else False
        results["checks"].append({
            "name": "Foundry: input preserved",
            "passed": has_input,
            "message": "Source files preserved" if has_input else "No source files in artifacts/input/"
        })
        if not has_input:
            results["warnings"] += 1
        else:
            results["passed"] += 1

    return results


def print_report(results: dict):
    """Print verification report."""

    print(f"\n{'='*60}")
    print(f"  DEPLOYMENT VERIFICATION: {results['slug']}")
    print(f"{'='*60}\n")

    if "classification" in results:
        print(f"  Classification: {results['classification']}")
        print(f"  Library path: {results.get('library_path', 'N/A')}")
        if "el_rating" in results:
            print(f"  EL Rating: {results['el_rating']}")
        print()

    print("  CHECKLIST")
    print("  " + "-"*40)

    for check in results["checks"]:
        mark = check_mark(check["passed"])
        color = "\033[92m" if check["passed"] else "\033[91m"
        reset = "\033[0m"
        print(f"  {color}{mark}{reset} {check['name']}: {check['message']}")

    print()
    print("  " + "="*40)
    total = results["passed"] + results["failed"]

    if results["failed"] == 0:
        print(f"  \033[92m✓ ALL {total} CHECKS PASSED\033[0m")
    else:
        print(f"  \033[91m✗ {results['failed']}/{total} CHECKS FAILED\033[0m")

    if results["warnings"] > 0:
        print(f"  \033[93m! {results['warnings']} warnings\033[0m")

    print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description='Verify that an engram has been fully deployed with all required files.'
    )
    parser.add_argument('slug', help='The engram slug to verify')
    args = parser.parse_args()

    results = verify_deployment(args.slug)
    print_report(results)

    sys.exit(0 if results["failed"] == 0 else 1)


if __name__ == "__main__":
    main()
