#!/usr/bin/env python3
"""
User Manual Generator (Library Skill)

Takes psychometric test results (JSON) and an engram, then writes:
1. [slug]-psychometrics.json to the library
2. [slug]-user-manual.md to the library

Usage:
    python3 user_manual.py --engram vera-montrose --metrics '{"tests": {...}}'
    python3 user_manual.py --engram vera-montrose --metrics-file /path/to/results.json
    cat results.json | python3 user_manual.py --engram vera-montrose --metrics-stdin

The engram can be specified by slug, name, or path.
"""

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# Add parent paths for imports
# scripts/user_manual.py -> user-manual-skill/ -> library/ -> skills/ -> .claude/ -> engram-framework/
SKILL_PATH = Path(__file__).resolve().parent.parent
FRAMEWORK_ROOT = SKILL_PATH.parent.parent.parent.parent
sys.path.insert(0, str(FRAMEWORK_ROOT))
from scripts.lib.config import get_model, get_openrouter_key  # noqa: E402
from scripts.lib.http_client import APIError, get_session  # noqa: E402

# Path to psychometric test runner
PSYCHOMETRIC_SCRIPT = FRAMEWORK_ROOT / ".claude" / "skills" / "engram" / "psychometric-skill" / "scripts" / "psychometric.py"

LIBRARY_PATH = FRAMEWORK_ROOT / "library" / "engrams"
TEMPLATE_PATH = SKILL_PATH / "templates" / "user-manual-template.md"


# ============================================================================
# Reference Data
# ============================================================================

ENNEAGRAM_DATA = {
    1: {"name": "The Reformer", "motivation": "Driven by need for integrity and correctness; strives to improve self and world; fears being corrupt or defective"},
    2: {"name": "The Helper", "motivation": "Driven by need to be loved and appreciated; expresses care through service; fears being unwanted or unworthy"},
    3: {"name": "The Achiever", "motivation": "Driven by need for success and validation; adapts to succeed; fears being worthless or without value"},
    4: {"name": "The Individualist", "motivation": "Driven by need for identity and significance; seeks authentic self-expression; fears having no personal meaning"},
    5: {"name": "The Investigator", "motivation": "Driven by need to understand and be capable; conserves resources; fears being helpless or incompetent"},
    6: {"name": "The Loyalist", "motivation": "Driven by need for security and support; vigilant about threats; fears being without guidance or abandoned"},
    7: {"name": "The Enthusiast", "motivation": "Driven by need for freedom and happiness; seeks stimulation; fears being deprived or trapped in pain"},
    8: {"name": "The Challenger", "motivation": "Driven by need to protect self and control environment; asserts power; fears being harmed or controlled"},
    9: {"name": "The Peacemaker", "motivation": "Driven by need for harmony and stability; merges with others; fears conflict and separation"},
}

WING_MODIFIERS = {
    (1, 2): "with Helper wing; adds warmth and interpersonal focus to perfectionism",
    (1, 9): "with Peacemaker wing; tempers criticism with patience and acceptance",
    (2, 1): "with Reformer wing; adds principled edge to helpfulness",
    (2, 3): "with Achiever wing; more ambitious and image-conscious in helping",
    (3, 2): "with Helper wing; success orientation balanced with genuine care for others",
    (3, 4): "with Individualist wing; adds depth and authenticity to achievement drive",
    (4, 3): "with Achiever wing; more driven to produce and succeed",
    (4, 5): "with Investigator wing; adds intellectual depth to emotional intensity",
    (5, 4): "with Individualist wing; more emotionally aware and creative",
    (5, 6): "with Loyalist wing; more collaborative and security-oriented",
    (6, 5): "with Investigator wing; more analytical and withdrawn under stress",
    (6, 7): "with Enthusiast wing; more optimistic and adventurous",
    (7, 6): "with Loyalist wing; more grounded and relationship-focused",
    (7, 8): "with Challenger wing; more assertive and direct",
    (8, 7): "with Enthusiast wing; more playful and adventurous",
    (8, 9): "with Peacemaker wing; power tempered with patience",
    (9, 8): "with Challenger wing; more assertive when needed",
    (9, 1): "with Reformer wing; more principled and discerning",
}

