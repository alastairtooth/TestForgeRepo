"""
Shared library utilities for engram library management.

This module provides common functionality for library operations:
- paths: Path resolution and engram location
- index: Index CSV manipulation
- snapshot: Backup/restore for destructive operations
"""

from .index import add_entry, get_entry, read_index, remove_entry, write_index
from .paths import find_engram, get_classification, library_root, project_root
from .snapshot import LibrarySnapshot

__all__ = [
    # paths
    "find_engram",
    "get_classification",
    "library_root",
    "project_root",
    # index
    "read_index",
    "write_index",
    "remove_entry",
    "add_entry",
    "get_entry",
    # snapshot
    "LibrarySnapshot",
]
