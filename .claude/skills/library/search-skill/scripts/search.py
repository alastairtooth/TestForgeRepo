#!/usr/bin/env python3
"""
Library Search - Fast engram lookup using index.csv

Usage:
    python3 search.py "query"           # Search by name or slug
    python3 search.py --list            # List all engrams
    python3 search.py --random          # Random engram
    python3 search.py --filter key=val  # Filter by column
"""

import argparse
import csv
import json
import random
import sys
from pathlib import Path


def load_index():
    """Load the engram index CSV."""
    script_dir = Path(__file__).resolve().parent
    project_root = script_dir.parents[4]  # Up from scripts/ -> search-skill/ -> library/ -> skills/ -> .claude/ -> root
    index_path = project_root / "library" / "engrams" / "index.csv"

    if not index_path.exists():
        return None, str(index_path)

    engrams = []
    with open(index_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Construct the path based on classification
            classification = row.get("classification", "FICTIONAL").upper()
            subfolder = "real" if classification == "REAL" else "fictional"
            slug = row["slug"]
            row["path"] = f"library/engrams/{subfolder}/{slug}/{slug}.engram"
            engrams.append(row)

    return engrams, str(index_path)


def search_engrams(engrams, query):
    """Search engrams by name or slug (case-insensitive, partial match)."""
    query_lower = query.lower()
    matches = []

    for engram in engrams:
        slug = engram.get("slug", "").lower()
        name = engram.get("name", "").lower()

        # Exact match on slug
        if slug == query_lower:
            return [engram]

        # Partial match on slug or name
        if query_lower in slug or query_lower in name:
            matches.append(engram)

    return matches


def filter_engrams(engrams, filters):
    """Filter engrams by column values."""
    if not filters:
        return engrams

    results = engrams
    for key, value in filters.items():
        value_lower = value.lower()
        results = [
            e for e in results
            if e.get(key, "").lower() == value_lower
        ]

    return results


def format_output(engrams, found=True, error=None):
    """Format output as JSON."""
    if error:
        return json.dumps({
            "found": False,
            "count": 0,
            "error": error
        }, indent=2)

    # Select only useful fields for output
    output_fields = [
        "slug", "name", "path", "classification", "role",
        "workplace", "residence", "nationality", "mbti", "el_rating"
    ]

    formatted = []
    for e in engrams:
        formatted.append({k: e.get(k, "") for k in output_fields})

    return json.dumps({
        "found": len(formatted) > 0,
        "count": len(formatted),
        "engrams": formatted
    }, indent=2)


def main():
    parser = argparse.ArgumentParser(description="Search the engram library")
    parser.add_argument("query", nargs="?", help="Search query (name or slug)")
    parser.add_argument("--list", action="store_true", help="List all engrams")
    parser.add_argument("--random", action="store_true", help="Pick a random engram")
    parser.add_argument("--filter", action="append", metavar="KEY=VALUE",
                        help="Filter by column (can be used multiple times)")
    parser.add_argument("--count", action="store_true", help="Only return count")

    args = parser.parse_args()

    # Load index
    engrams, index_path = load_index()
    if engrams is None:
        print(format_output([], error=f"Index not found at {index_path}"))
        sys.exit(1)

    # Parse filters
    filters = {}
    if args.filter:
        for f in args.filter:
            if "=" in f:
                key, value = f.split("=", 1)
                filters[key.strip()] = value.strip()

    # Apply filters first
    results = filter_engrams(engrams, filters)

    # Handle different modes
    if args.list:
        # List all (filtered) engrams
        pass
    elif args.random:
        # Pick random from (filtered) results
        if results:
            results = [random.choice(results)]
        else:
            print(format_output([], error="No engrams match the filter criteria"))
            sys.exit(1)
    elif args.query:
        # Search by query
        results = search_engrams(results, args.query)
        if not results:
            print(format_output([], error=f"No engram found matching '{args.query}'"))
            sys.exit(1)
    else:
        # No query and not --list or --random
        parser.print_help()
        sys.exit(1)

    # Output
    if args.count:
        print(len(results))
    else:
        print(format_output(results))


if __name__ == "__main__":
    main()
