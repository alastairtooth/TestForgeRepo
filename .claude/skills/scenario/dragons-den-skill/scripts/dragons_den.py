#!/usr/bin/env python3
"""
Dragons Den Scenario

Simulates a Dragons Den pitch experience with:
- A pitcher presenting their business/idea
- Multiple dragons asking questions and evaluating
- Individual investment decisions

Usage:
    python3 .claude/skills/scenario/dragons-den-skill/scripts/dragons_den.py \\
        --pitcher emily-hughes-junior-office-administrator \\
        --dragons deborah-meaden-sustainability-investor peter-jones-telecoms-entrepreneur \\
        --pitch "A subscription box for eco-friendly office supplies"

    python3 .claude/skills/scenario/dragons-den-skill/scripts/dragons_den.py \\
        --pitcher daniel-wright-copilot-consultant \\
        --dragons deborah-meaden-sustainability-investor \\
        --pitch-file /path/to/pitch.md \\
        --valuation "500000" \\
        --equity "10"
"""

from __future__ import annotations

import argparse
import sys

from base import BaseScenario


class DragonsDenScenario(BaseScenario):
    """Dragons Den pitch scenario."""

    def __init__(
        self,
        pitcher_slug: str,
        dragon_slugs: list[str],
        pitch: str,
        valuation: str | None = None,
        equity: str | None = None,
        questions_per_dragon: int = 2
    ):
        super().__init__()

        self.pitcher_slug = pitcher_slug
        self.dragon_slugs = dragon_slugs
        self.pitch = pitch
        self.valuation = valuation
        self.equity = equity
        self.questions_per_dragon = questions_per_dragon

        # Load all participants
        print("\nLoading participants...")

        # Load pitcher
        self.participants[pitcher_slug] = self.load_engram(pitcher_slug)
        print(f"  Pitcher: {self.participants[pitcher_slug]['name']}")

        # Load dragons
        for slug in dragon_slugs:
            self.participants[slug] = self.load_engram(slug)
            print(f"  Dragon: {self.participants[slug]['name']}")

    def get_scenario_name(self) -> str:
        return "Dragons Den"

    def get_pitcher(self) -> dict:
        return self.participants[self.pitcher_slug]

    def format_pitch_context(self) -> str:
        """Format the pitch details for prompts."""
        context = f"THE PITCH:\n{self.pitch}"

        if self.valuation and self.equity:
            context += f"\n\nASKING: {self.equity}% equity for £{self.valuation}"
        elif self.valuation:
            context += f"\n\nVALUATION: £{self.valuation}"

        return context

    def run_introduction(self):
        """Pitcher introduces themselves and their pitch."""
        print("\n" + "=" * 60)
        print("PHASE 1: THE PITCH")
        print("=" * 60)

        pitcher = self.get_pitcher()

        ask_details = ""
        if self.valuation and self.equity:
            ask_details = f" You are asking for £{self.valuation} for {self.equity}% equity in your business."

        prompt = f"""You are entering the Dragons Den to pitch your business idea.

{self.format_pitch_context()}

{ask_details}

Introduce yourself, explain your business idea, and make your ask. Be passionate but professional. Keep it to 3-5 sentences - you'll have time to elaborate when the Dragons ask questions."""

        print(f"\n{pitcher['name']} enters the Den...\n")

        response = self.invoke_agent(self.pitcher_slug, prompt)
        self.record_turn(self.pitcher_slug, response, "The Pitch")
        self.print_turn(self.pitcher_slug, response)

    def run_questions(self):
        """Dragons ask questions, pitcher responds."""
        print("\n" + "=" * 60)
        print("PHASE 2: QUESTIONS")
        print("=" * 60)

        pitcher = self.get_pitcher()
        transcript_so_far = self._format_transcript_for_context()

        for round_num in range(self.questions_per_dragon):
            for dragon_slug in self.dragon_slugs:
                dragon = self.participants[dragon_slug]

                # Dragon asks question
                question_prompt = f"""You are a Dragon in Dragons Den, evaluating a pitch.

{self.format_pitch_context()}

TRANSCRIPT SO FAR:
{transcript_so_far}

This is question round {round_num + 1}. Ask {pitcher['name']} a pointed question about their business. Focus on:
- Numbers and financials (margins, turnover, profit)
- Market validation and competition
- Their personal capability to deliver
- Scalability and exit potential

Be direct and challenging but fair. One question only, 1-2 sentences."""

                print(f"\n{dragon['name']} has a question...")

                question = self.invoke_agent(dragon_slug, question_prompt)
                self.record_turn(dragon_slug, question, "Questions")
                self.print_turn(dragon_slug, question)

                transcript_so_far = self._format_transcript_for_context()

                # Pitcher responds
                answer_prompt = f"""You are pitching in Dragons Den.

{self.format_pitch_context()}

TRANSCRIPT SO FAR:
{transcript_so_far}

{dragon['name']} just asked you a question. Answer honestly and confidently. If you don't know something, say so - Dragons respect honesty. Keep your answer to 2-4 sentences."""

                answer = self.invoke_agent(self.pitcher_slug, answer_prompt)
                self.record_turn(self.pitcher_slug, answer, "Questions")
                self.print_turn(self.pitcher_slug, answer)

                transcript_so_far = self._format_transcript_for_context()

    def run_decisions(self):
        """Each dragon makes their investment decision."""
        print("\n" + "=" * 60)
        print("PHASE 3: DECISIONS")
        print("=" * 60)

        self.get_pitcher()
        transcript_so_far = self._format_transcript_for_context()

        decisions = []

        for dragon_slug in self.dragon_slugs:
            dragon = self.participants[dragon_slug]

            decision_prompt = f"""You are a Dragon in Dragons Den, about to make your investment decision.

{self.format_pitch_context()}

FULL TRANSCRIPT:
{transcript_so_far}

Based on everything you've heard, make your decision. You can:
1. INVEST - Make an offer (specify amount and equity, can differ from the ask)
2. DECLINE - Explain why you're out

Consider:
- Does this fit your investment portfolio and expertise?
- Are the numbers realistic?
- Do you believe in this entrepreneur?
- Is the valuation fair?

Give your decision in 2-4 sentences. Be direct - "I'm in" or "I'm out" - then explain briefly."""

            print(f"\n{dragon['name']} is ready to decide...")

            decision = self.invoke_agent(dragon_slug, decision_prompt)
            self.record_turn(dragon_slug, decision, "Decisions")
            self.print_turn(dragon_slug, decision)

            # Track decision
            is_in = any(phrase in decision.lower() for phrase in ["i'm in", "im in", "i am in", "i'll invest", "i will invest", "make you an offer", "i'll offer"])
            decisions.append({
                'dragon': dragon['name'],
                'slug': dragon_slug,
                'invested': is_in,
                'statement': decision
            })

        return decisions

    def run_response(self, decisions: list[dict]):
        """Pitcher responds to offers (if any)."""
        offers = [d for d in decisions if d['invested']]

        if not offers:
            print("\n" + "=" * 60)
            print("NO OFFERS")
            print("=" * 60)

            response_prompt = f"""You just pitched in Dragons Den and unfortunately none of the Dragons invested.

{self.format_pitch_context()}

React briefly to leaving without investment. Stay dignified - thank them for their time and show determination. 1-2 sentences."""

            response = self.invoke_agent(self.pitcher_slug, response_prompt)
            self.record_turn(self.pitcher_slug, response, "Conclusion")
            self.print_turn(self.pitcher_slug, response)

        else:
            print("\n" + "=" * 60)
            print("OFFERS ON THE TABLE")
            print("=" * 60)

            offer_summary = "\n".join([f"- {d['dragon']}: {d['statement']}" for d in offers])

            response_prompt = f"""You just pitched in Dragons Den and received offer(s)!

{self.format_pitch_context()}

OFFERS:
{offer_summary}

Respond to the offer(s). You can accept, negotiate, or if multiple offers, choose between them. Be gracious but business-minded. 2-3 sentences."""

            response = self.invoke_agent(self.pitcher_slug, response_prompt)
            self.record_turn(self.pitcher_slug, response, "Conclusion")
            self.print_turn(self.pitcher_slug, response)

    def _format_transcript_for_context(self) -> str:
        """Format transcript for agent context."""
        if not self.transcript:
            return "(No conversation yet)"

        lines = []
        for entry in self.transcript:
            lines.append(f"**{entry['speaker']}:** {entry['message']}")
        return "\n\n".join(lines)

    def run(self) -> list[dict]:
        """Run the full Dragons Den scenario."""
        pitcher = self.get_pitcher()
        dragon_names = [self.participants[s]['name'] for s in self.dragon_slugs]

        print("\n" + "=" * 60)
        print("DRAGONS DEN")
        print("=" * 60)
        print(f"\nPitcher: {pitcher['name']} ({pitcher['short_role']})")
        print(f"Dragons: {', '.join(dragon_names)}")
        print(f"\nPitch: {self.pitch[:100]}{'...' if len(self.pitch) > 100 else ''}")
        if self.valuation and self.equity:
            print(f"Ask: {self.equity}% for £{self.valuation}")

        # Run phases
        self.run_introduction()
        self.run_questions()
        decisions = self.run_decisions()
        self.run_response(decisions)

        print("\n" + "=" * 60)
        print("END OF PITCH")
        print("=" * 60)

        # Summary
        invested = [d['dragon'] for d in decisions if d['invested']]
        declined = [d['dragon'] for d in decisions if not d['invested']]

        print(f"\nInvested: {', '.join(invested) if invested else 'None'}")
        print(f"Declined: {', '.join(declined) if declined else 'None'}")

        return self.transcript