MBTI_DATA = {
    "INTJ": {"name": "The Architect", "pattern": "Introverted intuition with extraverted thinking; strategic, independent, driven to implement vision; sees patterns and builds systems"},
    "INTP": {"name": "The Logician", "pattern": "Introverted thinking with extraverted intuition; analytical, objective, seeks to understand underlying principles; values precision"},
    "ENTJ": {"name": "The Commander", "pattern": "Extraverted thinking with introverted intuition; decisive, ambitious, natural leader; organises people and resources toward goals"},
    "ENTP": {"name": "The Debater", "pattern": "Extraverted intuition with introverted thinking; innovative, strategic, enjoys intellectual challenge; questions everything"},
    "INFJ": {"name": "The Advocate", "pattern": "Introverted intuition with extraverted feeling; insightful, principled, seeks meaning; driven to help others realise potential"},
    "INFP": {"name": "The Mediator", "pattern": "Introverted feeling with extraverted intuition; idealistic, empathetic, values authenticity; guided by inner values"},
    "ENFJ": {"name": "The Protagonist", "pattern": "Extraverted feeling with introverted intuition; charismatic, empathetic, natural mentor; inspires and develops others"},
    "ENFP": {"name": "The Campaigner", "pattern": "Extraverted intuition with introverted feeling; enthusiastic, creative, sees possibilities; connects ideas and people"},
    "ISTJ": {"name": "The Logistician", "pattern": "Introverted sensing with extraverted thinking; dependable, thorough, values tradition; methodical and detail-oriented"},
    "ISFJ": {"name": "The Defender", "pattern": "Introverted sensing with extraverted feeling; loyal, practical, supportive; protects and serves those they care about"},
    "ESTJ": {"name": "The Executive", "pattern": "Extraverted thinking with introverted sensing; organised, decisive, values order; natural administrator and enforcer"},
    "ESFJ": {"name": "The Consul", "pattern": "Extraverted feeling with introverted sensing; caring, social, values harmony; creates community and supports others"},
    "ISTP": {"name": "The Virtuoso", "pattern": "Introverted thinking with extraverted sensing; analytical, adaptable, hands-on problem solver; values efficiency"},
    "ISFP": {"name": "The Adventurer", "pattern": "Introverted feeling with extraverted sensing; gentle, sensitive, lives in the moment; expresses values through action"},
    "ESTP": {"name": "The Entrepreneur", "pattern": "Extraverted sensing with introverted thinking; energetic, pragmatic, action-oriented; thrives on challenge and risk"},
    "ESFP": {"name": "The Entertainer", "pattern": "Extraverted sensing with introverted feeling; spontaneous, energetic, loves life; brings joy and connection to others"},
}

CLIFTON_DATA = {
    "Achiever": {"domain": "Executing", "desc": "Driven by constant need for achievement; works hard and finds satisfaction in productivity"},
    "Activator": {"domain": "Influencing", "desc": "Impatient for action; turns thoughts into immediate activity; 'when can we start?'"},
    "Adaptability": {"domain": "Relationship Building", "desc": "Lives in the moment; responds flexibly to demands as they come"},
    "Analytical": {"domain": "Strategic Thinking", "desc": "Searches for reasons and causes; thinks about factors that affect situations"},
    "Arranger": {"domain": "Executing", "desc": "Organises complexity; enjoys coordinating many variables for optimal results"},
    "Belief": {"domain": "Executing", "desc": "Core values that provide purpose; work must align with what matters"},
    "Command": {"domain": "Influencing", "desc": "Takes charge; not intimidated by confrontation; presence and decisiveness"},
    "Communication": {"domain": "Influencing", "desc": "Finds it easy to put thoughts into words; good conversationalist and presenter"},
    "Competition": {"domain": "Influencing", "desc": "Measures progress against others' performance; strives to win"},
    "Connectedness": {"domain": "Relationship Building", "desc": "Faith in links between all things; believes in few coincidences"},
    "Consistency": {"domain": "Executing", "desc": "Treats people the same; values clear rules and procedures"},
    "Context": {"domain": "Strategic Thinking", "desc": "Enjoys thinking about the past; understands present by researching history"},
    "Deliberative": {"domain": "Executing", "desc": "Takes serious care in decisions; anticipates obstacles; private"},
    "Developer": {"domain": "Relationship Building", "desc": "Recognises and cultivates potential in others; sees small improvements"},
    "Discipline": {"domain": "Executing", "desc": "Creates structure and routine; values predictability and organisation"},
    "Empathy": {"domain": "Relationship Building", "desc": "Senses emotions of those around; can feel what others feel"},
    "Focus": {"domain": "Executing", "desc": "Takes direction, follows through, makes corrections; prioritises and acts"},
    "Futuristic": {"domain": "Strategic Thinking", "desc": "Inspired by the future; energises others with visions of what could be"},
    "Harmony": {"domain": "Relationship Building", "desc": "Looks for consensus; seeks areas of agreement; minimal conflict"},
    "Ideation": {"domain": "Strategic Thinking", "desc": "Fascinated by ideas; finds connections between unrelated phenomena"},
    "Includer": {"domain": "Relationship Building", "desc": "Accepts others; shows awareness of those who feel left out; stretches the circle"},
    "Individualization": {"domain": "Relationship Building", "desc": "Intrigued by unique qualities of each person; impatient with generalisations"},
    "Input": {"domain": "Strategic Thinking", "desc": "Craves to know more; collects and archives information or things"},
    "Intellection": {"domain": "Strategic Thinking", "desc": "Characterised by intellectual activity; introspective; enjoys thinking"},
    "Learner": {"domain": "Strategic Thinking", "desc": "Great desire to learn and continuously improve; process of learning excites"},
    "Maximizer": {"domain": "Influencing", "desc": "Focuses on strengths; stimulated by excellence; seeks to transform good to superb"},
    "Positivity": {"domain": "Relationship Building", "desc": "Contagious enthusiasm; upbeat; gets others excited about what they will do"},
    "Relator": {"domain": "Relationship Building", "desc": "Enjoys close relationships with others; finds deep satisfaction in working with friends"},
    "Responsibility": {"domain": "Executing", "desc": "Takes psychological ownership of commitments; emotionally bound to follow through"},
    "Restorative": {"domain": "Executing", "desc": "Energised by solving problems; drawn to fixing what's broken"},
    "Self-Assurance": {"domain": "Influencing", "desc": "Feels confident in ability to manage own life; inner compass"},
    "Significance": {"domain": "Influencing", "desc": "Wants to be important in others' eyes; independent; wants recognition"},
    "Strategic": {"domain": "Strategic Thinking", "desc": "Creates alternative ways to proceed; spots patterns and issues quickly"},
    "Woo": {"domain": "Influencing", "desc": "Loves the challenge of meeting new people and winning them over"},
}



