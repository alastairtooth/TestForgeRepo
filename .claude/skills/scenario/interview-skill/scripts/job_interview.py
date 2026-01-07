#!/usr/bin/env python3
"""
Job Interview Scenario

Simulates a job interview with:
- One or more interviewers
- A candidate
- Structured phases: intro, competency questions, technical/role questions, candidate questions, close

Usage:
    python3 .claude/skills/scenario/interview-skill/scripts/job_interview.py \\
        --candidate emily-hughes-junior-office-administrator \\
        --interviewers helen-cannon-fractional-cpo \\
        --role "Product Manager" \\
        --company "TechStartup Ltd"

    python3 .claude/skills/scenario/interview-skill/scripts/job_interview.py \\
        --candidate daniel-wright-copilot-consultant \\
        --interviewers david-smith-engineering-leader paul-smith-cio \\
        --role-file job_description.md
"""

from __future__ import annotations

import argparse
import sys

from base import BaseScenario


class JobInterviewScenario(BaseScenario):
    """Job interview scenario with structured phases."""

    def __init__(
        self,
        candidate_slug: str,
        interviewer_slugs: list[str],
        role: str,
        company: str | None = None,
        num_questions: int = 4
    ):
        super().__init__()

        self.candidate_slug = candidate_slug
        self.interviewer_slugs = interviewer_slugs
        self.role = role
        self.company = company or "the company"
        self.num_questions = num_questions

        # Load participants
        print("\nLoading participants...")

        # Load candidate
        self.participants[candidate_slug] = self.load_engram(candidate_slug)
        print(f"  Candidate: {self.participants[candidate_slug]['name']}")

        # Load interviewers
        for slug in interviewer_slugs:
            self.participants[slug] = self.load_engram(slug)
            print(f"  Interviewer: {self.participants[slug]['name']}")

    def get_scenario_name(self) -> str:
        return "Job Interview"

    def get_candidate(self) -> dict:
        return self.participants[self.candidate_slug]

    def _format_transcript_for_context(self) -> str:
        """Format transcript for agent context."""
        if not self.transcript:
            return "(Interview just starting)"

        lines = []
        for entry in self.transcript:
            lines.append(f"**{entry['speaker']}:** {entry['message']}")
        return "\n\n".join(lines)

    def run_introduction(self):
        """Interviewer introduces themselves and the role."""
        print("\n" + "=" * 60)
        print("PHASE 1: INTRODUCTION")
        print("=" * 60)

        lead_interviewer_slug = self.interviewer_slugs[0]
        lead_interviewer = self.participants[lead_interviewer_slug]
        candidate = self.get_candidate()

        # Interviewer intro
        intro_prompt = f"""You are conducting a job interview for the role of {self.role} at {self.company}.

The candidate is {candidate['name']}.

Welcome them, briefly introduce yourself and your role at the company, and explain the interview format. Keep it warm but professional. 2-3 sentences."""

        print(f"\n{lead_interviewer['name']} welcomes the candidate...\n")

        response = self.invoke_agent(lead_interviewer_slug, intro_prompt)
        self.record_turn(lead_interviewer_slug, response, "Introduction")
        self.print_turn(lead_interviewer_slug, response)

        # Candidate intro
        candidate_intro_prompt = f"""You are in a job interview for the role of {self.role} at {self.company}.

TRANSCRIPT SO FAR:
{self._format_transcript_for_context()}

The interviewer just welcomed you. Briefly introduce yourself and express your interest in the role. Be professional but personable. 2-3 sentences."""

        response = self.invoke_agent(self.candidate_slug, candidate_intro_prompt)
        self.record_turn(self.candidate_slug, response, "Introduction")
        self.print_turn(self.candidate_slug, response)

    def run_questions(self):
        """Interviewers ask questions, candidate responds."""
        print("\n" + "=" * 60)
        print("PHASE 2: INTERVIEW QUESTIONS")
        print("=" * 60)

        candidate = self.get_candidate()

        question_types = [
            "competency question about handling a challenging situation",
            "question about their relevant experience and skills",
            "question about how they would approach a specific scenario in the role",
            "question about their career goals and motivation for this role"
        ]

        for i in range(self.num_questions):
            # Rotate through interviewers
            interviewer_slug = self.interviewer_slugs[i % len(self.interviewer_slugs)]
            interviewer = self.participants[interviewer_slug]

            question_type = question_types[i % len(question_types)]

            # Interviewer asks question
            question_prompt = f"""You are interviewing {candidate['name']} for the role of {self.role} at {self.company}.

TRANSCRIPT SO FAR:
{self._format_transcript_for_context()}

Ask a {question_type}. Make it relevant to the role and the candidate's background. One clear question, 1-2 sentences."""

            print(f"\n{interviewer['name']} asks...")

            question = self.invoke_agent(interviewer_slug, question_prompt)
            self.record_turn(interviewer_slug, question, "Interview Questions")
            self.print_turn(interviewer_slug, question)

            # Candidate responds
            answer_prompt = f"""You are in a job interview for the role of {self.role} at {self.company}.

TRANSCRIPT SO FAR:
{self._format_transcript_for_context()}

Answer the interviewer's question thoughtfully. Draw on your actual experience and skills. Be specific with examples where relevant. 3-5 sentences."""

            response = self.invoke_agent(self.candidate_slug, answer_prompt)
            self.record_turn(self.candidate_slug, response, "Interview Questions")
            self.print_turn(self.candidate_slug, response)

    def run_candidate_questions(self):
        """Candidate asks questions about the role/company."""
        print("\n" + "=" * 60)
        print("PHASE 3: CANDIDATE QUESTIONS")
        print("=" * 60)

        lead_interviewer_slug = self.interviewer_slugs[0]
        self.participants[lead_interviewer_slug]
        candidate = self.get_candidate()

        # Interviewer prompts for questions
        prompt_prompt = f"""You are interviewing {candidate['name']} for the role of {self.role}.

TRANSCRIPT SO FAR:
{self._format_transcript_for_context()}

The interview questions are complete. Invite the candidate to ask any questions they have about the role or company. One sentence."""

        response = self.invoke_agent(lead_interviewer_slug, prompt_prompt)
        self.record_turn(lead_interviewer_slug, response, "Candidate Questions")
        self.print_turn(lead_interviewer_slug, response)

        # Candidate asks questions
        candidate_q_prompt = f"""You are in a job interview for the role of {self.role} at {self.company}.

TRANSCRIPT SO FAR:
{self._format_transcript_for_context()}

The interviewer has invited you to ask questions. Ask 1-2 thoughtful questions that show your genuine interest in the role and help you understand if it's the right fit. Avoid questions about salary at this stage."""

        response = self.invoke_agent(self.candidate_slug, candidate_q_prompt)
        self.record_turn(self.candidate_slug, response, "Candidate Questions")
        self.print_turn(self.candidate_slug, response)

        # Interviewer answers
        answer_prompt = f"""You are interviewing for the role of {self.role} at {self.company}.

TRANSCRIPT SO FAR:
{self._format_transcript_for_context()}

Answer the candidate's questions honestly and informatively. 2-4 sentences."""

        response = self.invoke_agent(lead_interviewer_slug, answer_prompt)
        self.record_turn(lead_interviewer_slug, response, "Candidate Questions")
        self.print_turn(lead_interviewer_slug, response)

    def run_close(self):
        """Close the interview."""
        print("\n" + "=" * 60)
        print("PHASE 4: CLOSE")
        print("=" * 60)

        lead_interviewer_slug = self.interviewer_slugs[0]
        self.participants[lead_interviewer_slug]
        candidate = self.get_candidate()

        # Interviewer closes
        close_prompt = f"""You are concluding the interview with {candidate['name']} for the role of {self.role}.

TRANSCRIPT SO FAR:
{self._format_transcript_for_context()}

Thank them for their time, explain the next steps in the process, and close professionally. 2-3 sentences."""

        response = self.invoke_agent(lead_interviewer_slug, close_prompt)
        self.record_turn(lead_interviewer_slug, response, "Close")
        self.print_turn(lead_interviewer_slug, response)

        # Candidate thanks
        thanks_prompt = f"""You have just completed a job interview for the role of {self.role} at {self.company}.

TRANSCRIPT SO FAR:
{self._format_transcript_for_context()}

Thank the interviewer(s) for their time and express your continued interest. Keep it brief and professional. 1-2 sentences."""

        response = self.invoke_agent(self.candidate_slug, thanks_prompt)
        self.record_turn(self.candidate_slug, response, "Close")
        self.print_turn(self.candidate_slug, response)

    def run_debrief(self) -> dict:
        """Interviewers debrief on the candidate (not visible to candidate)."""
        print("\n" + "=" * 60)
        print("PHASE 5: INTERVIEWER DEBRIEF (Internal)")
        print("=" * 60)

        candidate = self.get_candidate()
        assessments = []

        for interviewer_slug in self.interviewer_slugs:
            interviewer = self.participants[interviewer_slug]

            debrief_prompt = f"""You just interviewed {candidate['name']} for the role of {self.role}.

FULL INTERVIEW TRANSCRIPT:
{self._format_transcript_for_context()}

Give your honest assessment of the candidate. Consider:
- Strengths you observed
- Concerns or gaps
- Overall recommendation (hire, maybe, no)

Be direct and specific. 3-4 sentences."""

            print(f"\n{interviewer['name']}'s assessment...")

            assessment = self.invoke_agent(interviewer_slug, debrief_prompt)
            self.record_turn(interviewer_slug, assessment, "Debrief (Internal)")
            self.print_turn(interviewer_slug, assessment)

            assessments.append({
                'interviewer': interviewer['name'],
                'assessment': assessment
            })

        return assessments

    def run(self) -> list[dict]:
        """Run the full interview scenario."""
        candidate = self.get_candidate()
        interviewer_names = [self.participants[s]['name'] for s in self.interviewer_slugs]

        print("\n" + "=" * 60)
        print("JOB INTERVIEW")
        print("=" * 60)
        print(f"\nRole: {self.role}")
        print(f"Company: {self.company}")
        print(f"Candidate: {candidate['name']} ({candidate['short_role']})")
        print(f"Interviewers: {', '.join(interviewer_names)}")

        # Run phases
        self.run_introduction()
        self.run_questions()
        self.run_candidate_questions()
        self.run_close()
        self.run_debrief()

        print("\n" + "=" * 60)
        print("END OF INTERVIEW")
        print("=" * 60)

        return self.transcript