def main():
    parser = argparse.ArgumentParser(
        description="Run a Dragons Den pitch scenario.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 .claude/skills/scenario/dragons-den-skill/scripts/dragons_den.py \\
      --pitcher emily-hughes-junior-office-administrator \\
      --dragons deborah-meaden-sustainability-investor theo-paphitis-retail-entrepreneur \\
      --pitch "A subscription service for sustainable office supplies"

  python3 .claude/skills/scenario/dragons-den-skill/scripts/dragons_den.py \\
      --pitcher daniel-wright-copilot-consultant \\
      --dragons peter-jones-telecoms-entrepreneur \\
      --pitch-file pitch.md \\
      --valuation 250000 --equity 15
        """
    )

    parser.add_argument("--pitcher", required=True,
                        help="Slug of the pitcher engram")
    parser.add_argument("--dragons", nargs='+', required=True,
                        help="Slugs of the dragon engrams (1-5)")
    parser.add_argument("--pitch", type=str,
                        help="The pitch/business idea (text)")
    parser.add_argument("--pitch-file", type=str,
                        help="Path to a file containing the pitch")
    parser.add_argument("--valuation", type=str,
                        help="Company valuation in GBP (e.g., 500000)")
    parser.add_argument("--equity", type=str,
                        help="Equity percentage offered (e.g., 10)")
    parser.add_argument("--questions", type=int, default=2,
                        help="Question rounds per dragon (default: 2)")
    parser.add_argument("--output", type=str,
                        help="Custom filename for transcript")

    args = parser.parse_args()

    # Get pitch content
    if args.pitch_file:
        with open(args.pitch_file) as f:
            pitch = f.read()
    elif args.pitch:
        pitch = args.pitch
    else:
        parser.error("Either --pitch or --pitch-file is required")

    # Validate dragon count
    if len(args.dragons) > 5:
        parser.error("Maximum 5 dragons allowed")

    # Run scenario
    scenario = DragonsDenScenario(
        pitcher_slug=args.pitcher,
        dragon_slugs=args.dragons,
        pitch=pitch,
        valuation=args.valuation,
        equity=args.equity,
        questions_per_dragon=args.questions
    )

    try:
        scenario.run()
        scenario.save_transcript(args.output)
    except KeyboardInterrupt:
        print("\n\nScenario interrupted")
        if scenario.transcript:
            scenario.save_transcript(args.output or "interrupted")
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
