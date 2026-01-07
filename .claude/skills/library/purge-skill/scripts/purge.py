#!/usr/bin/env python3
"""
Library Purge Script

Permanently delete engrams from the library with safety mechanisms.

Usage:
    python3 purge.py <slug>                      # Dry-run (preview)
    python3 purge.py <slug> --execute            # Execute with backup
    python3 purge.py <slug> --execute --force    # No prompts
    python3 purge.py --prefix "test-auto-"       # Batch by prefix
    python3 purge.py --restore <backup_path>     # Restore from backup

Exit codes:
    0 = Success or dry-run
    1 = Engram not found
    2 = Cancelled
    3 = Backup failed
    4 = Delete failed
"""

import argparse
import shutil
import sys
from pathlib import Path

# Add lib to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "lib"))

from index import get_entry, remove_entry
from paths import (
    find_engram,
    get_classification,
    list_all_engrams,
    project_root,
)
from snapshot import LibrarySnapshot, log_audit


def get_assets_to_delete(slug: str, include_foundry: bool = False) -> dict:
    """
    Identify all assets that would be deleted for an engram.

    Returns dict with paths and metadata.
    """
    assets = {
        "engram_folder": None,
        "index_entry": None,
        "foundry_output": None,
        "files": [],
    }

    # Engram folder
    engram_folder = find_engram(slug)
    if engram_folder:
        assets["engram_folder"] = engram_folder
        for item in engram_folder.iterdir():
            if item.is_file():
                assets["files"].append(item)

    # Index entry
    entry = get_entry(slug)
    if entry:
        assets["index_entry"] = entry

    # Foundry output
    if include_foundry:
        foundry_output = project_root() / "foundry" / "output" / slug
        if foundry_output.exists():
            assets["foundry_output"] = foundry_output

    return assets


def print_preview(slug: str, assets: dict) -> None:
    """Print what would be deleted."""
    print(f"\n{'='*60}")
    print(f"  PURGE PREVIEW: {slug}")
    print(f"{'='*60}\n")

    if assets["engram_folder"]:
        classification = get_classification(slug)
        print(f"  Classification: {classification}")
        print(f"  Folder: {assets['engram_folder']}")
        print("\n  Files to delete:")
        for f in assets["files"]:
            size = f.stat().st_size
            print(f"    - {f.name} ({size:,} bytes)")
    else:
        print("  [!] Engram folder not found")

    print()
    if assets["index_entry"]:
        print("  Index entry: Will be removed")
        print(f"    Name: {assets['index_entry'].get('name', 'N/A')}")
    else:
        print("  Index entry: Not found")


    if assets["foundry_output"]:
        print(f"\n  Foundry output: {assets['foundry_output']}")

    print(f"\n{'='*60}")
    print("  DRY RUN - No changes made")
    print("  Use --execute to perform deletion")
    print(f"{'='*60}\n")


def execute_purge(
    slug: str,
    assets: dict,
    no_backup: bool = False,
    force: bool = False,
) -> int:
    """
    Execute the purge operation.

    Returns exit code.
    """
    if not assets["engram_folder"]:
        print(f"[!] Engram '{slug}' not found in library")
        return 1

    # Confirmation unless force mode
    if not force:
        print(f"\n[!] About to PERMANENTLY DELETE: {slug}")
        print("    This will remove all files and index entries.")
        if no_backup:
            print("    WARNING: --no-backup specified, no recovery possible!")
        response = input("\n    Type 'DELETE' to confirm: ")
        if response != "DELETE":
            print("    Cancelled.")
            return 2

    # Create backup unless disabled
    backup_path = None
    if not no_backup:
        print("\n[*] Creating backup...")
        snapshot = LibrarySnapshot(slug)
        if snapshot.capture():
            backup_path = snapshot.backup_path
            print(f"    Backup saved to: {backup_path}")
        else:
            print("[!] Backup failed - aborting")
            return 3

    # Track what we delete for audit
    deleted_assets = []

    # Remove from index
    if assets["index_entry"]:
        removed = remove_entry(slug)
        if removed:
            deleted_assets.append("index.csv entry")
            print("[*] Removed from index.csv")

    # Delete engram folder
    if assets["engram_folder"]:
        try:
            shutil.rmtree(assets["engram_folder"])
            deleted_assets.append(str(assets["engram_folder"]))
            print(f"[*] Deleted folder: {assets['engram_folder']}")
        except Exception as e:
            print(f"[!] Failed to delete folder: {e}")
            return 4

    # Delete foundry output if requested
    if assets["foundry_output"]:
        try:
            shutil.rmtree(assets["foundry_output"])
            deleted_assets.append(str(assets["foundry_output"]))
            print(f"[*] Deleted foundry output: {assets['foundry_output']}")
        except Exception as e:
            print(f"[!] Failed to delete foundry output: {e}")

    # Log audit
    log_audit("purge", slug, {
        "assets_deleted": deleted_assets,
        "backup_location": str(backup_path) if backup_path else None,
        "success": True,
    })

    print(f"\n[+] Purge complete: {slug}")
    if backup_path:
        print(f"    Backup available at: {backup_path}")

    return 0