def main():
    parser = argparse.ArgumentParser(
        description="Run a job interview scenario.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 .claude/skills/scenario/interview-skill/scripts/job_interview.py \\
      --candidate emily-hughes-junior-office-administrator \\
      --interviewers helen-cannon-fractional-cpo \\
      --role "Junior Product Manager" \\
      --company "TechCorp"

  python3 .claude/skills/scenario/interview-skill/scripts/job_interview.py \\
      --candidate daniel-wright-copilot-consultant \\
      --interviewers david-smith-engineering-leader paul-smith-cio \\
      --role-file senior_engineer_jd.md
        """
    )

    parser.add_argument("--candidate", required=True,
                        help="Slug of the candidate engram")
    parser.add_argument("--interviewers", nargs='+', required=True,
                        help="Slugs of the interviewer engrams")
    parser.add_argument("--role", type=str,
                        help="Job role title")
    parser.add_argument("--role-file", type=str,
                        help="Path to a file containing the job description")
    parser.add_argument("--company", type=str, default="the company",
                        help="Company name")
    parser.add_argument("--questions", type=int, default=4,
                        help="Number of interview questions (default: 4)")
    parser.add_argument("--output", type=str,
                        help="Custom filename for transcript")

    args = parser.parse_args()

    # Get role content
    if args.role_file:
        with open(args.role_file) as f:
            role = f.read()
    elif args.role:
        role = args.role
    else:
        parser.error("Either --role or --role-file is required")

    # Run scenario
    scenario = JobInterviewScenario(
        candidate_slug=args.candidate,
        interviewer_slugs=args.interviewers,
        role=role,
        company=args.company,
        num_questions=args.questions
    )

    try:
        scenario.run()
        scenario.save_transcript(args.output)
    except KeyboardInterrupt:
        print("\n\nInterview interrupted")
        if scenario.transcript:
            scenario.save_transcript(args.output or "interrupted")
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
