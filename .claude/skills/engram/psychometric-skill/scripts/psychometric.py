#!/usr/bin/env python3
"""
Psychometric Test Runner

Pure function that administers psychometric tests to an engram and outputs
JSON results to stdout. Does NOT write any files.

Usage:
    python3 psychometric.py --engram "path/to/engram.engram"
    python3 psychometric.py --engram vera-montrose --test all
    python3 psychometric.py --engram foundry/output/new-person/new-person.engram

Output:
    JSON object with test results to stdout
"""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

# Add parent paths for imports
SKILL_PATH = Path(__file__).parent.parent
FRAMEWORK_ROOT = SKILL_PATH.parent.parent.parent.parent
sys.path.insert(0, str(FRAMEWORK_ROOT))
# Import scorers
from scorers import BigFiveScorer, CliftonScorer, EnneagramScorer, MBTIScorer  # noqa: E402

from scripts.lib.config import get_model, get_ollama_url, get_openrouter_key  # noqa: E402
from scripts.lib.http_client import get_session  # noqa: E402

LIBRARY_PATH = FRAMEWORK_ROOT / "library" / "engrams"
TESTS = ["bigfive", "mbti", "enneagram", "clifton"]


def find_engram(name_or_path: str) -> tuple[Path, dict] | None:
    """
    Find engram by path, slug, or name.

    Checks in order:
    1. Direct file path
    2. Library (fictional and real)
    3. Foundry output
    """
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

    # Check foundry output
    foundry_output = FRAMEWORK_ROOT / "foundry" / "output"
    if foundry_output.exists():
        for engram_dir in foundry_output.iterdir():
            if not engram_dir.is_dir():
                continue
            if name_lower in engram_dir.name.lower():
                engram_file = engram_dir / f"{engram_dir.name}.engram"
                if engram_file.exists():
                    with open(engram_file) as f:
                        return engram_dir, json.load(f)

    return None


def load_questions(test: str) -> str:
    """Load questions for the specified test."""
    if test == "bigfive":
        questions_file = SKILL_PATH / "big-five-ocean-questions.md"
    elif test == "mbti":
        questions_file = SKILL_PATH / "myers-briggs-questions.md"
    elif test == "enneagram":
        questions_file = SKILL_PATH / "enneagram-questions.md"
    elif test == "clifton":
        questions_file = SKILL_PATH / "clifton-strengths-questions.md"
    else:
        raise ValueError(f"Unknown test: {test}")

    if not questions_file.exists():
        raise FileNotFoundError(f"Questions file not found: {questions_file}")

    return questions_file.read_text()


def build_prompt(questions: str) -> str:
    """Build the prompt to send to the engram."""
    return f"""You are completing a personality questionnaire. Answer honestly based on your natural inclinations and typical behaviour - not what you think is "ideal" or what others might expect.

For each question, choose the option (A, B, or C) that best describes you.

Reply ONLY with your answers in this exact format:
1A 2B 3C 4A 5B 6C 7A 8B 9C 10A ...

Do not include any other text, explanations, or commentary. Just the answers.

---

{questions}"""


def build_system_prompt(engram_data: dict) -> str:
    """Build a minimal system prompt from engram data."""
    ib = engram_data.get("identity_and_background", {})
    name = ib.get("name", "Unknown")
    role = engram_data.get("short_role", ib.get("role", ""))

    opening = engram_data.get("opening_statement", f"You are {name}, {role}.")

    # Include personality traits if available
    traits = engram_data.get("personality_and_traits", {}).get("trait_model", {})
    traits_text = ""
    if traits:
        traits_text = "\n\nYour personality traits:\n"
        for trait, desc in traits.items():
            traits_text += f"- {trait.title()}: {desc}\n"

    return f"{opening}{traits_text}"


def call_openrouter(prompt: str, engram_data: dict, model: str) -> str:
    """Call OpenRouter API with engram system prompt."""
    api_key = get_openrouter_key()
    if not api_key:
        raise ValueError("OpenRouter API key not configured")

    system_prompt = build_system_prompt(engram_data)
    model_id = get_model(model)

    with get_session() as session:
        response = session.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://engram-labs.uk",
                "X-Title": "Engram Psychometric Runner",
            },
            json={
                "model": model_id,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.7,
                "max_tokens": 500,
            },
            timeout=(5.0, 120.0),
        )

        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]


