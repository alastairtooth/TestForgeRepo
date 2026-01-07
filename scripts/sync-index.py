#!/usr/bin/env python3
"""
Sync index.csv with library contents.

Compares current index.csv entries with actual engram files and reports
differences. Can apply changes incrementally or show what would change.

Usage:
    python3 sync-index.py              # Show diff (dry-run)
    python3 sync-index.py --apply      # Apply changes (with backup)
    python3 sync-index.py --backup     # Create backup only
"""

from __future__ import annotations

import argparse
import csv
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any


def get_engram_data(engram_path: Path) -> dict[str, Any] | None:
    """Extract data from an engram file."""
    try:
        with open(engram_path) as f:
            data = json.load(f)
    except json.JSONDecodeError:
        return None

    identity = data.get('identity_and_background', {})
    knowledge = data.get('knowledge_topology', {})

    # Get skills from deep_knowledge
    skills = knowledge.get('domain_mastery', {}).get('deep_knowledge', [])
    if isinstance(skills, list):
        skills_str = '; '.join(skills)
    else:
        skills_str = str(skills)

    # Determine classification from path
    classification = 'FICTIONAL' if 'fictional' in str(engram_path) else 'REAL'

    # Determine sex from pronouns
    pronouns = identity.get('pronouns', '').lower()
    if 'she/' in pronouns or 'she/her' in pronouns:
        sex = 'F'
    elif 'he/' in pronouns or 'he/him' in pronouns:
        sex = 'M'
    elif 'they/' in pronouns or 'they/them' in pronouns:
        sex = 'NB'
    else:
        sex = 'O'

    return {
        'slug': data.get('slug', ''),
        'name': identity.get('name', ''),
        'sex': sex,
        'age': str(identity.get('age', '')),
        'role': data.get('short_role', identity.get('role', '')),
        'workplace': identity.get('organisation', ''),
        'residence': identity.get('residence', ''),
        'nationality': identity.get('nationality', ''),
        'classification': classification,
        'skills': skills_str
    }


def load_index(index_path: Path) -> dict[str, dict[str, str]]:
    """Load current index.csv into a dict keyed by slug."""
    if not index_path.exists():
        return {}

    index = {}
    with open(index_path, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            slug = row.get('slug', '')
            if slug:
                index[slug] = dict(row)
    return index


def scan_library(library_base: Path) -> dict[str, dict[str, Any]]:
    """Scan library directories for engram files."""
    library = {}

    for classification in ['fictional', 'real']:
        lib_dir = library_base / classification
        if not lib_dir.exists():
            continue

        for engram_file in lib_dir.rglob('*.engram'):
            data = get_engram_data(engram_file)
            if data and data['slug']:
                library[data['slug']] = data

    return library


def compare_entries(index_entry: dict, library_entry: dict) -> list[str]:
    """Compare two entries and return list of differences."""
    diffs = []
    fields = ['name', 'sex', 'age', 'role', 'workplace', 'residence',
              'nationality', 'classification', 'skills']

    for field in fields:
        idx_val = str(index_entry.get(field, '')).strip()
        lib_val = str(library_entry.get(field, '')).strip()
        if idx_val != lib_val:
            diffs.append(f"  {field}: '{idx_val}' -> '{lib_val}'")

    return diffs


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync index.csv with library")
    parser.add_argument("--apply", action="store_true",
                        help="Apply changes (creates backup first)")
    parser.add_argument("--backup", action="store_true",
                        help="Create backup only, don't check sync")
    parser.add_argument("--quiet", "-q", action="store_true",
                        help="Only show summary, not details")
    args = parser.parse_args()

    # Paths
    library_base = Path('library/engrams')
    index_path = library_base / 'index.csv'
    backup_dir = Path('library/backups')

    # Backup mode
    if args.backup:
        backup_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        backup_path = backup_dir / f'index-{timestamp}.csv'
        if index_path.exists():
            shutil.copy(index_path, backup_path)
            print(f"Backup created: {backup_path}")
        else:
            print("No index.csv to backup")
        return

    # Load current state
    print("Scanning library...")
    current_index = load_index(index_path)
    library_entries = scan_library(library_base)

    print(f"Index entries: {len(current_index)}")
    print(f"Library files: {len(library_entries)}")
    print()

    # Find differences
    added = []      # In library but not in index
    removed = []    # In index but not in library
    modified = []   # In both but different

    # Check for additions and modifications
    for slug, lib_entry in library_entries.items():
        if slug not in current_index:
            added.append(slug)
        else:
            diffs = compare_entries(current_index[slug], lib_entry)
            if diffs:
                modified.append((slug, diffs))

    # Check for removals
    for slug in current_index:
        if slug not in library_entries:
            removed.append(slug)

    # Report findings
    if added:
        print(f"ADDED ({len(added)} new entries):")
        if not args.quiet:
            for slug in sorted(added):
                entry = library_entries[slug]
                print(f"  + {slug} ({entry.get('name', 'Unknown')})")
        print()

    if removed:
        print(f"REMOVED ({len(removed)} missing from library):")
        if not args.quiet:
            for slug in sorted(removed):
                entry = current_index[slug]
                print(f"  - {slug} ({entry.get('name', 'Unknown')})")
        print()

    if modified:
        print(f"MODIFIED ({len(modified)} entries with changes):")
        if not args.quiet:
            for slug, diffs in sorted(modified):
                print(f"  ~ {slug}:")
                for diff in diffs:
                    print(f"    {diff}")
        print()

    # Summary
    total_changes = len(added) + len(removed) + len(modified)
    if total_changes == 0:
        print("Index is in sync with library.")
        return

    print(f"Summary: {len(added)} added, {len(removed)} removed, {len(modified)} modified")

    # Apply changes if requested
    if args.apply:
        # Create backup first
        backup_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        backup_path = backup_dir / f'index-{timestamp}.csv'
        if index_path.exists():
            shutil.copy(index_path, backup_path)
            print(f"\nBackup created: {backup_path}")

        # Apply changes: start with current index, apply modifications
        final_index = {}

        # Add all library entries (handles additions and modifications)
        for slug, entry in library_entries.items():
            final_index[slug] = entry

        # Note: removals are automatic (we only include library entries)

        # Sort and write
        sorted_entries = sorted(final_index.values(), key=lambda x: x['slug'])

        with open(index_path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'slug', 'name', 'sex', 'age', 'role', 'workplace',
                'residence', 'nationality', 'classification', 'skills'
            ])
            writer.writeheader()
            writer.writerows(sorted_entries)

        print(f"Updated index.csv with {len(sorted_entries)} entries")
    else:
        print("\nRun with --apply to update index.csv (backup will be created)")


if __name__ == '__main__':
    main()
