#!/usr/bin/env python3
"""
Foundry Backlog Checker

Scans foundry/input/ folders and reports what's ready for processing.
Detects duplicates against library index.

Usage:
    python3 check-backlog.py
    python3 check-backlog.py --check-duplicates
"""

import csv
import sys
from pathlib import Path

# Paths relative to repository root
FOUNDRY_INPUT = Path("foundry/input")
LIBRARY_INDEX = Path("library/engrams/index.csv")


def find_input_files() -> dict:
    """Find all processable files in foundry/input/."""
    results = {
        "real": [],
        "fictional": [],
        "total": 0
    }

    for classification in ["real", "fictional"]:
        folder = FOUNDRY_INPUT / classification
        if not folder.exists():
            continue

        for f in folder.iterdir():
            if f.name.startswith("."):
                continue
            if f.suffix in [".engram", ".md"] or f.name.endswith(".intent.md"):
                # Determine type
                if f.suffix == ".engram" or f.name.endswith(".engram.txt"):
                    file_type = "validation"
                elif f.name.endswith(".intent.md"):
                    file_type = "creation"
                elif f.name.endswith("-source.txt") or f.name.endswith("-source.md"):
                    file_type = "source"
                else:
                    continue

                results[classification].append({
                    "path": str(f),
                    "name": f.stem.replace(".intent", "").replace("-source", ""),
                    "type": file_type,
                    "classification": classification.upper()
                })
                results["total"] += 1

    return results


def load_library_index() -> set:
    """Load existing slugs from library index."""
    slugs = set()

    if not LIBRARY_INDEX.exists():
        return slugs

    with open(LIBRARY_INDEX) as f:
        reader = csv.DictReader(f)
        for row in reader:
            if "slug" in row:
                slugs.add(row["slug"])

    return slugs


def derive_slug(name: str) -> str:
    """Derive likely slug from filename."""
    # Remove common suffixes
    slug = name.replace(".intent", "").replace("-source", "")
    # Lowercase and keep hyphens
    slug = slug.lower()
    return slug


def check_duplicates(files: dict, library_slugs: set) -> list:
    """Check for potential duplicates in library."""
    duplicates = []

    for classification in ["real", "fictional"]:
        for f in files[classification]:
            slug = derive_slug(f["name"])
            if slug in library_slugs:
                duplicates.append({
                    "file": f["path"],
                    "slug": slug,
                    "classification": f["classification"]
                })

    return duplicates


def main():
    check_dups = "--check-duplicates" in sys.argv or "-d" in sys.argv

    print("=" * 60)
    print("Foundry Pipeline Backlog")
    print("=" * 60)
    print()

    files = find_input_files()

    if files["total"] == 0:
        print("No files in the foundry pipeline.")
        print()
        print("To add items:")
        print("  - Use /foundry to create engrams from prompts")
        print("  - Place .engram or .intent.md files in foundry/input/real/ or foundry/input/fictional/")
        sys.exit(0)

    # List files by classification
    for classification in ["real", "fictional"]:
        if files[classification]:
            print(f"{classification.upper()}:")
            for f in files[classification]:
                print(f"  [{f['type']:10}] {Path(f['path']).name}")
            print()

    print(f"Total: {files['total']} files ready for processing")
    print()

    # Check duplicates if requested
    if check_dups:
        library_slugs = load_library_index()
        duplicates = check_duplicates(files, library_slugs)

        if duplicates:
            print("DUPLICATES DETECTED:")
            for d in duplicates:
                print(f"  - {d['slug']} ({d['classification']}) already in library")
            print()
            print("Options for each duplicate:")
            print("  1. Overwrite - Replace existing engram")
            print("  2. Version - Create variant (e.g., alan-sugar-1984)")
            print("  3. Skip - Don't process this one")
        else:
            print("No duplicates found in library.")

    print()


if __name__ == "__main__":
    main()