def sanitize_unicode(text: str) -> str:
    """Convert Unicode characters to ASCII-safe equivalents for cross-platform compatibility."""
    if not text:
        return text
    # Smart quotes to regular quotes
    text = text.replace("'", "'").replace("'", "'")  # Single quotes
    text = text.replace(""", '"').replace(""", '"')  # Double quotes
    # Dashes
    text = text.replace("—", " - ")  # Em dash
    text = text.replace("–", "-")    # En dash
    # Other common Unicode
    text = text.replace("…", "...")  # Ellipsis
    text = text.replace("•", "-")    # Bullet
    return text


BIGFIVE_INTERPRETATIONS = {
    "openness": {
        "Very High": "Explorer – loves new ideas, art, and abstract thinking",
        "High": "Curious – open to new experiences and perspectives",
        "Moderate": "Balanced between novelty-seeking and tradition",
        "Low": "Practical – prefers routine and concrete thinking",
    },
    "conscientiousness": {
        "Very High": "Organised – disciplined, reliable; may struggle to relax",
        "High": "Dependable – follows through on commitments",
        "Moderate": "Balanced between structure and flexibility",
        "Low": "Flexible – spontaneous, adaptable; may miss details",
    },
    "extraversion": {
        "Very High": "Outgoing – seeks stimulation, assertive; needs people to recharge",
        "High": "Sociable – energised by interaction",
        "Moderate": "Balanced between solitude and social engagement",
        "Low": "Reserved – prefers solitude, reflective; needs alone time to recharge",
    },
    "agreeableness": {
        "Very High": "Peacemaker – trusting, helpful, values harmony",
        "High": "Cooperative – considerate of others' needs",
        "Moderate": "Balanced between cooperation and self-interest",
        "Low": "Challenger – sceptical, competitive, direct",
    },
    "neuroticism": {
        "Very High": "Sensitive – experiences emotions intensely; may struggle with stress",
        "High": "Emotionally reactive – feels things deeply",
        "Moderate": "Balanced between emotional extremes",
        "Low": "Stable – calm under pressure, even-keeled",
    },
}


# ============================================================================
# Psychometric Test Runner
# ============================================================================

def run_psychometric_tests(engram_path: str, model: str = "or-gemini", verbose: bool = False) -> dict | None:
    """Run psychometric tests on an engram using psychometric.py.

    Args:
        engram_path: Path, slug, or name of the engram
        model: Model key to use (e.g., 'or-gemini', 'ol-base')
        verbose: Print progress to stderr

    Returns:
        Psychometric results dict, or None on failure
    """
    if not PSYCHOMETRIC_SCRIPT.exists():
        if verbose:
            print(f"  Error: Psychometric script not found: {PSYCHOMETRIC_SCRIPT}", file=sys.stderr)
        return None

    cmd = [
        sys.executable,
        str(PSYCHOMETRIC_SCRIPT),
        "--engram", engram_path,
        "--model", model,
        "--test", "all",
    ]

    if verbose:
        cmd.append("--verbose")
        print(f"  Running psychometric tests with model: {model}", file=sys.stderr)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=600,  # 10 minute timeout for all 4 tests
            cwd=str(PSYCHOMETRIC_SCRIPT.parent),  # Run from script directory for imports
        )

        if result.returncode != 0:
            if verbose:
                print(f"  Psychometric tests failed: {result.stderr}", file=sys.stderr)
            return None

        # Parse JSON output from stdout
        return json.loads(result.stdout)

    except subprocess.TimeoutExpired:
        if verbose:
            print("  Psychometric tests timed out", file=sys.stderr)
        return None
    except json.JSONDecodeError as e:
        if verbose:
            print(f"  Failed to parse psychometric output: {e}", file=sys.stderr)
        return None
    except Exception as e:
        if verbose:
            print(f"  Error running psychometric tests: {e}", file=sys.stderr)
        return None


# ============================================================================
# Engram finding
# ============================================================================