def restore_from_backup(backup_path: str) -> int:
    """Restore an engram from a backup directory."""
    backup_dir = Path(backup_path)

    if not backup_dir.exists():
        print(f"[!] Backup not found: {backup_path}")
        return 1

    snapshot = LibrarySnapshot.load_from_backup(backup_dir)
    if not snapshot:
        print(f"[!] Invalid backup (no manifest.json): {backup_path}")
        return 1

    print(f"\n[*] Restoring from backup: {backup_dir}")
    print(f"    Engram: {snapshot.slug}")
    print(f"    Classification: {snapshot.manifest.get('classification', 'Unknown')}")

    if snapshot.restore():
        log_audit("restore", snapshot.slug, {
            "backup_location": str(backup_dir),
            "success": True,
        })
        print(f"\n[+] Restore complete: {snapshot.slug}")
        return 0
    else:
        print("[!] Restore failed")
        return 4


def batch_purge(
    prefix: str,
    execute: bool = False,
    force: bool = False,
    no_backup: bool = False,
    include_foundry: bool = False,
) -> int:
    """Purge all engrams matching a prefix."""
    all_slugs = list_all_engrams()
    matching = [s for s in all_slugs if s.startswith(prefix)]

    if not matching:
        print(f"[*] No engrams found matching prefix: {prefix}")
        return 0

    print(f"\n{'='*60}")
    print(f"  BATCH PURGE: {prefix}*")
    print(f"{'='*60}")
    print(f"\n  Found {len(matching)} matching engrams:\n")

    for slug in matching:
        classification = get_classification(slug)
        print(f"    - {slug} ({classification})")

    if not execute:
        print(f"\n{'='*60}")
        print("  DRY RUN - No changes made")
        print("  Use --execute to perform deletion")
        print(f"{'='*60}\n")
        return 0

    if not force:
        print(f"\n[!] About to DELETE {len(matching)} engrams")
        response = input("    Type 'DELETE ALL' to confirm: ")
        if response != "DELETE ALL":
            print("    Cancelled.")
            return 2

    # Process each engram
    success_count = 0
    for slug in matching:
        print(f"\n[*] Processing: {slug}")
        assets = get_assets_to_delete(slug, include_foundry)
        result = execute_purge(slug, assets, no_backup=no_backup, force=True)
        if result == 0:
            success_count += 1

    print(f"\n{'='*60}")
    print(f"  Batch complete: {success_count}/{len(matching)} succeeded")
    print(f"{'='*60}\n")

    return 0 if success_count == len(matching) else 4


def main():
    parser = argparse.ArgumentParser(
        description="Permanently delete engrams from the library",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s daniel-wright                    # Preview deletion
  %(prog)s daniel-wright --execute          # Delete with backup
  %(prog)s daniel-wright --execute --force  # No confirmation
  %(prog)s --prefix "test-auto-" --execute  # Batch delete
  %(prog)s --restore library/backups/...    # Restore from backup
        """
    )

    parser.add_argument(
        "slug",
        nargs="?",
        help="Engram slug to purge"
    )

    parser.add_argument(
        "--prefix",
        help="Purge all engrams matching this prefix"
    )

    parser.add_argument(
        "--execute",
        action="store_true",
        help="Actually perform the deletion (default is dry-run)"
    )

    parser.add_argument(
        "--force",
        action="store_true",
        help="Skip confirmation prompts"
    )

    parser.add_argument(
        "--no-backup",
        action="store_true",
        help="Skip backup creation (dangerous)"
    )

    parser.add_argument(
        "--include-foundry",
        action="store_true",
        help="Also delete foundry/output/[slug]/"
    )

    parser.add_argument(
        "--restore",
        metavar="BACKUP_PATH",
        help="Restore from a backup directory"
    )

    args = parser.parse_args()

    # Handle restore
    if args.restore:
        return restore_from_backup(args.restore)

    # Handle batch by prefix
    if args.prefix:
        return batch_purge(
            args.prefix,
            execute=args.execute,
            force=args.force,
            no_backup=args.no_backup,
            include_foundry=args.include_foundry,
        )

    # Require slug for single purge
    if not args.slug:
        parser.print_help()
        return 1

    # Get assets
    assets = get_assets_to_delete(args.slug, args.include_foundry)

    # Preview or execute
    if args.execute:
        return execute_purge(
            args.slug,
            assets,
            no_backup=args.no_backup,
            force=args.force,
        )
    else:
        print_preview(args.slug, assets)
        return 0


if __name__ == "__main__":
    sys.exit(main())
