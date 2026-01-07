#!/usr/bin/env python3
"""
Library Health Check

Validates all engrams against schema and checks for data quality issues.

Output format is defined in templates/library-health-template.md
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from difflib import get_close_matches
from pathlib import Path
from typing import Any

# Paths
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.parent
LIBRARY_PATH = PROJECT_ROOT / "library" / "engrams"
SCHEMA_PATH = PROJECT_ROOT / "framework" / "system" / "engram-schema.md"
INDEX_PATH = LIBRARY_PATH / "index.csv"
TEMPLATE_DIR = Path(__file__).parent.parent / "templates"

# Add scripts/lib to path for template import
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
try:
    from lib.template import TemplateRenderer
    TEMPLATE_AVAILABLE = True
except ImportError:
    TEMPLATE_AVAILABLE = False

# Required fields per schema V2.2.2
REQUIRED_TOP_LEVEL = [
    "schema_version", "id", "slug", "short_role", "opening_statement",
    "identity_and_background", "cognitive_and_decision_style", "knowledge_topology",
    "personality_and_traits", "motivational_profile", "affective_and_emotional_style",
    "behavioural_framework", "behavioural_profile", "personal_background_and_emotional_history",
    "mission_and_principles", "functional_modes", "operational_rulesets", "ethical_alignment"
]

REQUIRED_IDENTITY = [
    "name", "age", "nationality", "residence", "pronouns", "role",
    "appearance", "trajectory", "formative_anchor", "anchor_context",
    "guiding_principle", "mission", "expertise_boundaries",
    "cultural_context_narrative", "developmental_timeline"
]

# Nationality patterns that are too descriptive
NATIONALITY_PATTERNS = [
    (r"(\w+)\s*\((\w+)\)", r"\1"),  # "American (Bostonian)" -> "American"
    (r"(\w+)-(\w+)", None),  # "British-Nigerian" -> flag for review
]

# Known correct organisation names for typo detection
KNOWN_ORGANISATIONS = [
    "Amnesty International",
    "Engram Labs",
    "Dragons Den",
    "Starfleet",
    "Inchcape",
    "BBC",
    "NHS",
    "Google",
    "Microsoft",
    "Amazon",
    "Meta",
    "Apple",
]


class LibraryChecker:
    """Check library engrams for issues."""

    def __init__(self):
        self.issues: dict[str, list[dict]] = {
            "schema": [],
            "headshots": [],
            "nationality": [],
            "organisation": [],
            "index": [],
        }
        self.engrams: list[dict] = []
        self.index_entries: dict[str, dict] = {}

    def load_index(self) -> None:
        """Load the current index.csv."""
        if INDEX_PATH.exists():
            with open(INDEX_PATH) as f:
                reader = csv.DictReader(f)
                for row in reader:
                    self.index_entries[row["slug"]] = row

    def load_engrams(self) -> None:
        """Load all engram files."""
        for classification in ["real", "fictional"]:
            engram_dir = LIBRARY_PATH / classification
            if not engram_dir.exists():
                continue

            for slug_dir in engram_dir.iterdir():
                if not slug_dir.is_dir():
                    continue

                engram_file = slug_dir / f"{slug_dir.name}.engram"
                if not engram_file.exists():
                    continue

                try:
                    with open(engram_file) as f:
                        data = json.load(f)
                    data["_path"] = str(engram_file)
                    data["_slug_dir"] = slug_dir.name
                    data["_classification"] = classification
                    self.engrams.append(data)
                except json.JSONDecodeError as e:
                    self.issues["schema"].append({
                        "slug": slug_dir.name,
                        "issue": f"Invalid JSON: {e}",
                        "severity": "high",
                        "fixable": False,
                    })

    def check_schema(self, engram: dict) -> None:
        """Check engram against schema requirements."""
        slug = engram.get("slug", engram.get("_slug_dir", "unknown"))
        identity = engram.get("identity_and_background", {})

        # Check required top-level fields
        for field in REQUIRED_TOP_LEVEL:
            if field not in engram:
                self.issues["schema"].append({
                    "slug": slug,
                    "issue": f"Missing required field: {field}",
                    "severity": "high",
                    "fixable": False,
                })

        # Check required identity fields
        for field in REQUIRED_IDENTITY:
            if field not in identity:
                self.issues["schema"].append({
                    "slug": slug,
                    "issue": f"Missing identity_and_background.{field}",
                    "severity": "high" if field == "pronouns" else "medium",
                    "fixable": False,
                })

        # Check for pronouns in wrong location
        if "pronouns" in engram and "pronouns" not in identity:
            self.issues["schema"].append({
                "slug": slug,
                "issue": "pronouns at top-level (should be in identity_and_background)",
                "severity": "medium",
                "fixable": True,
                "fix_type": "move_pronouns",
            })

        # Check schema version
        version = engram.get("schema_version", "")
        if version and not version.startswith("2."):
            self.issues["schema"].append({
                "slug": slug,
                "issue": f"Old schema version: {version}",
                "severity": "low",
                "fixable": False,
            })

    def check_headshot(self, engram: dict) -> None:
        """Check if headshot exists."""
        slug = engram.get("slug", engram.get("_slug_dir", "unknown"))
        classification = engram.get("_classification", "fictional")
        slug_dir = LIBRARY_PATH / classification / slug

        headshot_exists = False
        for ext in ["png", "jpg", "jpeg"]:
            if (slug_dir / f"{slug}-headshot.{ext}").exists():
                headshot_exists = True
                break

        if not headshot_exists:
            self.issues["headshots"].append({
                "slug": slug,
                "issue": "Missing headshot",
                "severity": "medium",
                "fixable": False,  # Requires generation
            })

    def check_nationality(self, engram: dict) -> None:
        """Check for overly descriptive nationality."""
        slug = engram.get("slug", engram.get("_slug_dir", "unknown"))
        identity = engram.get("identity_and_background", {})
        nationality = identity.get("nationality", "")

        if not nationality:
            return

        # Check for parenthetical additions
        if re.search(r"\(.*\)", nationality):
            self.issues["nationality"].append({
                "slug": slug,
                "issue": f"Overly descriptive: '{nationality}'",
                "suggestion": re.sub(r"\s*\(.*\)", "", nationality),
                "severity": "low",
                "fixable": True,
                "fix_type": "simplify_nationality",
            })

        # Check for hyphenated nationalities
        elif "-" in nationality and nationality not in ["British-Irish"]:  # Allow some
            self.issues["nationality"].append({
                "slug": slug,
                "issue": f"Hyphenated nationality: '{nationality}'",
                "suggestion": nationality.split("-")[0],
                "severity": "low",
                "fixable": True,
                "fix_type": "simplify_nationality",
            })

    def check_organisation(self, engram: dict) -> None:
        """Check for organisation typos or variations."""
        slug = engram.get("slug", engram.get("_slug_dir", "unknown"))
        identity = engram.get("identity_and_background", {})
        org = identity.get("organisation", "")

        if not org:
            return

        # Check for close matches to known organisations (potential typos)
        matches = get_close_matches(org, KNOWN_ORGANISATIONS, n=1, cutoff=0.8)
        if matches and matches[0] != org:
            self.issues["organisation"].append({
                "slug": slug,
                "issue": f"Possible typo: '{org}'",
                "suggestion": matches[0],
                "severity": "low",
                "fixable": True,
                "fix_type": "fix_organisation",
            })

    def check_index_sync(self) -> None:
        """Check if index.csv is in sync with engram files."""
        engram_slugs = {e.get("slug", e.get("_slug_dir")) for e in self.engrams}
        index_slugs = set(self.index_entries.keys())

        # Engrams not in index
        for slug in engram_slugs - index_slugs:
            self.issues["index"].append({
                "slug": slug,
                "issue": "Engram not in index.csv",
                "severity": "medium",
                "fixable": True,
                "fix_type": "regenerate_index",
            })

        # Index entries without engram files
        for slug in index_slugs - engram_slugs:
            self.issues["index"].append({
                "slug": slug,
                "issue": "Index entry has no engram file",
                "severity": "medium",
                "fixable": True,
                "fix_type": "remove_from_index",
            })

    def run_all_checks(self) -> None:
        """Run all checks."""
        self.load_index()
        self.load_engrams()

        for engram in self.engrams:
            self.check_schema(engram)
            self.check_headshot(engram)
            self.check_nationality(engram)
            self.check_organisation(engram)

        self.check_index_sync()

    def get_summary(self) -> dict[str, Any]:
        """Get summary of all issues."""
        total_issues = sum(len(issues) for issues in self.issues.values())
        fixable = sum(
            1 for issues in self.issues.values()
            for issue in issues if issue.get("fixable")
        )

        return {
            "total_engrams": len(self.engrams),
            "total_issues": total_issues,
            "fixable": fixable,
            "by_category": {k: len(v) for k, v in self.issues.items()},
        }

    def format_report(self, category: str | None = None) -> str:
        """Format report as text, using template if available."""
        summary = self.get_summary()
        categories = [category] if category else list(self.issues.keys())

        lines = [
            "",
            "=" * 60,
            "LIBRARY HEALTH CHECK",
            "=" * 60,
        ]

        for cat in categories:
            issues = self.issues.get(cat, [])
            if not issues:
                continue

            lines.append(f"\n{cat.upper()} ISSUES ({len(issues)})")
            lines.append("-" * 40)

            for issue in issues:
                severity_icon = {"high": "❌", "medium": "⚠️", "low": "ℹ️"}.get(
                    issue.get("severity", "low"), "•"
                )
                fixable = " [auto-fixable]" if issue.get("fixable") else ""
                lines.append(f"  {severity_icon} {issue['slug']}: {issue['issue']}{fixable}")

                if "suggestion" in issue:
                    lines.append(f"      → Suggestion: {issue['suggestion']}")

        # Summary section
        lines.extend([
            "",
            "=" * 60,
            "SUMMARY",
            "=" * 60,
            f"Total engrams: {summary['total_engrams']}",
            f"Total issues: {summary['total_issues']}",
            f"Auto-fixable: {summary['fixable']}",
        ])

        if summary["total_issues"] == 0:
            lines.append("\n✅ All checks passed!")

        return "\n".join(lines)

    def format_markdown(self, category: str | None = None) -> str:
        """Format report as markdown using template."""
        summary = self.get_summary()
        [category] if category else list(self.issues.keys())

        # Build context for template
        from datetime import datetime
        context = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "total_engrams": summary["total_engrams"],
            "total_issues": summary["total_issues"],
            "auto_fixable_count": summary["fixable"],
            "schema_issues_count": len(self.issues.get("schema", [])),
            "missing_headshots_count": len(self.issues.get("headshots", [])),
            "nationality_issues_count": len(self.issues.get("nationality", [])),
            "org_variations_count": len(self.issues.get("organisation", [])),
            "index_issues_count": len(self.issues.get("index", [])),
        }

        if TEMPLATE_AVAILABLE:
            try:
                renderer = TemplateRenderer(base_path=TEMPLATE_DIR)
                return renderer.render("library-health-template.md", context)
            except Exception:
                pass

        # Fallback to simple format
        return self.format_report(category)

    def print_report(self, category: str | None = None) -> None:
        """Print human-readable report."""
        print(self.format_report(category))

    def to_json(self) -> str:
        """Return issues as JSON."""
        return json.dumps({
            "summary": self.get_summary(),
            "issues": self.issues,
        }, indent=2)


def main():
    parser = argparse.ArgumentParser(description="Check library engrams for issues")
    parser.add_argument("--category", choices=["schema", "headshots", "nationality", "organisation", "index"],
                        help="Check only this category")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--full", action="store_true", help="Show full report")

    args = parser.parse_args()

    checker = LibraryChecker()
    checker.run_all_checks()

    if args.json:
        print(checker.to_json())
    else:
        checker.print_report(category=args.category)


if __name__ == "__main__":
    main()