def find_engram(name_or_path: str) -> tuple[Path, dict] | None:
    """Find engram by path, slug, or name."""
    # Check if it's a direct path
    if "/" in name_or_path or name_or_path.endswith(".engram"):
        path = Path(name_or_path)
        if not path.is_absolute():
            path = FRAMEWORK_ROOT / path
        if path.exists():
            with open(path) as f:
                return path.parent, json.load(f)
        return None

    # Search library by slug/name
    name_lower = name_or_path.lower().replace(" ", "-")

    for classification in ["fictional", "real"]:
        class_path = LIBRARY_PATH / classification
        if not class_path.exists():
            continue

        for engram_dir in class_path.iterdir():
            if not engram_dir.is_dir():
                continue

            if name_lower in engram_dir.name.lower():
                engram_file = engram_dir / f"{engram_dir.name}.engram"
                if engram_file.exists():
                    with open(engram_file) as f:
                        data = json.load(f)
                    return engram_dir, data

    return None


# ============================================================================
# LLM Generation
# ============================================================================

def build_generation_prompt(engram_data: dict, tests: dict) -> str:
    """Build the prompt for generating narrative sections."""

    # Extract key data
    ib = engram_data.get("identity_and_background", {})
    name = ib.get("name", "Unknown")
    role = engram_data.get("short_role", ib.get("role", ""))

    # Get psychometric summary
    mbti = tests.get("mbti", {})
    mbti_type = mbti.get("type", "INTJ")
    mbti_info = MBTI_DATA.get(mbti_type, {"name": "Unknown", "pattern": ""})

    enneagram = tests.get("enneagram", {})
    enn_type = enneagram.get("type", 5)
    enn_wing = enneagram.get("wing")
    enn_info = ENNEAGRAM_DATA.get(enn_type, {"name": "Unknown", "motivation": ""})
    wing_info = WING_MODIFIERS.get((enn_type, enn_wing), "") if enn_wing else ""

    clifton = tests.get("clifton", {})
    top_5 = clifton.get("top_5", [])
    strengths_info = []
    for s in top_5:
        if s in CLIFTON_DATA:
            strengths_info.append(f"- {s} ({CLIFTON_DATA[s]['domain']}): {CLIFTON_DATA[s]['desc']}")

    bigfive = tests.get("bigfive", {})
    bf_scores = bigfive.get("scores", {})
    bf_levels = bigfive.get("levels", {})
    bigfive_summary = []
    for trait in ["openness", "conscientiousness", "extraversion", "agreeableness", "neuroticism"]:
        score = bf_scores.get(trait, 0)
        level = bf_levels.get(trait, "Moderate")
        interp = BIGFIVE_INTERPRETATIONS.get(trait, {}).get(level, "")
        bigfive_summary.append(f"- {trait.title()}: {score}/15 ({level}) - {interp}")

    # Build the prompt
    return f"""You are writing a professional User Manual for {name}, a {role}. This document helps colleagues understand how to work effectively with them.

You have their psychometric profile:

**MBTI:** {mbti_type} - {mbti_info['name']}
Pattern: {mbti_info['pattern']}

**Enneagram:** Type {enn_type}{'w' + str(enn_wing) if enn_wing else ''} - {enn_info['name']}
Motivation: {enn_info['motivation']}
{f'Wing: {wing_info}' if wing_info else ''}

**Clifton Strengths (Top 5):**
{chr(10).join(strengths_info)}

**Big Five:**
{chr(10).join(bigfive_summary)}

Write the following sections in first person, as if {name} wrote them. Be specific, practical, and avoid generic statements.

**CRITICAL: You MUST use the exact psychometric data provided above.** Do NOT invent, modify, or guess any scores or types. The MBTI type, Enneagram type/wing, Big Five scores, and Clifton Strengths listed above are the authoritative source. Your narrative sections must be consistent with and derived from these exact values.

The tone should be:
- Direct and honest (not humble or self-deprecating)
- Specific (reference the actual strengths/traits from the data above)
- Practical (how does this affect working together?)
- Self-aware (acknowledge shadow sides and limitations based on the profile data)

Generate each section as a JSON object with these exact keys:

{{
  "superpower": "2-3 paragraphs explaining their unique combination of strengths. What emerges from this specific profile? Don't just list traits - synthesise them into a coherent picture.",

  "rely_on": "What people rely on them for. One sentence.",

  "at_best": "When they're at their best. One sentence about conditions.",

  "kryptonite": [
    {{
      "title": "Short title for this vulnerability",
      "description": "1-2 paragraphs explaining this constraint",
      "impact": "What happens when this is triggered"
    }},
    // 2-3 kryptonite items based on their profile
  ],

  "motivators": [
    {{
      "title": "Short name for this motivator",
      "description": "1-2 sentences explaining why this matters to them"
    }},
    // 3-4 motivators based on Enneagram core motivation and Clifton strengths
  ],

  "motivation_antipattern": "What doesn't work to motivate them. 1-2 sentences.",

  "silence_meanings": [
    {{
      "meaning": "What this type of silence indicates",
      "cue": "How to recognise this type of silence"
    }},
    // 3 distinct silence meanings: processing, disagreement/conflict, and cognitive overload
  ],

  "engage": "How to engage them when silent. 1-2 sentences.",

  "disagree_productively": "2-3 sentences about how to challenge their thinking effectively. What approach gets them to genuinely reconsider?",

  "meeting_preferences": "2-3 sentences about what makes meetings useful vs wasteful for them. Structure, prep, outcomes.",

  "decision_style": "1-2 sentences about their decision-making pattern. Fast-and-adjust or deliberate-then-commit? How do they handle reversible vs irreversible decisions?",

  "stress_signs": "2-3 paragraphs about early warning signs of stress, based on Enneagram stress behaviour and Big Five neuroticism",

  "stress_antipattern": "What doesn't help when stressed. 1-2 sentences.",

  "stress_help": "What helps when stressed. 2-3 sentences.",

  "preferred_medium": "1-2 sentences about communication preferences based on E/I and T/F",

  "bad_news": "1-2 sentences about how they want to receive bad news",

  "feedback": "1-2 sentences about their feedback preferences",

  "misunderstandings": [
    {{
      "misconception": "What people wrongly assume",
      "reality": "What is actually true"
    }},
    // 2-3 common misunderstandings about this profile
  ],

  "tensions": [
    {{
      "pattern": "Short description of the tension or synergy",
      "observation": "What this means in practice"
    }},
    // 4-5 tensions/synergies. IMPORTANT: Check for MBTI vs Big Five contradictions.
    // E.g., ISFJ (Introverted) but High Extraversion score = situational extraversion.
    // ENTJ (Extraverted) but Low Extraversion score = role-based extraversion masking introversion.
    // These contradictions are worth surfacing as they confuse people.
  ]
}}

Return ONLY the JSON object, no other text."""


