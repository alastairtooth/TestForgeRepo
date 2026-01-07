#!/usr/bin/env python3
"""
Library Index Checker

Check if a slug exists in the library index, find duplicates, or search for entries.

Usage:
    python3 check-index.py "[slug]"           # Check if slug exists
    python3 check-index.py --duplicates       # Find duplicate slugs in index
    python3 check-index.py --cross-class      # Find same name in real/ and fictional/
    python3 check-index.py --similar          # Find similar names (potential duplicates)
    python3 check-index.py --search "name"    # Search by name
    python3 check-index.py --stats            # Show index statistics
"""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

INDEX_PATH = Path("library/engrams/index.csv")
LIBRARY_BASE = Path("library/engrams")


def load_index() -> list[dict]:
    """Load the library index."""
    if not INDEX_PATH.exists():
        print(f"Error: Index not found at {INDEX_PATH}")
        sys.exit(1)

    with open(INDEX_PATH) as f:
        reader = csv.DictReader(f)
        return list(reader)


def check_slug(slug: str, entries: list[dict]) -> None:
    """Check if a slug exists in the index."""
    matches = [e for e in entries if e.get("slug") == slug]

    if matches:
        print(f"FOUND: {slug} exists in library")
        for m in matches:
            print(f"  Name: {m.get('name')}")
            print(f"  Role: {m.get('role')}")
            print(f"  Classification: {m.get('classification')}")
            print(f"  Nationality: {m.get('nationality')}")
    else:
        print(f"NOT FOUND: {slug} is not in the library index")

        # Check for similar slugs
        similar = [e for e in entries if slug.split("-")[0] in e.get("slug", "")]
        if similar:
            print("\nSimilar entries found:")
            for s in similar[:5]:
                print(f"  - {s.get('slug')}")


def find_duplicates(entries: list[dict]) -> None:
    """Find duplicate slugs in the index."""
    slugs = [e.get("slug") for e in entries]
    counts = Counter(slugs)
    duplicates = {k: v for k, v in counts.items() if v > 1}

    if duplicates:
        print("DUPLICATES FOUND:")
        for slug, count in duplicates.items():
            print(f"  {slug}: {count} occurrences")
    else:
        print("No duplicates found in index")


def find_cross_classification(entries: list[dict]) -> None:
    """Find names that appear in both real/ and fictional/ classifications."""
    # Group by name
    by_name = defaultdict(list)
    for e in entries:
        name = e.get("name", "").strip().lower()
        if name:
            by_name[name].append(e)

    # Find names in multiple classifications
    cross_class = []
    for name, group in by_name.items():
        classifications = {e.get("classification") for e in group}
        if len(classifications) > 1:
            cross_class.append((name, group))

    if cross_class:
        print("CROSS-CLASSIFICATION ISSUES (same name in real/ and fictional/):")
        for _name, group in cross_class:
            print(f"\n  '{group[0].get('name')}':")
            for e in group:
                print(f"    - {e.get('slug')} ({e.get('classification')})")
    else:
        print("No cross-classification issues found")


def normalize_name(name: str) -> str:
    """Normalize name for comparison."""
    # Remove common titles and suffixes
    name = name.lower().strip()
    for prefix in ["dr ", "dr. ", "prof ", "prof. ", "sir ", "dame "]:
        if name.startswith(prefix):
            name = name[len(prefix):]
    return name


