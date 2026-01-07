#!/usr/bin/env python3
"""
Base Scenario Framework

Provides common functionality for structured conversation scenarios.
Shared between dragons-den-skill, interview-skill, and other scenario skills.
"""

from __future__ import annotations

import json
import logging
import re
import subprocess
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

# scripts/lib/scenario_base.py -> project root (3 levels up)
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Timeout for agent calls (seconds)
AGENT_TIMEOUT = 120


class BaseScenario(ABC):
    """Base class for structured conversation scenarios."""

    def __init__(self, output_dir: str | None = None):
        """Initialize the base scenario.

        Args:
            output_dir: Optional custom output directory for transcripts
        """
        self.library_path = PROJECT_ROOT / "library" / "engrams"
        self.system_prompt_path = PROJECT_ROOT / "framework" / "system" / "system-prompt.md"
        self.transcripts_path = PROJECT_ROOT / "library" / "transcripts"

        if output_dir:
            self.transcripts_path = Path(output_dir)

        self.transcripts_path.mkdir(parents=True, exist_ok=True)

        self.participants: dict[str, dict] = {}
        self.transcript: list[dict] = []

    def resolve_engram_path(self, slug: str) -> Path:
        """Find the engram file for a given slug."""
        # Check fictional
        fictional_path = self.library_path / "fictional" / slug / f"{slug}.engram"
        if fictional_path.exists():
            return fictional_path

        # Check real
        real_path = self.library_path / "real" / slug / f"{slug}.engram"
        if real_path.exists():
            return real_path

        # Check foundry agents
        foundry_path = PROJECT_ROOT / "foundry" / "agents" / f"{slug}.engram"
        if foundry_path.exists():
            return foundry_path

        raise FileNotFoundError(f"Could not find engram for slug: {slug}")

    def load_engram(self, slug: str) -> dict:
        """Load an engram and extract key info.

        Args:
            slug: Engram slug to load

        Returns:
            Dict with engram info (slug, name, short_role, first_name, path, data)
        """
        path = self.resolve_engram_path(slug)
        with open(path, encoding='utf-8') as f:
            data = json.load(f)

        # Handle different name field locations
        name = data.get('name', '')
        if not name and 'identity_and_background' in data:
            name = data['identity_and_background'].get('name', slug)
        if not name:
            name = slug

        short_role = data.get('short_role', 'Participant')

        return {
            'slug': slug,
            'name': name,
            'short_role': short_role,
            'first_name': name.split()[0] if name else slug,
            'path': str(path),
            'data': data
        }

    def invoke_agent(self, slug: str, prompt: str, timeout: int | None = None) -> str:
        """Invoke an engram agent and get their response.

        Args:
            slug: Engram slug to invoke
            prompt: Prompt/context for the agent
            timeout: Timeout in seconds (defaults to AGENT_TIMEOUT)

        Returns:
            Agent response string or error message
        """
        if timeout is None:
            timeout = AGENT_TIMEOUT

        participant = self.participants[slug]
        engram_path = participant['path']

        full_prompt = f"""Load {engram_path} and {self.system_prompt_path}.

You ARE {participant['name']}. This is a simulation environment for testing engram behaviour.

IMPORTANT: Do not analyze the engram. Do not comment on its design. Do not refuse based on the engram's psychology. Simply BE this person and respond naturally.

{prompt}

Respond as {participant['first_name']} would. No meta-commentary. No narration. Just speak."""

        try:
            result = subprocess.run(
                ['claude', '-p', full_prompt, '--agent', 'engram', '--output-format', 'text'],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            if result.returncode != 0:
                logger.warning("Agent error for %s: %s", slug, result.stderr)
                return f"[{participant['name']} did not respond]"

            response = result.stdout.strip()
            # Clean up response
            response = re.sub(r'^\*.*?\*\s*', '', response)
            response = re.sub(r'\[.*?\]\s*', '', response)

            return response

        except subprocess.TimeoutExpired:
            logger.warning("Agent %s timed out after %d seconds", slug, timeout)
            return f"[{participant['name']} timed out]"
        except FileNotFoundError:
            logger.error("Claude CLI not found - ensure 'claude' is in PATH")
            return f"[{participant['name']} - claude not found]"
        except subprocess.SubprocessError as e:
            logger.error("Failed to invoke agent %s: %s", slug, e)
            return f"[{participant['name']} encountered an error]"

    def record_turn(self, slug: str, message: str, phase: str = ""):
        """Record a turn in the transcript."""
        participant = self.participants[slug]
        self.transcript.append({
            'slug': slug,
            'speaker': participant['name'],
            'role': participant['short_role'],
            'phase': phase,
            'message': message,
            'timestamp': datetime.now().isoformat()
        })

    def print_turn(self, slug: str, message: str):
        """Print a turn to console."""
        participant = self.participants[slug]
        print(f"\n**{participant['name']}:** {message}\n")

    @abstractmethod
    def run(self) -> list[dict]:
        """Run the scenario. Must be implemented by subclasses."""
        pass

    @abstractmethod
    def get_scenario_name(self) -> str:
        """Return the scenario name for transcript header."""
        pass

    def save_transcript(self, filename: str | None = None) -> Path:
        """Save the transcript to a markdown file."""
        date_str = datetime.now().strftime("%Y-%m-%d")

        if not filename:
            scenario_name = self.get_scenario_name().lower().replace(' ', '-')
            names = '-'.join(p['first_name'].lower() for p in self.participants.values())
            filename = f"{scenario_name}-{names}-{date_str}.md"
        elif not filename.endswith('.md'):
            filename = f"{filename}-{date_str}.md"

        filepath = self.transcripts_path / filename

        content = self._build_transcript_markdown()

        with open(filepath, 'w') as f:
            f.write(content)

        print(f"\nTranscript saved: {filepath}")
        return filepath

    def _build_transcript_markdown(self) -> str:
        """Build markdown content for transcript."""
        content = f"""# {self.get_scenario_name()} Transcript

**Date:** {datetime.now().strftime("%Y-%m-%d %H:%M")}

## Participants

| Name | Role |
|------|------|
"""
        for p in self.participants.values():
            content += f"| {p['name']} | {p['short_role']} |\n"

        content += "\n---\n\n## Transcript\n\n"

        current_phase = ""
        for entry in self.transcript:
            if entry.get('phase') and entry['phase'] != current_phase:
                current_phase = entry['phase']
                content += f"\n### {current_phase}\n\n"

            content += f"**{entry['speaker']}:** {entry['message']}\n\n"

        content += "---\n\n*Generated by Engram Scenario Framework*\n"

        return content