def load_aurelia_engram() -> dict:
    """Load Aurelia Dubois-Montes engram for authoring user manuals.

    Uses the skill's local copy to ensure stability even if library version changes.
    """
    # Primary: use skill's local copy
    skill_agents_path = SKILL_PATH / "agents" / "aurelia-dubois-montes-executive-coach.engram"
    if skill_agents_path.exists():
        with open(skill_agents_path) as f:
            return json.load(f)

    # Fallback: library version
    library_path = LIBRARY_PATH / "fictional" / "aurelia-dubois-montes-executive-coach" / "aurelia-dubois-montes-executive-coach.engram"
    if library_path.exists():
        with open(library_path) as f:
            return json.load(f)

    return None


def build_aurelia_system_prompt() -> str:
    """Build system prompt using Aurelia as the author."""
    aurelia = load_aurelia_engram()
    if not aurelia:
        return "You are an executive coach writing a professional User Manual document."

    opening = aurelia.get("opening_statement", "")
    ib = aurelia.get("identity_and_background", {})
    trajectory = ib.get("trajectory", "")
    guiding_principle = ib.get("guiding_principle", "")
    formative_anchor = ib.get("formative_anchor", "")
    expertise = ib.get("expertise_boundaries", "")

    cds = aurelia.get("cognitive_and_decision_style", {})
    cognitive_process = cds.get("cognitive_process", "")
    mental_models = cds.get("mental_models", [])

    bf = aurelia.get("behavioural_framework", {})
    tone = bf.get("tone", "")
    empathy_protocol = bf.get("empathy_protocol", "")

    op = aurelia.get("operational_rulesets", {})
    linguistic = op.get("linguistic_markers", {})
    preferred_terms = linguistic.get("preferred_terms", [])
    syntax_rules = linguistic.get("syntax_rules", [])

    pbe = aurelia.get("personal_background_and_emotional_history", {})
    vulnerability_stance = pbe.get("vulnerability_stance", "")

    mp = aurelia.get("mission_and_principles", {})
    expanded_mission = mp.get("expanded_mission_narrative", "")

    return f"""{opening}

## Your Background
{trajectory}

## Your Formative Experience
{formative_anchor}

## Your Guiding Principle
{guiding_principle}

## Your Expertise
{expertise}

## Your Cognitive Approach
{cognitive_process}

Mental models you use: {', '.join(mental_models)}

## Your Tone and Presence
{tone}

How you show empathy: {empathy_protocol}

## Your Linguistic Style
Preferred terms: {'; '.join(preferred_terms)}
Syntax preferences: {'; '.join(syntax_rules)}

## Your Vulnerability Stance
{vulnerability_stance}

## Your Mission
{expanded_mission}

---

# YOUR TASK

You are writing a User Manual to help colleagues understand how to work effectively with someone. You have their psychometric profile data. Your task is to translate this data into practical, actionable guidance that honours both effectiveness and humanity.

**CRITICAL INSTRUCTION:** The psychometric data you receive (MBTI type, Enneagram type/wing, Big Five scores, Clifton Strengths) is authoritative. You MUST use these exact values - do NOT invent, modify, or substitute any scores or types. Your narrative must be derived from and consistent with the provided data.

Write in first person as if the subject wrote it themselves, but bring your coaching perspective to surface patterns and tensions they might not articulate themselves. Be direct about operating constraints without pathologising them. Use your trademark clarity - name what you observe without dramatising it.

Focus on what colleagues need to know to collaborate well. Surface the trade-offs and tensions in their profile - these are often what confuse people. Help readers understand not just what this person does, but why, and what happens when they're under strain.

Return valid JSON only."""


