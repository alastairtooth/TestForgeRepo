#!/usr/bin/env python3
"""
Update index.csv with MBTI and EL rating columns.

Reads from:
- Engram files for el_rating
- Psychometrics JSON files for MBTI type

Usage:
    python3 scripts/update_index_ratings.py
    python3 scripts/update_index_ratings.py --dry-run
"""

import argparse
import csv
import json
from pathlib import Path

LIBRARY_PATH = Path(__file__).parent.parent / "library" / "engrams"
INDEX_PATH = LIBRARY_PATH / "index.csv"


def get_engram_data(slug: str) -> dict:
    """Get el_rating from engram file."""
    for classification in ["fictional", "real"]:
        engram_path = LIBRARY_PATH / classification / slug / f"{slug}.engram"
        if engram_path.exists():
            with open(engram_path) as f:
                data = json.load(f)
            # el_rating is nested under validation
            validation = data.get("validation", {})
            return {
                "el_rating": validation.get("el_rating", ""),
                "el_display": validation.get("el_display", ""),
            }
    return {"el_rating": "", "el_display": ""}


def get_psychometrics_data(slug: str) -> dict:
    """Get MBTI type from psychometrics file."""
    for classification in ["fictional", "real"]:
        psych_path = LIBRARY_PATH / classification / slug / f"{slug}-psychometrics.json"
        if psych_path.exists():
            with open(psych_path) as f:
                data = json.load(f)
            tests = data.get("tests", {})
            mbti = tests.get("mbti", {})
            return {
                "mbti": mbti.get("type", ""),
                "mbti_name": mbti.get("type_name", ""),
            }
    return {"mbti": "", "mbti_name": ""}


def main():
    parser = argparse.ArgumentParser(description="Update index.csv with MBTI and EL ratings")
    parser.add_argument("--dry-run", action="store_true", help="Show changes without writing")
    args = parser.parse_args()

    # Read existing index
    with open(INDEX_PATH, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = reader.fieldnames

    # Add new columns if not present
    new_fields = []
    if "mbti" not in fieldnames:
        new_fields.append("mbti")
    if "el_rating" not in fieldnames:
        new_fields.append("el_rating")

    # Insert new fields before 'skills' (last column)
    if new_fields:
        skills_idx = fieldnames.index("skills")
        for i, field in enumerate(new_fields):
            fieldnames.insert(skills_idx + i, field)

    # Update each row
    updated = 0
    for row in rows:
        slug = row["slug"]

        # Get data
        engram_data = get_engram_data(slug)
        psych_data = get_psychometrics_data(slug)

        # Update row
        old_mbti = row.get("mbti", "")
        old_el = row.get("el_rating", "")

        row["mbti"] = psych_data["mbti"]
        row["el_rating"] = engram_data["el_rating"]

        if row["mbti"] != old_mbti or row["el_rating"] != old_el:
            updated += 1
            if args.dry_run:
                print(f"{slug}: mbti={row['mbti']}, el_rating={row['el_rating']}")

    print(f"\nTotal rows: {len(rows)}")
    print(f"Updated: {updated}")

    if args.dry_run:
        print("\n[DRY RUN] No changes written")
    else:
        # Write updated index
        with open(INDEX_PATH, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print(f"Wrote: {INDEX_PATH}")


if __name__ == "__main__":
    main()
