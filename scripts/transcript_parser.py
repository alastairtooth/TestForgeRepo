#!/usr/bin/env python3
"""
Transcript Parser - Parse and validate chat transcripts for resume functionality.

Usage:
    python3 scripts/transcript_parser.py <path>           # Parse and display
    python3 scripts/transcript_parser.py <path> --check   # Check if resumable
    python3 scripts/transcript_parser.py --search <query> # Find transcripts

Output:
    JSON with metadata, turns, and resumability status.
"""

import argparse
import json
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TRANSCRIPTS_DIR = PROJECT_ROOT / "library" / "transcripts"

# Patterns that are NOT resumable (multi-agent or scenario-based)
NON_RESUMABLE_PATTERNS = [
    r"^conversation-",    # Multi-agent conversations
    r"^dragons-den-",     # Dragons Den scenarios
    r"^interview-",       # Interview scenarios
]


def is_resumable(filename: str) -> tuple[bool, str]:
    """Check if a transcript can be resumed.

    Returns:
        Tuple of (is_resumable, reason)
    """
    for pattern in NON_RESUMABLE_PATTERNS:
        if re.match(pattern, filename):
            if pattern == r"^conversation-":
                return False, "Multi-agent conversations cannot be resumed"
            elif pattern == r"^dragons-den-":
                return False, "Dragons Den scenarios cannot be resumed"
            elif pattern == r"^interview-":
                return False, "Interview scenarios cannot be resumed"

    if filename.startswith("chat-"):
        return True, "Single-engram chat can be resumed"

    return False, f"Unknown transcript type: {filename}"


def parse_metadata(content: str) -> dict:
    """Extract metadata from transcript header."""
    metadata = {}

    # Match key-value pairs like "**Date:** value"
    patterns = {
        "date": r"\*\*Date:\*\*\s*(.+?)(?:\n|$)",
        "engram": r"\*\*Engram:\*\*\s*(.+?)(?:\n|$)",
        "mode": r"\*\*Mode:\*\*\s*(.+?)(?:\n|$)",
        "topic": r"\*\*Topic:\*\*\s*(.+?)(?:\n|$)",
        "continues": r"\*\*Continues:\*\*\s*\[.+?\]\((.+?)\)",
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, content)
        if match:
            metadata[key] = match.group(1).strip()

    return metadata


def parse_turns(content: str) -> list[dict]:
    """Extract conversation turns from transcript.

    Returns list of dicts with 'speaker' and 'content' keys.
    """
    turns = []

    # Find the content between the first --- and the last ---
    parts = content.split("---")
    if len(parts) < 3:
        return turns

    # The conversation is in the middle section(s)
    conversation = "---".join(parts[1:-1]).strip()

    # Match turns: **Speaker:** content (with optional stage directions)
    # Handles multi-line content until the next speaker or end
    turn_pattern = r"\*\*([^*]+):\*\*\s*((?:(?!\*\*[^*]+:\*\*).)+)"

    for match in re.finditer(turn_pattern, conversation, re.DOTALL):
        speaker = match.group(1).strip()
        content = match.group(2).strip()

        if content:  # Skip empty turns
            turns.append({
                "speaker": speaker,
                "content": content
            })

    return turns


def parse_transcript(path: Path) -> dict:
    """Parse a transcript file and return structured data."""
    if not path.exists():
        return {"error": f"File not found: {path}"}

    content = path.read_text(encoding="utf-8")
    filename = path.name

    resumable, reason = is_resumable(filename)
    metadata = parse_metadata(content)
    turns = parse_turns(content)

    return {
        "path": str(path),
        "filename": filename,
        "resumable": resumable,
        "resumable_reason": reason,
        "metadata": metadata,
        "turns": turns,
        "turn_count": len(turns)
    }


def search_transcripts(query: str) -> list[dict]:
    """Search for transcripts matching query."""
    results = []
    query_lower = query.lower()

    if not TRANSCRIPTS_DIR.exists():
        return results

    for path in TRANSCRIPTS_DIR.glob("*.md"):
        filename = path.name.lower()
        if query_lower in filename:
            resumable, reason = is_resumable(path.name)
            metadata = parse_metadata(path.read_text(encoding="utf-8"))
            results.append({
                "path": str(path),
                "filename": path.name,
                "resumable": resumable,
                "metadata": metadata
            })

    # Sort by modification time (newest first)
    results.sort(key=lambda x: Path(x["path"]).stat().st_mtime, reverse=True)
    return results


def format_history_for_context(turns: list[dict], engram_name: str) -> str:
    """Format conversation history for injection into new chat context.

    Replaces engram name with [Engram] and user with [User] for clarity.
    """
    lines = ["## Previous Conversation\n"]

    for turn in turns:
        speaker = turn["speaker"]
        content = turn["content"]

        # Normalize speaker labels
        if speaker.lower() in ["user", "darren", "human"]:
            label = "[User]"
        else:
            label = f"[{engram_name}]"

        lines.append(f"**{label}:** {content}\n")

    lines.append("\n---\n")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Parse chat transcripts")
    parser.add_argument("path", nargs="?", help="Transcript path to parse")
    parser.add_argument("--check", action="store_true",
                        help="Only check if resumable")
    parser.add_argument("--search", "-s", metavar="QUERY",
                        help="Search for transcripts")
    parser.add_argument("--format-history", action="store_true",
                        help="Output formatted history for context injection")

    args = parser.parse_args()

    if args.search:
        results = search_transcripts(args.search)
        print(json.dumps(results, indent=2))
        return

    if not args.path:
        parser.error("Path required (or use --search)")

    path = Path(args.path)

    # If path doesn't exist, try finding it in transcripts dir
    if not path.exists() and not path.is_absolute():
        possible = TRANSCRIPTS_DIR / args.path
        if possible.exists():
            path = possible
        else:
            # Try partial match
            matches = list(TRANSCRIPTS_DIR.glob(f"*{args.path}*"))
            if len(matches) == 1:
                path = matches[0]
            elif len(matches) > 1:
                print(json.dumps({
                    "error": "Multiple matches found",
                    "matches": [str(m) for m in matches]
                }, indent=2))
                sys.exit(1)

    result = parse_transcript(path)

    if args.check:
        print(json.dumps({
            "resumable": result.get("resumable", False),
            "reason": result.get("resumable_reason", "Unknown"),
            "engram": result.get("metadata", {}).get("engram")
        }, indent=2))
        sys.exit(0 if result.get("resumable") else 1)

    if args.format_history:
        if "error" in result:
            print(json.dumps(result, indent=2))
            sys.exit(1)

        engram = result["metadata"].get("engram", "Engram")
        history = format_history_for_context(result["turns"], engram)
        print(history)
        return

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
