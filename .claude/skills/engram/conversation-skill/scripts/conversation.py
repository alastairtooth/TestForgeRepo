#!/usr/bin/env python3
"""
Engram Conversation Orchestrator

Runs multi-agent conversations with natural turn-taking.
Each agent is spawned as a separate instance, maintaining sovereign context.
Transcripts are saved to library/transcripts/.

Usage:
    python3 scripts/conversation.py --slugs slug1 slug2 slug3 --topic "Discussion topic"
    python3 scripts/conversation.py --slugs slug1 slug2  # Random topic based on participants
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

# .claude/skills/engram/conversation-skill/scripts -> ... -> root (6 levels)
SKILL_DIR = Path(__file__).parent.parent  # .claude/skills/engram/conversation-skill/
PROJECT_ROOT = SKILL_DIR.parent.parent.parent.parent  # project root
sys.path.insert(0, str(PROJECT_ROOT))

# Timeout for agent calls (seconds)
AGENT_TIMEOUT = 120


class ConversationOrchestrator:
    """Orchestrates multi-agent conversations with natural turn-taking."""

    def __init__(self, slugs: list[str], topic: str | None = None, max_turns: int = 10):
        """Initialize the conversation orchestrator.

        Args:
            slugs: List of engram slugs to participate
            topic: Discussion topic (auto-generated if not provided)
            max_turns: Maximum conversation turns
        """
        self.slugs = slugs
        self.topic = topic
        self.max_turns = max_turns
        self.transcript: list[dict] = []
        self.participants: dict[str, dict] = {}  # slug -> engram data
        self.library_path = PROJECT_ROOT / "library" / "engrams"
        self.transcripts_path = PROJECT_ROOT / "library" / "transcripts"
        self.system_prompt_path = PROJECT_ROOT / "framework" / "system" / "system-prompt.md"

        # Ensure transcripts directory exists
        self.transcripts_path.mkdir(parents=True, exist_ok=True)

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

    def load_participants(self):
        """Load all participant engrams and extract key info."""
        print(f"\n📋 Loading {len(self.slugs)} participants...")

        for slug in self.slugs:
            try:
                path = self.resolve_engram_path(slug)
                with open(path) as f:
                    data = json.load(f)

                # Extract useful info
                name = data.get('name', slug)
                short_role = data.get('short_role', 'Participant')

                self.participants[slug] = {
                    'name': name,
                    'short_role': short_role,
                    'first_name': name.split()[0] if name else slug,
                    'path': str(path),
                    'data': data
                }
                print(f"  ✓ {name} ({short_role})")

            except Exception as e:
                print(f"  ✗ Failed to load {slug}: {e}", file=sys.stderr)
                raise

    def generate_topic(self) -> str:
        """Generate a topic based on participants' expertise."""
        if self.topic:
            return self.topic

        # Extract domains from participants
        domains = []
        for p in self.participants.values():
            data = p['data']
            if 'knowledge_topology' in data:
                kt = data['knowledge_topology']
                if isinstance(kt.get('deep_knowledge'), list):
                    domains.extend(kt['deep_knowledge'][:2])
                elif isinstance(kt.get('domain_mastery'), dict):
                    domains.extend(list(kt['domain_mastery'].get('deep_knowledge', []))[:2])

        if domains:
            # Pick intersection or interesting combination
            topic = f"How {domains[0]} connects to their personal experiences and worldview"
        else:
            topic = "Their perspectives on life, work, and what matters most to them"

        print(f"\n🎲 Generated topic: {topic}")
        return topic

    def format_transcript_for_context(self) -> str:
        """Format the conversation so far for agent context."""
        if not self.transcript:
            return ""

        lines = []
        for entry in self.transcript:
            speaker = entry['speaker']
            message = entry['message']
            lines.append(f"**{speaker}:** {message}")

        return "\n\n".join(lines)

    def identify_next_speaker(self, last_message: str, last_speaker_slug: str) -> str:
        """Parse the last message to identify who should speak next."""
        self.participants[last_speaker_slug]

        # Check if someone was directly addressed
        for slug, p in self.participants.items():
            if slug == last_speaker_slug:
                continue

            # Check for name mentions
            name = p['name']
            first_name = p['first_name']

            # Look for direct address patterns
            patterns = [
                rf'\b{first_name}\b',  # First name
                rf'\b{name}\b',  # Full name
                rf'@{first_name}',  # @mention style
            ]

            for pattern in patterns:
                if re.search(pattern, last_message, re.IGNORECASE):
                    return slug

        # Check for question directed at group - pick someone who hasn't spoken recently
        if '?' in last_message:
            # Find who spoke least recently (excluding last speaker)
            for slug in self.slugs:
                if slug != last_speaker_slug:
                    # Check if they spoke in last 2 turns
                    recent_speakers = [t['slug'] for t in self.transcript[-2:]] if len(self.transcript) >= 2 else []
                    if slug not in recent_speakers:
                        return slug

        # Default: round-robin to next person
        current_idx = self.slugs.index(last_speaker_slug)
        next_idx = (current_idx + 1) % len(self.slugs)
        return self.slugs[next_idx]

    def invoke_agent(self, slug: str, context_message: str) -> str:
        """Invoke an engram agent and get their response.

        Args:
            slug: Engram slug to invoke
            context_message: Context/prompt for the agent

        Returns:
            Agent response string or error message
        """
        participant = self.participants[slug]
        engram_path = participant['path']

        # Build the prompt for the agent using INSTANTIATION CONTEXT
        transcript_context = self.format_transcript_for_context()

        prompt = f"""INSTANTIATION CONTEXT:
  engram_path: {engram_path}
  reality_path: default
  files_path: framework/instantiation/files.md
  audit_mode: OFF

---

CONVERSATION CONTEXT:
You are in a group discussion about: {self.topic}

Other participants: {', '.join(p['name'] for s, p in self.participants.items() if s != slug)}

TRANSCRIPT SO FAR:
{transcript_context if transcript_context else "(Conversation is just starting)"}

{context_message}

Respond in character. Keep your response concise (2-4 sentences). If addressing someone specific, use their name. Do not narrate actions - just speak directly."""

        # Use subprocess to call claude with the engram agent
        try:
            result = subprocess.run(
                ['claude', '-p', prompt, '--agent', 'engram', '--output-format', 'text'],
                capture_output=True,
                text=True,
                timeout=AGENT_TIMEOUT
            )

            if result.returncode != 0:
                logger.warning("Agent error for %s: %s", slug, result.stderr)
                return f"[{participant['name']} did not respond]"

            # Clean up the response
            response = result.stdout.strip()

            # Remove any meta-commentary or action descriptions
            response = re.sub(r'^\*.*?\*\s*', '', response)  # Remove *actions*
            response = re.sub(r'\[.*?\]\s*', '', response)   # Remove [notes]

            return response

        except subprocess.TimeoutExpired:
            logger.warning("Agent %s timed out after %d seconds", slug, AGENT_TIMEOUT)
            return f"[{participant['name']} timed out]"
        except FileNotFoundError:
            logger.error("Claude CLI not found - ensure 'claude' is in PATH")
            return f"[{participant['name']} - claude not found]"
        except subprocess.SubprocessError as e:
            logger.error("Failed to invoke agent %s: %s", slug, e)
            return f"[{participant['name']} encountered an error]"

    def run_conversation(self):
        """Run the full conversation."""
        print(f"\n{'='*60}")
        print("🎭 ENGRAM CONVERSATION")
        print(f"{'='*60}")

        # Load participants
        self.load_participants()

        # Set topic
        self.topic = self.generate_topic()
        print(f"\n📌 Topic: {self.topic}")
        print(f"👥 Participants: {', '.join(p['name'] for p in self.participants.values())}")
        print(f"🔄 Max turns: {self.max_turns}")
        print(f"\n{'='*60}\n")

        # Opening: First participant introduces the topic
        current_speaker = self.slugs[0]
        context = f"You are starting the conversation. Introduce yourself briefly and open the discussion on the topic: {self.topic}"

        for turn in range(self.max_turns):
            speaker = self.participants[current_speaker]
            print(f"🎤 Turn {turn + 1}: {speaker['name']} speaking...")

            # Get response
            response = self.invoke_agent(current_speaker, context)

            # Record in transcript
            self.transcript.append({
                'turn': turn + 1,
                'slug': current_speaker,
                'speaker': speaker['name'],
                'role': speaker['short_role'],
                'message': response
            })

            # Display
            print(f"\n**{speaker['name']}:** {response}\n")

            # Determine next speaker
            next_speaker = self.identify_next_speaker(response, current_speaker)

            # Set context for next turn
            if turn < self.max_turns - 2:
                context = "Continue the conversation naturally. Respond to what was just said."
            elif turn == self.max_turns - 2:
                context = "The conversation is wrapping up. Offer a concluding thought."
            else:
                context = "Conclude the conversation briefly."

            current_speaker = next_speaker

        print(f"\n{'='*60}")
        print("✅ Conversation complete")
        print(f"{'='*60}\n")

        return self.transcript

    def save_transcript(self, description: str | None = None) -> Path:
        """Save the transcript to a markdown file."""
        date_str = datetime.now().strftime("%Y-%m-%d")

        if description:
            # Sanitize description for filename
            safe_desc = re.sub(r'[^\w\s-]', '', description).strip().replace(' ', '_').lower()
            filename = f"{safe_desc}-{date_str}.md"
        else:
            # Use participant names
            names = '-'.join(p['first_name'].lower() for p in self.participants.values())
            filename = f"{names}-{date_str}.md"

        filepath = self.transcripts_path / filename

        # Build markdown content
        content = f"""# Conversation Transcript

**Date:** {datetime.now().strftime("%Y-%m-%d %H:%M")}
**Topic:** {self.topic}

## Participants

| Name | Role |
|------|------|
"""
        for p in self.participants.values():
            content += f"| {p['name']} | {p['short_role']} |\n"

        content += "\n---\n\n## Transcript\n\n"

        for entry in self.transcript:
            content += f"**{entry['speaker']}:** {entry['message']}\n\n"

        content += "---\n\n*Generated by Engram Conversation Orchestrator*\n"

        # Write file
        with open(filepath, 'w') as f:
            f.write(content)

        print(f"📝 Transcript saved: {filepath}")
        return filepath


