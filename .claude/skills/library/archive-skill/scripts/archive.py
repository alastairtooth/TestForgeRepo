#!/usr/bin/env python3
"""
Library Archive Script

Soft-delete engrams by moving to archive (reversible).

Usage:
    python3 archive.py <slug>                    # Dry-run (preview)
    python3 archive.py <slug> --execute          # Archive engram
    python3 archive.py <slug> --restore --execute  # Restore from archive
    python3 archive.py --list                    # List archived engrams

Exit codes:
    0 = Success or dry-run
    1 = Engram not found
    2 = Cancelled
    3 = Move failed
    4 = Index update failed
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

# Add lib to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "lib"))

from index import add_entry, remove_entry
from paths import (
    find_archived_engram,
    find_engram,
    get_archived_classification,
    get_classification,
    library_root,
    list_archived_engrams,
)
from snapshot import log_audit


def archive_root() -> Path:
    """Get the archive directory."""
    return library_root() / "archive" / "engrams"


def extract_index_entry_from_engram(engram_path: Path, classification: str) -> dict:
    """
    Extract index entry fields from an engram file.

    Used when restoring to recreate the index entry.
    """
    slug = engram_path.parent.name

    entry = {
        "slug": slug,
        "name": "",
        "sex": "",
        "age": "",
        "role": "",
        "workplace": "",
        "residence": "",
        "nationality": "",
        "classification": classification.upper(),
        "mbti": "",
        "el_rating": "",
        "skills": "",
    }

    try:
        engram = json.loads(engram_path.read_text())

        # Identity fields
        identity = engram.get("identity_and_background", {})
        entry["name"] = identity.get("name", "")
        entry["sex"] = identity.get("sex", "")
        entry["age"] = str(identity.get("age", ""))
        entry["nationality"] = identity.get("nationality", "")
        entry["workplace"] = identity.get("organisation", "")

        location = identity.get("location", {})
        entry["residence"] = location.get("city", "")

        # Role
        entry["role"] = engram.get("short_role", "")

        # Validation
        validation = engram.get("validation", {})
        entry["mbti"] = validation.get("mbti", "")
        entry["el_rating"] = validation.get("el_rating", "")

        # Skills from deep_knowledge
        knowledge = engram.get("knowledge_topology", {})
        mastery = knowledge.get("domain_mastery", {})
        deep_knowledge = mastery.get("deep_knowledge", [])
        if isinstance(deep_knowledge, list):
            entry["skills"] = "; ".join(deep_knowledge[:5])  # Top 5

    except (OSError, json.JSONDecodeError, KeyError):
        pass

    return entry


def print_archive_preview(slug: str, engram_folder: Path, classification: str) -> None:
    """Print what would happen on archive."""
    archive_dest = archive_root() / classification.lower() / slug

    print(f"\n{'='*60}")
    print(f"  ARCHIVE PREVIEW: {slug}")
    print(f"{'='*60}\n")
    print(f"  Classification: {classification}")
    print(f"  Source: {engram_folder}")
    print(f"  Destination: {archive_dest}")

    print("\n  Files to move:")
    for item in engram_folder.iterdir():
        if item.is_file():
            print(f"    - {item.name}")

    print("\n  Actions:")
    print("    1. Move folder to archive")
    print("    2. Remove from index.csv")

    print(f"\n{'='*60}")
    print("  DRY RUN - No changes made")
    print("  Use --execute to archive")
    print(f"{'='*60}\n")


def print_restore_preview(slug: str, archive_folder: Path, classification: str) -> None:
    """Print what would happen on restore."""
    dest = library_root() / "engrams" / classification.lower() / slug

    print(f"\n{'='*60}")
    print(f"  RESTORE PREVIEW: {slug}")
    print(f"{'='*60}\n")
    print(f"  Classification: {classification}")
    print(f"  Source: {archive_folder}")
    print(f"  Destination: {dest}")

    print("\n  Files to restore:")
    for item in archive_folder.iterdir():
        if item.is_file():
            print(f"    - {item.name}")

    print("\n  Actions:")
    print("    1. Move folder from archive to library")
    print("    2. Recreate entry in index.csv")

    print(f"\n{'='*60}")
    print("  DRY RUN - No changes made")
    print("  Use --execute to restore")
    print(f"{'='*60}\n")


def execute_archive(slug: str, force: bool = False) -> int:
    """
    Archive an engram (move to archive folder).

    Returns exit code.
    """
    engram_folder = find_engram(slug)
    if not engram_folder:
        print(f"[!] Engram '{slug}' not found in library")
        return 1

    classification = get_classification(slug)
    archive_dest = archive_root() / classification.lower() / slug

    # Check if already archived
    if archive_dest.exists():
        print(f"[!] Already archived: {archive_dest}")
        return 1

    # Confirmation unless force mode
    if not force:
        print(f"\n[?] Archive '{slug}'?")
        print(f"    From: {engram_folder}")
        print(f"    To: {archive_dest}")
        response = input("    Type 'yes' to confirm: ")
        if response.lower() != "yes":
            print("    Cancelled.")
            return 2

    # Ensure archive directory exists
    archive_dest.parent.mkdir(parents=True, exist_ok=True)

    # Move folder
    try:
        shutil.move(str(engram_folder), str(archive_dest))
        print(f"[*] Moved to: {archive_dest}")
    except Exception as e:
        print(f"[!] Move failed: {e}")
        return 3

    # Remove from index
    removed = remove_entry(slug)
    if removed:
        print("[*] Removed from index.csv")
    else:
        print("[!] Warning: Not found in index.csv")

    # Log audit
    log_audit("archive", slug, {
        "source": str(engram_folder),
        "destination": str(archive_dest),
        "classification": classification,
        "success": True,
    })

    print(f"\n[+] Archived: {slug}")
    print(f"    Restore with: python3 archive.py {slug} --restore --execute")

    return 0


def execute_restore(slug: str, force: bool = False) -> int:
    """
    Restore an engram from archive.

    Returns exit code.
    """
    archive_folder = find_archived_engram(slug)
    if not archive_folder:
        print(f"[!] Engram '{slug}' not found in archive")
        return 1

    classification = get_archived_classification(slug)
    dest = library_root() / "engrams" / classification.lower() / slug

    # Check if already in library
    if dest.exists():
        print(f"[!] Already exists in library: {dest}")
        return 1

    # Confirmation unless force mode
    if not force:
        print(f"\n[?] Restore '{slug}'?")
        print(f"    From: {archive_folder}")
        print(f"    To: {dest}")
        response = input("    Type 'yes' to confirm: ")
        if response.lower() != "yes":
            print("    Cancelled.")
            return 2

    # Ensure destination directory exists
    dest.parent.mkdir(parents=True, exist_ok=True)

    # Move folder back
    try:
        shutil.move(str(archive_folder), str(dest))
        print(f"[*] Restored to: {dest}")
    except Exception as e:
        print(f"[!] Move failed: {e}")
        return 3

    # Recreate index entry from engram file
    engram_file = dest / f"{slug}.engram"
    if engram_file.exists():
        entry = extract_index_entry_from_engram(engram_file, classification)
        add_entry(entry)
        print("[*] Added to index.csv")
    else:
        print("[!] Warning: Could not find engram file to rebuild index entry")
        return 4

    # Log audit
    log_audit("restore", slug, {
        "source": str(archive_folder),
        "destination": str(dest),
        "classification": classification,
        "success": True,
    })

    print(f"\n[+] Restored: {slug}")

    return 0


def list_archive() -> None:
    """List all archived engrams."""
    archived = list_archived_engrams()

    print(f"\n{'='*60}")
    print("  ARCHIVED ENGRAMS")
    print(f"{'='*60}\n")

    if not archived:
        print("  No archived engrams found.\n")
        return

    print(f"  Found {len(archived)} archived engram(s):\n")

    for slug in archived:
        classification = get_archived_classification(slug)
        print(f"    - {slug} ({classification})")

    print("\n  Restore with:")
    print("    python3 archive.py <slug> --restore --execute")
    print()


def restore_all(force: bool = False) -> int:
    """Restore all archived engrams."""
    archived = list_archived_engrams()

    if not archived:
        print("[*] No archived engrams to restore.")
        return 0

    print(f"\n[*] Found {len(archived)} archived engram(s)")

    if not force:
        print("    About to restore all.")
        response = input("    Type 'RESTORE ALL' to confirm: ")
        if response != "RESTORE ALL":
            print("    Cancelled.")
            return 2

    success_count = 0
    for slug in archived:
        print(f"\n[*] Restoring: {slug}")
        result = execute_restore(slug, force=True)
        if result == 0:
            success_count += 1

    print(f"\n{'='*60}")
    print(f"  Restore complete: {success_count}/{len(archived)} succeeded")
    print(f"{'='*60}\n")

    return 0 if success_count == len(archived) else 3


def main():
    parser = argparse.ArgumentParser(
        description="Archive engrams (soft delete, reversible)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s vera-montrose                    # Preview archive
  %(prog)s vera-montrose --execute          # Archive engram
  %(prog)s vera-montrose --restore --execute  # Restore from archive
  %(prog)s --list                           # List archived engrams
  %(prog)s --restore-all --execute          # Restore all
        """
    )

    parser.add_argument(
        "slug",
        nargs="?",
        help="Engram slug to archive/restore"
    )

    parser.add_argument(
        "--execute",
        action="store_true",
        help="Actually perform the operation (default is dry-run)"
    )

    parser.add_argument(
        "--restore",
        action="store_true",
        help="Restore from archive instead of archiving"
    )

    parser.add_argument(
        "--restore-all",
        action="store_true",
        help="Restore all archived engrams"
    )

    parser.add_argument(
        "--list",
        action="store_true",
        help="List all archived engrams"
    )

    parser.add_argument(
        "--force",
        action="store_true",
        help="Skip confirmation prompts"
    )

    args = parser.parse_args()

    # Handle list
    if args.list:
        list_archive()
        return 0

    # Handle restore all
    if args.restore_all:
        if args.execute:
            return restore_all(force=args.force)
        else:
            archived = list_archived_engrams()
            print(f"\n[*] Would restore {len(archived)} engram(s)")
            print("    Use --execute to restore")
            return 0

    # Require slug for single operations
    if not args.slug:
        parser.print_help()
        return 1

    # Handle restore
    if args.restore:
        if args.execute:
            return execute_restore(args.slug, force=args.force)
        else:
            archive_folder = find_archived_engram(args.slug)
            if not archive_folder:
                print(f"[!] Engram '{args.slug}' not found in archive")
                return 1
            classification = get_archived_classification(args.slug)
            print_restore_preview(args.slug, archive_folder, classification)
            return 0

    # Handle archive
    if args.execute:
        return execute_archive(args.slug, force=args.force)
    else:
        engram_folder = find_engram(args.slug)
        if not engram_folder:
            print(f"[!] Engram '{args.slug}' not found in library")
            return 1
        classification = get_classification(args.slug)
        print_archive_preview(args.slug, engram_folder, classification)
        return 0


if __name__ == "__main__":
    sys.exit(main())
