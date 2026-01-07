"""
Path resolution utilities for the engram library.

Provides functions to locate engrams regardless of classification (real/fictional).
"""

from pathlib import Path
from typing import Optional


def project_root() -> Path:
    """Get the project root directory."""
    # Navigate up from .claude/skills/library/lib/ to project root
    return Path(__file__).parent.parent.parent.parent.parent


def library_root() -> Path:
    """Get the library root directory."""
    return project_root() / "library"


def find_engram(slug: str) -> Optional[Path]:
    """
    Find an engram by slug in either real/ or fictional/.

    Args:
        slug: The engram slug (e.g., "daniel-wright-copilot-consultant")

    Returns:
        Path to the engram folder, or None if not found
    """
    lib = library_root()

    # Check fictional first (more common)
    fictional_path = lib / "engrams" / "fictional" / slug
    if fictional_path.exists():
        return fictional_path

    # Check real
    real_path = lib / "engrams" / "real" / slug
    if real_path.exists():
        return real_path

    return None


def find_engram_file(slug: str) -> Optional[Path]:
    """
    Find the .engram file for a slug.

    Args:
        slug: The engram slug

    Returns:
        Path to the .engram file, or None if not found
    """
    folder = find_engram(slug)
    if folder is None:
        return None

    engram_file = folder / f"{slug}.engram"
    if engram_file.exists():
        return engram_file

    return None


def get_classification(slug: str) -> Optional[str]:
    """
    Get the classification (REAL or FICTIONAL) for an engram.

    Args:
        slug: The engram slug

    Returns:
        "REAL", "FICTIONAL", or None if not found
    """
    lib = library_root()

    if (lib / "engrams" / "fictional" / slug).exists():
        return "FICTIONAL"

    if (lib / "engrams" / "real" / slug).exists():
        return "REAL"

    return None


def find_archived_engram(slug: str) -> Optional[Path]:
    """
    Find an engram in the archive.

    Args:
        slug: The engram slug

    Returns:
        Path to the archived engram folder, or None if not found
    """
    lib = library_root()

    # Check fictional archive first
    fictional_path = lib / "archive" / "engrams" / "fictional" / slug
    if fictional_path.exists():
        return fictional_path

    # Check real archive
    real_path = lib / "archive" / "engrams" / "real" / slug
    if real_path.exists():
        return real_path

    return None


def get_archived_classification(slug: str) -> Optional[str]:
    """
    Get the classification for an archived engram.

    Args:
        slug: The engram slug

    Returns:
        "REAL", "FICTIONAL", or None if not in archive
    """
    lib = library_root()

    if (lib / "archive" / "engrams" / "fictional" / slug).exists():
        return "FICTIONAL"

    if (lib / "archive" / "engrams" / "real" / slug).exists():
        return "REAL"

    return None


def list_all_engrams() -> list[str]:
    """
    List all engram slugs in the library.

    Returns:
        List of slug strings
    """
    lib = library_root()
    slugs = []

    for classification in ["fictional", "real"]:
        class_dir = lib / "engrams" / classification
        if class_dir.exists():
            for folder in class_dir.iterdir():
                if folder.is_dir() and not folder.name.startswith("."):
                    slugs.append(folder.name)

    return sorted(slugs)


def list_archived_engrams() -> list[str]:
    """
    List all engram slugs in the archive.

    Returns:
        List of slug strings
    """
    lib = library_root()
    slugs = []

    for classification in ["fictional", "real"]:
        class_dir = lib / "archive" / "engrams" / classification
        if class_dir.exists():
            for folder in class_dir.iterdir():
                if folder.is_dir() and not folder.name.startswith("."):
                    slugs.append(folder.name)

    return sorted(slugs)