def main():
    parser = argparse.ArgumentParser(
        description="Run multi-agent conversations between engrams.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 scripts/conversation.py --slugs theo-paphitis-retail-entrepreneur daniel-wright-copilot-consultant --topic "AI in retail"
  python3 scripts/conversation.py --slugs spock kirk --turns 8
  python3 scripts/conversation.py --slugs maya-patel stephen-lewis --description "product-strategy-debate"
        """
    )
    parser.add_argument("--slugs", nargs='+', required=True,
                        help="List of engram slugs (minimum 2)")
    parser.add_argument("--topic", type=str, default=None,
                        help="Discussion topic (optional - will generate if not provided)")
    parser.add_argument("--turns", type=int, default=8,
                        help="Maximum conversation turns (default: 8)")
    parser.add_argument("--description", type=str, default=None,
                        help="Description for transcript filename")

    args = parser.parse_args()

    if len(args.slugs) < 2:
        parser.error("Need at least 2 participants for a conversation")

    # Run conversation
    orchestrator = ConversationOrchestrator(
        slugs=args.slugs,
        topic=args.topic,
        max_turns=args.turns
    )

    try:
        orchestrator.run_conversation()
        orchestrator.save_transcript(args.description)
    except KeyboardInterrupt:
        print("\n\n⚠ Conversation interrupted")
        if orchestrator.transcript:
            orchestrator.save_transcript(args.description or "interrupted")
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