def find_similar_names(entries: list[dict]) -> None:
    """Find similar names that might be duplicates."""
    # Group by first name
    by_first = defaultdict(list)
    for e in entries:
        name = e.get("name", "").strip()
        if name:
            first = normalize_name(name).split()[0] if name else ""
            by_first[first].append(e)

    # Find groups with multiple entries that might be same person
    similar = []
    for first, group in by_first.items():
        if len(group) > 1:
            # Check if they have similar full names
            names = [normalize_name(e.get("name", "")) for e in group]
            # Simple similarity: same first name, check for duplicates
            if len(set(names)) < len(names):
                similar.append((first, group))

    # Also check for name variations (e.g., "Bill Gates" vs "William Gates")
    name_to_entries = defaultdict(list)
    for e in entries:
        name = normalize_name(e.get("name", ""))
        name_to_entries[name].append(e)

    exact_duplicates = [(n, g) for n, g in name_to_entries.items() if len(g) > 1]

    if exact_duplicates:
        print("EXACT NAME DUPLICATES (different slugs, same name):")
        for _name, group in exact_duplicates:
            print(f"\n  '{group[0].get('name')}':")
            for e in group:
                print(f"    - {e.get('slug')} ({e.get('classification')})")
    else:
        print("No exact name duplicates found")

    # Check for common nickname variations
    nickname_pairs = [
        ("william", "bill"), ("robert", "bob"), ("richard", "dick"),
        ("james", "jim"), ("michael", "mike"), ("elizabeth", "liz"),
        ("jennifer", "jenny"), ("katherine", "kate"), ("alexander", "alex"),
        ("nicholas", "nick"), ("christopher", "chris"), ("benjamin", "ben"),
    ]

    nickname_matches = []
    for e1 in entries:
        name1 = normalize_name(e1.get("name", ""))
        parts1 = name1.split()
        if not parts1:
            continue
        first1 = parts1[0]

        for formal, nick in nickname_pairs:
            if first1 == formal or first1 == nick:
                target = nick if first1 == formal else formal
                for e2 in entries:
                    if e1.get("slug") == e2.get("slug"):
                        continue
                    name2 = normalize_name(e2.get("name", ""))
                    parts2 = name2.split()
                    if parts2 and parts2[0] == target:
                        # Check if last names match
                        if len(parts1) > 1 and len(parts2) > 1:
                            if parts1[-1] == parts2[-1]:
                                nickname_matches.append((e1, e2))

    if nickname_matches:
        print("\nPOSSIBLE NICKNAME VARIANTS:")
        seen = set()
        for e1, e2 in nickname_matches:
            key = tuple(sorted([e1.get("slug"), e2.get("slug")]))
            if key not in seen:
                seen.add(key)
                print(f"  '{e1.get('name')}' ({e1.get('slug')}) <-> '{e2.get('name')}' ({e2.get('slug')})")


def search_name(query: str, entries: list[dict]) -> None:
    """Search for entries by name."""
    query_lower = query.lower()
    matches = [e for e in entries if query_lower in e.get("name", "").lower()]

    if matches:
        print(f"Found {len(matches)} matches for '{query}':")
        for m in matches:
            print(f"  - {m.get('slug')}: {m.get('name')} ({m.get('role')})")
    else:
        print(f"No matches found for '{query}'")


def show_stats(entries: list[dict]) -> None:
    """Show index statistics."""
    total = len(entries)
    real = len([e for e in entries if e.get("classification") == "REAL"])
    fictional = len([e for e in entries if e.get("classification") == "FICTIONAL"])

    nationalities = Counter(e.get("nationality", "Unknown") for e in entries)
    top_nationalities = nationalities.most_common(5)

    print("Library Index Statistics")
    print(f"{'='*40}")
    print(f"Total engrams: {total}")
    print(f"  Real: {real}")
    print(f"  Fictional: {fictional}")
    print()
    print("Top nationalities:")
    for nat, count in top_nationalities:
        print(f"  {nat}: {count}")


def main():
    entries = load_index()

    if len(sys.argv) < 2:
        print("Usage: check-index.py [slug | --duplicates | --cross-class | --similar | --search 'name' | --stats]")
        sys.exit(1)

    arg = sys.argv[1]

    if arg == "--duplicates":
        find_duplicates(entries)
    elif arg == "--cross-class":
        find_cross_classification(entries)
    elif arg == "--similar":
        find_similar_names(entries)
    elif arg == "--search":
        if len(sys.argv) < 3:
            print("Usage: check-index.py --search 'name'")
            sys.exit(1)
        search_name(sys.argv[2], entries)
    elif arg == "--stats":
        show_stats(entries)
    elif arg == "--all":
        # Run all duplicate checks
        print("=== Slug Duplicates ===")
        find_duplicates(entries)
        print("\n=== Cross-Classification ===")
        find_cross_classification(entries)
        print("\n=== Similar Names ===")
        find_similar_names(entries)
    else:
        check_slug(arg, entries)


if __name__ == "__main__":
    main()
