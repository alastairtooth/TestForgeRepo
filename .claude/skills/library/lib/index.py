"""
Index CSV manipulation utilities.

The index.csv file is the master registry for all engrams in the library.
Format: slug,name,sex,age,role,workplace,residence,nationality,classification,mbti,el_rating,skills
"""

import csv
from pathlib import Path
from typing import Optional

try:
    from .paths import library_root
except ImportError:
    from paths import library_root


INDEX_FIELDS = [
    "slug", "name", "sex", "age", "role", "workplace",
    "residence", "nationality", "classification", "mbti", "el_rating", "skills"
]


def index_path() -> Path:
    """Get the path to index.csv."""
    return library_root() / "engrams" / "index.csv"


def read_index() -> list[dict]:
    """
    Read all entries from index.csv.

    Returns:
        List of dictionaries, one per engram
    """
    path = index_path()
    if not path.exists():
        return []

    entries = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            entries.append(dict(row))

    return entries


def write_index(entries: list[dict]) -> None:
    """
    Write entries to index.csv.

    Args:
        entries: List of dictionaries with index fields
    """
    path = index_path()

    # Ensure directory exists
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=INDEX_FIELDS)
        writer.writeheader()

        # Sort by slug for consistent ordering
        sorted_entries = sorted(entries, key=lambda x: x.get("slug", ""))
        for entry in sorted_entries:
            # Only write fields that exist in INDEX_FIELDS
            row = {k: entry.get(k, "") for k in INDEX_FIELDS}
            writer.writerow(row)


def get_entry(slug: str) -> Optional[dict]:
    """
    Get a single entry by slug.

    Args:
        slug: The engram slug

    Returns:
        Entry dictionary or None if not found
    """
    entries = read_index()
    for entry in entries:
        if entry.get("slug") == slug:
            return entry
    return None


def remove_entry(slug: str) -> Optional[dict]:
    """
    Remove an entry from the index by slug.

    Args:
        slug: The engram slug to remove

    Returns:
        The removed entry, or None if not found
    """
    entries = read_index()
    removed = None

    new_entries = []
    for entry in entries:
        if entry.get("slug") == slug:
            removed = entry
        else:
            new_entries.append(entry)

    if removed:
        write_index(new_entries)

    return removed


def add_entry(entry: dict) -> None:
    """
    Add or update an entry in the index.

    If an entry with the same slug exists, it will be replaced.

    Args:
        entry: Dictionary with index fields (must include 'slug')
    """
    if "slug" not in entry:
        raise ValueError("Entry must include 'slug' field")

    entries = read_index()

    # Remove existing entry with same slug
    entries = [e for e in entries if e.get("slug") != entry["slug"]]

    # Add new entry
    entries.append(entry)

    write_index(entries)


def entry_exists(slug: str) -> bool:
    """
    Check if an entry exists in the index.

    Args:
        slug: The engram slug

    Returns:
        True if entry exists
    """
    return get_entry(slug) is not None