def call_ollama(prompt: str, engram_data: dict, model: str) -> str:
    """Call Ollama API with engram system prompt."""
    base_url = get_ollama_url()
    if not base_url:
        raise ValueError("Ollama not configured")

    system_prompt = build_system_prompt(engram_data)
    model_id = get_model(model)

    with get_session() as session:
        response = session.post(
            f"{base_url}/api/chat",
            json={
                "model": model_id,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                "stream": False,
                "options": {"temperature": 0.7},
            },
            timeout=(5.0, 180.0),
        )

        response.raise_for_status()
        return response.json()["message"]["content"]


def parse_answers(response: str) -> dict[int, str]:
    """Parse answers from response like '1A 2B 3C...'"""
    answers = {}
    pattern = r'(\d+)\s*([A-Ca-c])'
    matches = re.findall(pattern, response)

    for num, letter in matches:
        answers[int(num)] = letter.upper()

    return answers


def get_scorer(test: str):
    """Get the appropriate scorer for the test."""
    scorers = {
        "bigfive": BigFiveScorer,
        "mbti": MBTIScorer,
        "enneagram": EnneagramScorer,
        "clifton": CliftonScorer,
    }
    return scorers.get(test)


def run_test(engram_data: dict, test: str, model: str, verbose: bool = False) -> dict:
    """Run a single psychometric test and return results."""
    engram_name = engram_data.get("identity_and_background", {}).get("name", "Unknown")

    if verbose:
        print(f"Running {test.upper()} test on {engram_name}...", file=sys.stderr)

    # Load questions and build prompt
    questions = load_questions(test)
    prompt = build_prompt(questions)

    # Call LLM
    if verbose:
        print(f"  Sending questions to {model}...", file=sys.stderr)

    if model.startswith("or-") or model.startswith("openrouter"):
        response = call_openrouter(prompt, engram_data, model)
    elif model.startswith("llama") or model.startswith("ollama"):
        response = call_ollama(prompt, engram_data, model)
    else:
        response = call_openrouter(prompt, engram_data, model)

    if verbose:
        print(f"  Response: {response[:80]}...", file=sys.stderr)

    # Parse and score
    answers = parse_answers(response)
    if verbose:
        print(f"  Parsed {len(answers)} answers", file=sys.stderr)

    scorer_class = get_scorer(test)
    if not scorer_class:
        raise ValueError(f"No scorer available for test: {test}")

    scorer = scorer_class()
    results = scorer.score(answers)

    # Add raw response for debugging
    results["raw_answers"] = response.strip()

    return results


def main():
    parser = argparse.ArgumentParser(
        description="Run psychometric tests on an engram (outputs JSON to stdout)"
    )
    parser.add_argument("--engram", required=True, help="Engram path, slug, or name")
    parser.add_argument("--test", choices=TESTS + ["all"], default="all",
                        help="Test type (default: all)")
    parser.add_argument("--model", default="or-gemini",
                        help="Model to use (or-gemini, ol-base, etc.)")
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="Print progress to stderr")
    parser.add_argument("--list", action="store_true", help="List available tests")

    args = parser.parse_args()

    if args.list:
        print("Available tests:", file=sys.stderr)
        for t in TESTS:
            print(f"  - {t}", file=sys.stderr)
        return

    # Find engram
    result = find_engram(args.engram)
    if not result:
        print(f"Error: Engram '{args.engram}' not found", file=sys.stderr)
        sys.exit(1)

    engram_dir, engram_data = result
    engram_name = engram_data.get("identity_and_background", {}).get("name", "Unknown")
    slug = engram_data.get("slug", engram_dir.name)
    engram_id = engram_data.get("id")

    if args.verbose:
        print(f"Found engram: {engram_name}", file=sys.stderr)

    # Determine which tests to run
    tests_to_run = TESTS if args.test == "all" else [args.test]

    # Get actual model ID from config
    model_id = get_model(args.model) or args.model

    # Run tests and collect results
    all_results = {
        "slug": slug,
        "name": engram_name,
        "engram_id": engram_id,
        "generated": datetime.now().isoformat(),
        "source": "psychometric_test",
        "model": model_id,
        "tests": {},
    }

    for test in tests_to_run:
        try:
            result = run_test(engram_data, test, args.model, args.verbose)
            all_results["tests"][test] = result
        except Exception as e:
            if args.verbose:
                print(f"  Error running {test}: {e}", file=sys.stderr)
            all_results["tests"][test] = {"error": str(e)}

    # Output JSON to stdout
    print(json.dumps(all_results, indent=2))


if __name__ == "__main__":
    main()