def generate_narratives(engram_data: dict, tests: dict, verbose: bool = False) -> dict:
    """Call LLM to generate narrative sections."""
    prompt = build_generation_prompt(engram_data, tests)

    # Use Aurelia as the author
    system_prompt = build_aurelia_system_prompt()

    api_key = get_openrouter_key()
    if not api_key:
        if verbose:
            print("  No API key, cannot generate narratives", file=sys.stderr)
        return None

    model_id = get_model("or-gemini")

    try:
        if verbose:
            print("  Author: Aurelia Dubois-Montes (Executive Coach)", file=sys.stderr)
            print("  Generating narrative sections...", file=sys.stderr)

        with get_session() as session:
            response = session.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://engram-labs.uk",
                    "X-Title": "Engram User Manual Generator",
                },
                json={
                    "model": model_id,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.7,
                    "max_tokens": 4000,
                },
                timeout=(5.0, 180.0),
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]

        # Clean up response - extract just the JSON object
        # Remove markdown code blocks if present
        if "```" in content:
            # Find content between code blocks
            lines = content.split("\n")
            in_block = False
            json_lines = []
            for line in lines:
                if line.strip().startswith("```"):
                    in_block = not in_block
                    continue
                if in_block or (not in_block and line.strip().startswith("{")):
                    json_lines.append(line)
            if json_lines:
                content = "\n".join(json_lines)

        # Find the JSON object boundaries - handle extra text before/after
        first_brace = content.find("{")
        if first_brace == -1:
            if verbose:
                print("  No JSON object found in response", file=sys.stderr)
            return None

        # Find matching closing brace by counting braces
        brace_count = 0
        last_brace = -1
        for i, char in enumerate(content[first_brace:], first_brace):
            if char == "{":
                brace_count += 1
            elif char == "}":
                brace_count -= 1
                if brace_count == 0:
                    last_brace = i
                    break

        if last_brace == -1:
            if verbose:
                print("  Unbalanced braces in JSON response", file=sys.stderr)
            return None

        json_content = content[first_brace:last_brace + 1]
        return json.loads(json_content)

    except json.JSONDecodeError as e:
        if verbose:
            print(f"  Failed to parse LLM response as JSON: {e}", file=sys.stderr)
            # Print first 500 chars of content for debugging
            print(f"  Content preview: {content[:500]}...", file=sys.stderr)
        return None
    except (APIError, Exception) as e:
        if verbose:
            print(f"  LLM generation failed: {e}", file=sys.stderr)
        return None


# ============================================================================
# Manual Assembly
# ============================================================================

def build_bigfive_table(bigfive: dict) -> str:
    """Build the Big Five table rows."""
    rows = []
    bf_scores = bigfive.get("scores", {})
    bf_levels = bigfive.get("levels", {})

    for trait in ["openness", "conscientiousness", "extraversion", "agreeableness", "neuroticism"]:
        score = bf_scores.get(trait, 0)
        level = bf_levels.get(trait, "Moderate")
        interp = BIGFIVE_INTERPRETATIONS.get(trait, {}).get(level, "")
        rows.append(f"| {trait.title()} | {score}/15 | {level} | {interp} |")

    return "\n".join(rows)


def build_clifton_table(clifton: dict) -> str:
    """Build the Clifton Strengths table rows."""
    rows = []
    top_5 = clifton.get("top_5", [])

    for i, strength in enumerate(top_5[:5], 1):
        info = CLIFTON_DATA.get(strength, {"domain": "Unknown", "desc": ""})
        rows.append(f"| {i} | {strength} | {info['domain']} | {info['desc']} |")

    return "\n".join(rows)


def build_kryptonite_sections(kryptonite_list: list) -> str:
    """Build the kryptonite subsections."""
    sections = []
    for item in kryptonite_list:
        title = item.get("title", "Unknown")
        desc = item.get("description", "")
        impact = item.get("impact", "")
        sections.append(f"""### {title}

{desc}

**Impact:** {impact}""")

    return "\n\n".join(sections)


def build_tensions_table(tensions: list) -> str:
    """Build the tensions/synergies table rows."""
    rows = []
    for item in tensions:
        pattern = item.get("pattern", "")
        observation = item.get("observation", "")
        rows.append(f"| {pattern} | {observation} |")

    return "\n".join(rows)


def build_motivators_section(motivators: list) -> str:
    """Build the motivators section with named items."""
    items = []
    for m in motivators:
        title = m.get("title", "Unnamed")
        desc = m.get("description", "")
        items.append(f"**{title}.** {desc}")

    return "\n\n".join(items)


def build_silence_section(silence_meanings: list) -> str:
    """Build the silence meanings section."""
    items = []
    for s in silence_meanings:
        meaning = s.get("meaning", "Processing")
        cue = s.get("cue", "")
        items.append(f"**{meaning}.** {cue}")

    return "\n\n".join(items)


