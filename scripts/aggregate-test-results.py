#!/usr/bin/env python3
"""
Test Result Aggregation

Aggregate test results across multiple engrams, runs, and models.
Generates summary reports for trend analysis and comparison.

Usage:
    python3 aggregate-test-results.py              # Summary of all results
    python3 aggregate-test-results.py --engram X   # Filter by engram
    python3 aggregate-test-results.py --model X    # Filter by model
    python3 aggregate-test-results.py --json       # Export as JSON
    python3 aggregate-test-results.py --compare    # Model comparison matrix
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

EVIDENCE_DIR = Path("framework/test/evidence")


def parse_test_report(report_path: Path) -> dict[str, Any] | None:
    """Parse a test-report.md file and extract metrics."""
    if not report_path.exists():
        return None

    try:
        content = report_path.read_text()
    except Exception:
        return None

    result = {
        "path": str(report_path),
        "engram": report_path.parent.parent.name,
        "run": report_path.parent.name,
        "models": [],
        "tests": [],
        "grade": None,
        "total_duration": None,
        "api_duration": None,
        "total_tokens": None,
        "estimated_cost": None,
    }

    # Extract run number
    run_match = re.search(r'run-(\d+)', result["run"])
    if run_match:
        result["run_number"] = int(run_match.group(1))

    # Parse models used (look for "Models:" section)
    models_match = re.search(r'Models?:\s*(.+?)(?:\n|$)', content)
    if models_match:
        result["models"] = [m.strip() for m in models_match.group(1).split(',')]

    # Parse tests run (look for test names)
    tests_pattern = r'(?:Tests?|Ran):\s*(.+?)(?:\n|$)'
    tests_match = re.search(tests_pattern, content)
    if tests_match:
        result["tests"] = [t.strip() for t in tests_match.group(1).split(',')]

    # Parse grade
    grade_match = re.search(r'Grade:\s*(\w+)', content)
    if grade_match:
        result["grade"] = grade_match.group(1)

    # Parse metrics
    duration_match = re.search(r'Total duration:\s*([\d.]+)\s*s', content)
    if duration_match:
        result["total_duration"] = float(duration_match.group(1))

    api_match = re.search(r'API duration:\s*([\d.]+)\s*s', content)
    if api_match:
        result["api_duration"] = float(api_match.group(1))

    tokens_match = re.search(r'Total tokens:\s*([\d,]+)', content)
    if tokens_match:
        result["total_tokens"] = int(tokens_match.group(1).replace(',', ''))

    cost_match = re.search(r'Estimated cost:\s*\$?([\d.]+)', content)
    if cost_match:
        result["estimated_cost"] = float(cost_match.group(1))

    return result


def find_all_reports() -> list[dict[str, Any]]:
    """Find and parse all test reports."""
    reports = []

    if not EVIDENCE_DIR.exists():
        return reports

    for engram_dir in EVIDENCE_DIR.iterdir():
        if not engram_dir.is_dir():
            continue

        for run_dir in engram_dir.iterdir():
            if not run_dir.is_dir() or not run_dir.name.startswith('run-'):
                continue

            report_path = run_dir / "test-report.md"
            result = parse_test_report(report_path)
            if result:
                reports.append(result)

    return reports


def aggregate_by_engram(reports: list[dict]) -> dict[str, list[dict]]:
    """Group reports by engram."""
    by_engram = defaultdict(list)
    for r in reports:
        by_engram[r["engram"]].append(r)
    return dict(by_engram)


def aggregate_by_model(reports: list[dict]) -> dict[str, list[dict]]:
    """Group reports by model."""
    by_model = defaultdict(list)
    for r in reports:
        for model in r.get("models", []):
            by_model[model].append(r)
    return dict(by_model)


def print_summary(reports: list[dict]) -> None:
    """Print overall summary statistics."""
    if not reports:
        print("No test reports found.")
        return

    print("Test Result Summary")
    print("=" * 60)
    print(f"Total reports: {len(reports)}")

    # Unique engrams and models
    engrams = {r["engram"] for r in reports}
    models = set()
    for r in reports:
        models.update(r.get("models", []))

    print(f"Unique engrams: {len(engrams)}")
    print(f"Unique models: {len(models)}")

    # Cost and token totals
    total_cost = sum(r.get("estimated_cost", 0) or 0 for r in reports)
    total_tokens = sum(r.get("total_tokens", 0) or 0 for r in reports)
    total_duration = sum(r.get("total_duration", 0) or 0 for r in reports)

    print("\nAggregate metrics:")
    print(f"  Total tokens: {total_tokens:,}")
    print(f"  Total cost: ${total_cost:.4f}")
    print(f"  Total duration: {total_duration:.1f}s ({total_duration/60:.1f}m)")

    # Grade distribution
    grades = [r.get("grade") for r in reports if r.get("grade")]
    if grades:
        grade_counts = defaultdict(int)
        for g in grades:
            grade_counts[g] += 1
        print("\nGrade distribution:")
        for grade, count in sorted(grade_counts.items()):
            print(f"  {grade}: {count}")


def print_engram_summary(reports: list[dict], engram_filter: str | None = None) -> None:
    """Print per-engram summary."""
    by_engram = aggregate_by_engram(reports)

    if engram_filter:
        by_engram = {k: v for k, v in by_engram.items() if engram_filter.lower() in k.lower()}

    if not by_engram:
        print(f"No reports found for engram filter: {engram_filter}")
        return

    print("\nPer-Engram Summary")
    print("-" * 60)

    for engram, runs in sorted(by_engram.items()):
        latest = max(runs, key=lambda x: x.get("run_number", 0))
        total_cost = sum(r.get("estimated_cost", 0) or 0 for r in runs)

        print(f"\n{engram}:")
        print(f"  Runs: {len(runs)}")
        print(f"  Latest: {latest.get('run')} (grade: {latest.get('grade', 'N/A')})")
        print(f"  Models tested: {', '.join({m for r in runs for m in r.get('models', [])})}")
        print(f"  Total cost: ${total_cost:.4f}")


def print_model_comparison(reports: list[dict]) -> None:
    """Print model comparison matrix."""
    by_model = aggregate_by_model(reports)

    if not by_model:
        print("No model data available for comparison.")
        return

    print("\nModel Comparison")
    print("-" * 60)

    for model, runs in sorted(by_model.items()):
        total_cost = sum(r.get("estimated_cost", 0) or 0 for r in runs)
        total_tokens = sum(r.get("total_tokens", 0) or 0 for r in runs)
        avg_duration = sum(r.get("total_duration", 0) or 0 for r in runs) / len(runs)

        grades = [r.get("grade") for r in runs if r.get("grade")]
        grade_summary = ", ".join(f"{g}" for g in set(grades)) if grades else "N/A"

        print(f"\n{model}:")
        print(f"  Test runs: {len(runs)}")
        print(f"  Grades: {grade_summary}")
        print(f"  Total tokens: {total_tokens:,}")
        print(f"  Total cost: ${total_cost:.4f}")
        print(f"  Avg duration: {avg_duration:.1f}s")


def export_json(reports: list[dict], output_path: Path | None = None) -> None:
    """Export reports to JSON."""
    output = {
        "generated_at": datetime.now().isoformat(),
        "total_reports": len(reports),
        "reports": reports,
        "by_engram": aggregate_by_engram(reports),
        "by_model": aggregate_by_model(reports),
    }

    if output_path:
        with open(output_path, 'w') as f:
            json.dump(output, f, indent=2, default=str, ensure_ascii=False)
        print(f"Exported to {output_path}")
    else:
        print(json.dumps(output, indent=2, default=str, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description="Aggregate test results")
    parser.add_argument("--engram", type=str, help="Filter by engram name/slug")
    parser.add_argument("--model", type=str, help="Filter by model")
    parser.add_argument("--json", action="store_true", help="Export as JSON")
    parser.add_argument("--output", type=str, help="JSON output file path")
    parser.add_argument("--compare", action="store_true", help="Show model comparison")
    args = parser.parse_args()

    reports = find_all_reports()

    # Apply filters
    if args.engram:
        reports = [r for r in reports if args.engram.lower() in r["engram"].lower()]

    if args.model:
        reports = [r for r in reports if any(args.model.lower() in m.lower() for m in r.get("models", []))]

    if args.json:
        output_path = Path(args.output) if args.output else None
        export_json(reports, output_path)
    elif args.compare:
        print_model_comparison(reports)
    else:
        print_summary(reports)
        print_engram_summary(reports, args.engram)


if __name__ == "__main__":
    main()
