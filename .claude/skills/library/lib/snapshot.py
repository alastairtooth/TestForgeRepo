"""
Library snapshot utilities for backup/restore operations.

Creates backups before destructive operations (purge) to enable recovery.
"""

import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

try:
    from .index import get_entry
    from .paths import find_engram, get_classification, library_root
except ImportError:
    from index import get_entry
    from paths import find_engram, get_classification, library_root


def backups_root() -> Path:
    """Get the backups directory."""
    return library_root() / "backups"


def audit_root() -> Path:
    """Get the audit log directory."""
    return library_root() / "audit"


class LibrarySnapshot:
    """
    Captures a backup of an engram and its assets before destructive operations.

    Usage:
        snapshot = LibrarySnapshot(slug)
        snapshot.capture()  # Creates backup
        # ... do destructive operation ...
        # If needed later:
        snapshot.restore()  # Restores from backup
    """

    def __init__(self, slug: str):
        self.slug = slug
        self.timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        self.backup_path: Optional[Path] = None
        self.manifest: dict = {}

    def _backup_dir(self) -> Path:
        """Get the backup directory for this snapshot."""
        return backups_root() / f"{self.slug}-{self.timestamp}"

    def capture(self) -> bool:
        """
        Capture a backup of the engram and all assets.

        Returns:
            True if backup was successful
        """
        engram_folder = find_engram(self.slug)
        if engram_folder is None:
            return False

        classification = get_classification(self.slug)
        index_entry = get_entry(self.slug)

        # Create backup directory
        self.backup_path = self._backup_dir()
        self.backup_path.mkdir(parents=True, exist_ok=True)

        # Track what we're backing up
        assets_backed_up = []

        # Copy all files from engram folder
        for item in engram_folder.iterdir():
            if item.is_file():
                dest = self.backup_path / item.name
                shutil.copy2(item, dest)
                assets_backed_up.append(item.name)

        # Save index entry
        if index_entry:
            index_file = self.backup_path / "index-entry.json"
            index_file.write_text(json.dumps(index_entry, indent=2))
            assets_backed_up.append("index-entry.json")

        # Create manifest
        self.manifest = {
            "slug": self.slug,
            "classification": classification,
            "timestamp": self.timestamp,
            "source_path": str(engram_folder),
            "backup_path": str(self.backup_path),
            "assets": assets_backed_up,
            "index_entry": index_entry,
        }

        manifest_file = self.backup_path / "manifest.json"
        manifest_file.write_text(json.dumps(self.manifest, indent=2))

        return True

    def restore(self) -> bool:
        """
        Restore an engram from backup.

        Requires capture() to have been called first, or load_from_backup().

        Returns:
            True if restore was successful
        """
        if not self.backup_path or not self.backup_path.exists():
            return False

        # Load manifest if not already loaded
        if not self.manifest:
            manifest_file = self.backup_path / "manifest.json"
            if manifest_file.exists():
                self.manifest = json.loads(manifest_file.read_text())

        if not self.manifest:
            return False

        classification = self.manifest.get("classification", "").lower()
        if classification not in ["real", "fictional"]:
            return False

        # Recreate engram folder
        target_folder = library_root() / "engrams" / classification / self.slug
        target_folder.mkdir(parents=True, exist_ok=True)

        # Copy files back (excluding metadata files)
        metadata_files = {"manifest.json", "index-entry.json"}
        for item in self.backup_path.iterdir():
            if item.is_file() and item.name not in metadata_files:
                dest = target_folder / item.name
                shutil.copy2(item, dest)

        # Restore index entry
        index_entry_file = self.backup_path / "index-entry.json"
        if index_entry_file.exists():
            try:
                from .index import add_entry
            except ImportError:
                from index import add_entry
            entry = json.loads(index_entry_file.read_text())
            add_entry(entry)

        return True

    @classmethod
    def load_from_backup(cls, backup_dir: Path) -> Optional["LibrarySnapshot"]:
        """
        Load a snapshot from an existing backup directory.

        Args:
            backup_dir: Path to the backup directory

        Returns:
            LibrarySnapshot instance, or None if invalid backup
        """
        manifest_file = backup_dir / "manifest.json"
        if not manifest_file.exists():
            return None

        try:
            manifest = json.loads(manifest_file.read_text())
            slug = manifest.get("slug")
            if not slug:
                return None

            snapshot = cls(slug)
            snapshot.backup_path = backup_dir
            snapshot.manifest = manifest
            snapshot.timestamp = manifest.get("timestamp", "")
            return snapshot
        except (json.JSONDecodeError, KeyError):
            return None


def log_audit(operation: str, slug: str, details: dict) -> Path:
    """
    Log an operation to the audit trail.

    Args:
        operation: Type of operation (purge, archive, restore)
        slug: The engram slug
        details: Additional details about the operation

    Returns:
        Path to the audit log file
    """
    audit_dir = audit_root()
    audit_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    entry = {
        "operation": operation,
        "slug": slug,
        "timestamp": datetime.now().isoformat(),
        **details
    }

    # Write individual log file
    log_file = audit_dir / f"{timestamp}-{operation}-{slug}.json"
    log_file.write_text(json.dumps(entry, indent=2))

    return log_file