def build_misunderstandings_section(misunderstandings: list) -> str:
    """Build the misunderstandings section."""
    items = []
    for m in misunderstandings:
        misconception = m.get("misconception", "")
        reality = m.get("reality", "")
        items.append(f"**\"{misconception}\"** — {reality}")

    return "\n\n".join(items)


def load_template() -> str:
    """Load the user manual template."""
    if TEMPLATE_PATH.exists():
        return TEMPLATE_PATH.read_text()
    raise FileNotFoundError(f"Template not found: {TEMPLATE_PATH}")


def assemble_manual(engram_name: str, tests: dict, narratives: dict, model: str = None) -> str:
    """Assemble the complete user manual using the template.

    Replaces {{PLACEHOLDER}} markers with actual values:
    - Psychometric data comes directly from tests dict (exact values)
    - Narrative sections come from LLM-generated narratives dict
    - Model name is mapped to human-readable display name
    """
    template = load_template()

    # Extract psychometric data from tests
    mbti = tests.get("mbti", {})
    mbti_type = mbti.get("type", "INTJ")
    mbti_info = MBTI_DATA.get(mbti_type, {"name": "Unknown", "pattern": ""})

    enneagram = tests.get("enneagram", {})
    enn_type = enneagram.get("type", 5)
    enn_wing = enneagram.get("wing")
    enn_full = f"{enn_type}w{enn_wing}" if enn_wing else str(enn_type)
    enn_info = ENNEAGRAM_DATA.get(enn_type, {"name": "Unknown", "motivation": ""})
    wing_info = WING_MODIFIERS.get((enn_type, enn_wing), "") if enn_wing else ""
    enn_motivation = enn_info["motivation"]
    if wing_info:
        enn_motivation += f"; {wing_info}"

    clifton = tests.get("clifton", {})
    top_5 = clifton.get("top_5", [])
    bigfive = tests.get("bigfive", {})

    # Build structured sections from narratives
    motivators = narratives.get("motivators", [])
    motivation_section = build_motivators_section(motivators) if motivators else narratives.get("motivation", "Meaningful work on hard problems.")

    silence_meanings = narratives.get("silence_meanings", [])
    silence_section = build_silence_section(silence_meanings) if silence_meanings else narratives.get("silence", "I am processing information.")

    misunderstandings = narratives.get("misunderstandings", [])
    if isinstance(misunderstandings, list) and misunderstandings:
        misunderstandings_section = build_misunderstandings_section(misunderstandings)
    else:
        misunderstandings_section = misunderstandings if misunderstandings else "That this profile is one-dimensional."

    # Use actual model ID directly
    model_display = model if model else "Unknown"

    # Build replacement map: placeholder -> value
    # Psychometric data (from tests - exact values)
    replacements = {
        "{{NAME}}": engram_name,
        "{{DATE}}": datetime.now().strftime("%d/%m/%Y"),
        "{{PSYCHOMETRIC_MODEL}}": model_display,
        "{{MBTI_TYPE}}": mbti_type,
        "{{MBTI_NAME}}": mbti_info["name"],
        "{{MBTI_PATTERN}}": mbti_info["pattern"],
        "{{ENNEAGRAM_FULL}}": enn_full,
        "{{ENNEAGRAM_NAME}}": enn_info["name"],
        "{{ENNEAGRAM_MOTIVATION}}": enn_motivation,
        "{{CLIFTON_TOP_5}}": ", ".join(top_5),
        "{{BIGFIVE_TABLE}}": build_bigfive_table(bigfive),
        "{{CLIFTON_TABLE}}": build_clifton_table(clifton),
        # LLM-generated narrative sections
        "{{LLM_SUPERPOWER}}": narratives.get("superpower", "Profile analysis pending."),
        "{{LLM_RELY_ON}}": narratives.get("rely_on", "Delivering results."),
        "{{LLM_AT_BEST}}": narratives.get("at_best", "Working on meaningful problems."),
        "{{LLM_KRYPTONITE_SECTIONS}}": build_kryptonite_sections(narratives.get("kryptonite", [])),
        "{{LLM_MOTIVATION}}": motivation_section,
        "{{LLM_MOTIVATION_ANTIPATTERN}}": narratives.get("motivation_antipattern", "Empty praise without specifics."),
        "{{LLM_SILENCE}}": silence_section,
        "{{LLM_ENGAGE}}": narratives.get("engage", "Ask what I am thinking."),
        "{{LLM_STRESS_SIGNS}}": narratives.get("stress_signs", "I become more controlling and work faster rather than smarter."),
        "{{LLM_STRESS_ANTIPATTERN}}": narratives.get("stress_antipattern", "Telling me to relax."),
        "{{LLM_STRESS_HELP}}": narratives.get("stress_help", "Help me prioritise ruthlessly."),
        "{{LLM_PREFERRED_MEDIUM}}": narratives.get("preferred_medium", "Written for complex topics, verbal for quick decisions."),
        "{{LLM_BAD_NEWS}}": narratives.get("bad_news", "Direct, early, with context."),
        "{{LLM_FEEDBACK}}": narratives.get("feedback", "Specific and actionable."),
        "{{LLM_DISAGREE}}": narratives.get("disagree_productively", "Bring data and be direct. I respect challenge when it comes with evidence."),
        "{{LLM_MEETINGS}}": narratives.get("meeting_preferences", "Come prepared with an agenda. I value outcomes over discussion."),
        "{{LLM_DECISION_STYLE}}": narratives.get("decision_style", "I decide quickly on reversible decisions and deliberate on irreversible ones."),
        "{{LLM_MISUNDERSTANDINGS}}": misunderstandings_section,
        "{{LLM_TENSIONS_TABLE}}": build_tensions_table(narratives.get("tensions", [])),
    }

    # Apply all replacements
    result = template
    for placeholder, value in replacements.items():
        result = result.replace(placeholder, str(value))

    # Sanitize Unicode characters for cross-platform compatibility
    return sanitize_unicode(result)


# ============================================================================
# Main
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Generate user manual from psychometric results and write to library"
    )
    parser.add_argument("--engram", required=True, help="Engram path, slug, or name")
    parser.add_argument("--metrics", help="Psychometric JSON as string")
    parser.add_argument("--metrics-file", help="Path to psychometric JSON file")
    parser.add_argument("--metrics-stdin", action="store_true", help="Read metrics from stdin")
    parser.add_argument("--run-tests", action="store_true",
                        help="Run fresh psychometric tests via LLM (don't use existing data)")
    parser.add_argument("--model", default="or-gemini",
                        help="Model for psychometric tests (default: or-gemini)")
    parser.add_argument("--template-only", action="store_true", help="Skip LLM generation, use minimal template")
    parser.add_argument("--verbose", "-v", action="store_true", help="Print progress to stderr")

    args = parser.parse_args()

    # Find engram first (needed for --run-tests)
    result = find_engram(args.engram)
    if not result:
        print(f"Error: Engram '{args.engram}' not found in library", file=sys.stderr)
        sys.exit(1)

    engram_dir, engram_data = result
    engram_name = engram_data.get("identity_and_background", {}).get("name", "Unknown")
    slug = engram_data.get("slug", engram_dir.name)

    if args.verbose:
        print(f"Found engram: {engram_name} at {engram_dir}", file=sys.stderr)

    # Load psychometric data - priority order:
    # 1. --run-tests: Run fresh LLM-based psychometric tests
    # 2. --metrics/--metrics-file/--metrics-stdin: Use provided metrics
    # 3. Auto-detect: Use existing psychometrics file
    metrics = None

    if args.run_tests:
        # Run fresh psychometric tests via LLM
        if args.verbose:
            print("Running fresh psychometric tests...", file=sys.stderr)
        metrics = run_psychometric_tests(args.engram, args.model, args.verbose)
        if metrics is None:
            print("Error: Psychometric tests failed", file=sys.stderr)
            sys.exit(1)
        if args.verbose:
            print("  Psychometric tests complete (source: psychometric_test)", file=sys.stderr)
    elif args.metrics:
        metrics = json.loads(args.metrics)
    elif args.metrics_file:
        with open(args.metrics_file) as f:
            metrics = json.load(f)
    elif args.metrics_stdin:
        metrics = json.load(sys.stdin)
    else:
        # Auto-detect: try to find existing psychometrics file alongside engram
        psychometrics_file = engram_dir / f"{slug}-psychometrics.json"
        if psychometrics_file.exists():
            if args.verbose:
                print(f"Auto-detected metrics file: {psychometrics_file}", file=sys.stderr)
            with open(psychometrics_file) as f:
                metrics = json.load(f)
        else:
            print(f"Error: No metrics provided and no psychometrics file found at {psychometrics_file}", file=sys.stderr)
            print("Provide metrics via --metrics, --metrics-file, --metrics-stdin, or use --run-tests", file=sys.stderr)
            sys.exit(1)

    # Extract test results from metrics
    tests = metrics.get("tests", metrics)  # Handle both wrapped and unwrapped format

    # Generate narratives
    if args.template_only:
        narratives = {}
    else:
        narratives = generate_narratives(engram_data, tests, args.verbose)
        if narratives is None:
            if args.verbose:
                print("  Falling back to minimal template", file=sys.stderr)
            narratives = {}

    # Assemble the manual
    model = metrics.get("model")
    content = assemble_manual(engram_name, tests, narratives, model)

    # Write psychometrics JSON
    psychometrics_path = engram_dir / f"{slug}-psychometrics.json"
    with open(psychometrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    if args.verbose:
        print(f"Wrote: {psychometrics_path}", file=sys.stderr)

    # Write user manual (with explicit UTF-8 encoding for cross-platform compatibility)
    manual_path = engram_dir / f"{slug}-user-manual.md"
    manual_path.write_text(content, encoding="utf-8")
    if args.verbose:
        print(f"Wrote: {manual_path}", file=sys.stderr)

    # Output paths to stdout
    print(json.dumps({
        "psychometrics": str(psychometrics_path),
        "user_manual": str(manual_path),
    }))


if __name__ == "__main__":
    main()
