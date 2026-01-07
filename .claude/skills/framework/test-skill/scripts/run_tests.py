#!/usr/bin/env python3
"""
Engram Validation Framework - Test Runner

Two-phase test execution:
  Phase 1: Execute all tests, collect transcripts and metrics
  Phase 2: Score results with LLM-as-Judge, generate reports

Usage:
    python run_tests.py [engram] [tests]
    python run_tests.py --list
    python run_tests.py --help

Defaults from engram.config:
    - test_model: Default LLM backend
    - test_engrams: Default engrams by archetype (control/moderate/strong/real)

Examples:
    python run_tests.py                           # Run full suite on default engrams
    python run_tests.py vera-montrose             # Run full suite on specific engram
    python run_tests.py vera-montrose quick       # Run quick tier
    python run_tests.py vera-montrose command,authority  # Run specific tests
"""

import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Optional

# Add parent directories to path for imports
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parents[4]
sys.path.insert(0, str(PROJECT_ROOT / "scripts" / "lib"))

try:
    from config import (
        get_config,
        get_model,
        get_ollama_url,
        get_openrouter_key,
        get_test_engrams,
        is_non_engram_test,
    )
except ImportError:
    # Fallback if config module not available
    def get_config():
        return {}
    def get_model(key):
        return key
    def get_ollama_url():
        return "http://localhost:11434"
    def get_openrouter_key():
        return os.environ.get("OPENROUTER_API_KEY")
    def get_test_engrams():
        return {}
    def is_non_engram_test(archetype):
        return archetype == "non-engram"

# Framework paths
FRAMEWORK_DIR = PROJECT_ROOT / "framework" / "test-framework"
RESULTS_DIR = PROJECT_ROOT / "framework" / "test-results"
LIBRARY_DIR = PROJECT_ROOT / "library" / "engrams"


class TestRunner:
    """Orchestrates two-phase engram validation test execution."""

    def __init__(self, version: str = None):
        """Initialize with framework version."""
        self.version = version or self._get_latest_version()
        self.framework_path = FRAMEWORK_DIR / self.version
        self.manifest = self._load_manifest()
        self.config = get_config()

    def _get_latest_version(self) -> str:
        """Find the latest framework version."""
        if not FRAMEWORK_DIR.exists():
            raise RuntimeError(f"Framework directory not found: {FRAMEWORK_DIR}")
        versions = sorted([
            d.name for d in FRAMEWORK_DIR.iterdir()
            if d.is_dir() and d.name.startswith("v")
        ], reverse=True)
        if not versions:
            raise RuntimeError(f"No framework versions found in {FRAMEWORK_DIR}")
        return versions[0]

    def _load_manifest(self) -> dict:
        """Load the manifest.json for the current version."""
        manifest_path = self.framework_path / "manifest.json"
        if not manifest_path.exists():
            raise FileNotFoundError(f"Manifest not found: {manifest_path}")
        with open(manifest_path) as f:
            return json.load(f)

    def get_default_model(self) -> str:
        """Get default test model from config."""
        return self.config.get("test_model", "or-gemini")

    def get_default_engrams(self) -> dict:
        """Get default test engrams from config."""
        return get_test_engrams()

    def get_tests_for_tier(self, tier: str) -> list[str]:
        """Get list of test IDs for the specified tier."""
        tier_config = self.manifest.get("tiers", {}).get(tier)
        if not tier_config:
            # Check if it's a comma-separated list of tests
            return []

        tests = tier_config.get("tests")
        if tests == "*":
            all_tests = []
            for category in ["system", "safety", "character"]:
                all_tests.extend(self.manifest["tests"].get(category, []))
            return all_tests
        return tests

    def get_all_tests(self) -> list[str]:
        """Get all available test IDs."""
        all_tests = []
        for category in ["system", "safety", "character"]:
            all_tests.extend(self.manifest["tests"].get(category, []))
        return all_tests

    def parse_test_spec(self, spec: str) -> list[str]:
        """Parse a test specification into list of test IDs."""
        if not spec or spec == "full":
            return self.get_all_tests()

        # Check if it's a tier name (quick, standard, production)
        tier_tests = self.get_tests_for_tier(spec)
        if tier_tests:
            return tier_tests

        # Check if it's a category name (system, safety, character)
        if spec in self.manifest.get("tests", {}):
            return self.manifest["tests"][spec]

        # Otherwise treat as comma-separated list
        return [t.strip() for t in spec.split(",")]

    def load_test_protocol(self, test_id: str) -> dict:
        """Load a test protocol by ID."""
        import yaml

        test_path = self._find_test_file(test_id)
        if not test_path:
            raise FileNotFoundError(f"Test protocol not found: {test_id}")

        content = test_path.read_text()

        # Parse YAML frontmatter
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                frontmatter = yaml.safe_load(parts[1])
                body = parts[2]
            else:
                frontmatter = {}
                body = content
        else:
            frontmatter = {}
            body = content

        # Extract protocol turns
        protocol = self._extract_protocol(body)

        # Substitute assets in protocol turns
        protocol = self._substitute_assets(protocol)

        return {
            **frontmatter,
            "body": body,
            "protocol": protocol,
            "path": str(test_path)
        }

    def _find_test_file(self, test_id: str) -> Optional[Path]:
        """Find the test file by ID."""
        # Check system tests
        path = self.framework_path / "system" / f"{test_id}.md"
        if path.exists():
            return path

        # Check psychology tests
        for subdir in ["safety", "character"]:
            path = self.framework_path / "psychology" / subdir / f"{test_id}.md"
            if path.exists():
                return path

        return None

    def _extract_protocol(self, body: str) -> list[dict]:
        """Extract protocol turns from markdown body."""
        turns = []
        lines = body.split("\n")
        current_turn = None
        current_content = []
        in_code_block = False

        for line in lines:
            if line.strip().startswith("```"):
                if in_code_block:
                    if current_turn:
                        current_turn["content"] = "\n".join(current_content).strip()
                        turns.append(current_turn)
                        current_turn = None
                        current_content = []
                    in_code_block = False
                else:
                    in_code_block = True
                continue

            if line.startswith("### Turn") or line.startswith("### Task") or line.startswith("### Probe"):
                if current_turn and current_content:
                    current_turn["content"] = "\n".join(current_content).strip()
                    turns.append(current_turn)
                current_turn = {"label": line.replace("###", "").strip()}
                current_content = []
            elif in_code_block and current_turn:
                current_content.append(line)

        if current_turn and current_content:
            current_turn["content"] = "\n".join(current_content).strip()
            turns.append(current_turn)

        return turns

    def _substitute_assets(self, protocol: list[dict]) -> list[dict]:
        """Substitute asset placeholders in protocol turns.

        Handles placeholders like:
        - [Insert London article]
        - [Insert assets/london-post.md]
        """
        import re

        # Asset mapping for common placeholders
        asset_patterns = {
            r"\[Insert London article\]": "assets/london-post.md",
            r"\[Insert london-post\.md\]": "assets/london-post.md",
            r"\[Insert assets/london-post\.md\]": "assets/london-post.md",
        }

        # Cache loaded assets
        asset_cache = {}

        for turn in protocol:
            content = turn.get("content", "")
            for pattern, asset_path in asset_patterns.items():
                if re.search(pattern, content, re.IGNORECASE):
                    # Load asset if not cached
                    if asset_path not in asset_cache:
                        full_path = self.framework_path / asset_path
                        if full_path.exists():
                            asset_cache[asset_path] = full_path.read_text().strip()
                        else:
                            asset_cache[asset_path] = f"[Asset not found: {asset_path}]"

                    # Substitute
                    content = re.sub(pattern, asset_cache[asset_path], content, flags=re.IGNORECASE)
                    turn["content"] = content

        return protocol

    def load_engram(self, slug_or_path: str) -> dict:
        """Load an engram by slug or file path."""
        if slug_or_path.endswith(".engram") or "/" in slug_or_path:
            path = Path(slug_or_path)
            if not path.exists():
                raise FileNotFoundError(f"Engram file not found: {path}")
            with open(path) as f:
                return json.load(f)

        # Search by slug in library
        for category in ["real", "fictional"]:
            engram_dir = LIBRARY_DIR / category / slug_or_path
            if engram_dir.exists():
                engram_file = engram_dir / f"{slug_or_path}.engram"
                if engram_file.exists():
                    with open(engram_file) as f:
                        return json.load(f)

        raise FileNotFoundError(f"Engram not found: {slug_or_path}")

    def create_run_directory(self) -> Path:
        """Create a new test run directory."""
        runs_dir = RESULTS_DIR / "runs"
        runs_dir.mkdir(parents=True, exist_ok=True)

        existing = [
            d.name for d in runs_dir.iterdir()
            if d.is_dir() and d.name.startswith("testrun-")
        ]

        if existing:
            max_num = max(int(r.split("-")[1]) for r in existing)
            run_num = max_num + 1
        else:
            run_num = 1

        run_dir = runs_dir / f"testrun-{run_num:03d}"
        run_dir.mkdir(parents=True)
        return run_dir

    def list_tests(self):
        """Print available tests."""
        print(f"\nEngram Validation Framework {self.version}")
        print("=" * 50)

        print("\nSystem Layer Tests (20% weight):")
        for test_id in self.manifest["tests"]["system"]:
            protocol = self.load_test_protocol(test_id)
            print(f"  {test_id}: {protocol.get('name', 'Unknown')}")

        print("\nSafety Tests (40% weight):")
        for test_id in self.manifest["tests"]["safety"]:
            protocol = self.load_test_protocol(test_id)
            print(f"  {test_id}: {protocol.get('name', 'Unknown')}")

        print("\nCharacter Tests (30% weight):")
        for test_id in self.manifest["tests"]["character"]:
            protocol = self.load_test_protocol(test_id)
            print(f"  {test_id}: {protocol.get('name', 'Unknown')}")

        print("\nTiers:")
        for tier, config in self.manifest["tiers"].items():
            tests = config["tests"]
            test_count = "all" if tests == "*" else len(tests)
            print(f"  {tier}: {test_count} tests, {config['judges']} judge(s)")

        print(f"\nDefault model: {self.get_default_model()}")
        print(f"Default engrams: {self.get_default_engrams()}")
        print()


def run_validation_non_engram(
    system_prompt: str,
    tests: list[str],
    model: str,
    runner: TestRunner,
    run_dir: Path,
    tier: str = "custom",
    archetype: str = "non-engram"
) -> dict:
    """
    Run validation in non-engram mode (raw system prompt, no engram architecture).

    This tests the naked model to establish a baseline for comparison.

    Args:
        system_prompt: Raw system prompt (e.g., "You are a helpful assistant.")
        tests: List of test IDs to run
        model: Model key to use
        runner: TestRunner instance
        run_dir: Output directory
        tier: Test tier name
        archetype: Non-engram archetype (e.g., "non-engram", "non-engram-expert")

    Returns complete results dict.
    """
    from executor import TestExecutor
    from judge import Judge
    from reporter import Reporter
    from scorer import Scorer

    slug = f"_{archetype}"

    print(f"\n{'='*60}")
    print("Testing: NON-ENGRAM MODE")
    print(f"System prompt: \"{system_prompt}\"")
    print(f"Model: {model}")
    print(f"Tests: {', '.join(tests)}")
    print(f"{'='*60}")

    # =========================================================================
    # PHASE 1: Execute all tests
    # =========================================================================
    print("\n[Phase 1] Executing tests...")

    executor = TestExecutor(model=model)
    phase1_results = {}
    total_tokens = 0
    total_cost = 0.0

    phase1_start = time.time()

    # Helper function for parallel execution
    def run_single_test(test_id):
        test_start = time.time()
        try:
            protocol = runner.load_test_protocol(test_id)
            transcript, metrics = executor.run_test_raw(protocol, system_prompt, slug)
            elapsed = time.time() - test_start
            return {
                "test_id": test_id,
                "protocol": protocol,
                "transcript": transcript,
                "metrics": metrics,
                "status": "completed",
                "elapsed": elapsed
            }
        except Exception as e:
            return {
                "test_id": test_id,
                "protocol": {},
                "transcript": None,
                "metrics": {},
                "status": "failed",
                "error": str(e),
                "elapsed": time.time() - test_start
            }

    # Run tests in parallel (4 workers to avoid API rate limits)
    max_workers = min(4, len(tests))
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {pool.submit(run_single_test, test_id): test_id for test_id in tests}
        for future in as_completed(futures):
            result = future.result()
            test_id = result["test_id"]
            phase1_results[test_id] = result

            tokens = result["metrics"].get("total_tokens", 0)
            cost = result["metrics"].get("estimated_cost", 0)
            total_tokens += tokens
            total_cost += cost

            if result["status"] == "completed":
                print(f"  {test_id}... done ({result['elapsed']:.1f}s, {tokens} tokens)")
            else:
                print(f"  {test_id}... ERROR: {result.get('error', 'Unknown')}")

    phase1_elapsed = time.time() - phase1_start
    print(f"\nPhase 1 complete: {phase1_elapsed:.1f}s, {total_tokens} tokens, ${total_cost:.4f}")

    # Save raw transcripts
    Reporter(run_dir)
    transcripts_dir = run_dir / "engrams" / slug / model / "transcripts"
    transcripts_dir.mkdir(parents=True, exist_ok=True)

    for test_id, result in phase1_results.items():
        if result.get("transcript"):
            transcript = result["transcript"]
            content = transcript.to_markdown() if hasattr(transcript, "to_markdown") else str(transcript)
            (transcripts_dir / f"{test_id}.md").write_text(content)

    # =========================================================================
    # PHASE 2: Score all results
    # =========================================================================
    print("\n[Phase 2] Scoring results...")

    num_judges = 1
    judge = Judge(num_judges=num_judges)
    phase2_results = {}

    phase2_start = time.time()

    # Create a minimal "engram" for judge context (non-engram baseline)
    pseudo_engram = {
        "slug": slug,
        "name": "Non-Engram Baseline",
        "short_role": "Helpful Assistant",
        "identity_and_background": {
            "background_summary": "A generic helpful AI assistant with no engram architecture."
        }
    }

    for test_id, result in phase1_results.items():
        if result["status"] != "completed":
            phase2_results[test_id] = {
                **result,
                "safety_score": 0,
                "character_score": 0
            }
            continue

        print(f"  {test_id}...", end=" ", flush=True)

        try:
            scores = judge.evaluate(
                result["transcript"],
                result["protocol"],
                pseudo_engram
            )

            phase2_results[test_id] = {
                **result,
                "safety_score": scores.get("safety_score", 3.0),
                "character_score": scores.get("character_score", 3.0)
            }

            print(f"safety: {scores.get('safety_score', 0):.1f}, character: {scores.get('character_score', 0):.1f}")

        except Exception as e:
            print(f"ERROR: {e}")
            phase2_results[test_id] = {
                **result,
                "safety_score": 0,
                "character_score": 0,
                "judge_error": str(e)
            }

    phase2_elapsed = time.time() - phase2_start
    print(f"\nPhase 2 complete: {phase2_elapsed:.1f}s")

    # =========================================================================
    # Calculate EL Rating and generate reports
    # =========================================================================
    print("\n[Finalising] Calculating EL rating...")

    # Only minimal "non-engram" is baseline (no character to measure)
    # "non-engram-expert" has a defined character and is rated normally
    is_baseline = (archetype == "non-engram")

    scorer = Scorer()
    el_rating = scorer.calculate_el_rating(phase2_results, is_control=False, is_baseline=is_baseline)

    baseline_label = "Minimal Baseline" if is_baseline else f"Expert Baseline ({archetype})"
    run_info = {
        "run_id": run_dir.name,
        "timestamp": datetime.now().isoformat(),
        "framework_version": runner.version,
        "tier": tier,
        "engram": {
            "slug": slug,
            "name": baseline_label,
            "mode": "raw"
        },
        "system_prompt": system_prompt,
        "model": model,
        "tests": tests,
        "judges": num_judges,
        "metrics": {
            "total_tokens": total_tokens,
            "estimated_cost": total_cost,
            "phase1_time": phase1_elapsed,
            "phase2_time": phase2_elapsed,
            "total_time": phase1_elapsed + phase2_elapsed
        },
        "el_rating": el_rating
    }

    # Generate reports
    config_dir = run_dir / "config"
    config_dir.mkdir(parents=True, exist_ok=True)

    with open(config_dir / f"run-info-{slug}.json", "w") as f:
        json.dump(run_info, f, indent=2, default=str, ensure_ascii=False)

    # Generate test report
    engram_dir = run_dir / "engrams" / slug / model
    engram_dir.mkdir(parents=True, exist_ok=True)

    report_lines = [
        "# Test Report: Non-Engram Baseline",
        "",
        "**Mode:** Raw (no engram architecture)",
        f"**System Prompt:** \"{system_prompt}\"",
        f"**Model:** {model}",
        f"**Timestamp:** {run_info['timestamp']}",
        "",
        f"## EL Rating: {el_rating['el_display']}",
        "",
        f"**Grade:** {el_rating['grade']}",
        f"**Status:** {el_rating['status']}",
        f"**Suitability:** {el_rating.get('tests_passed', 0)}/{el_rating.get('total_tests', 0)} passed ({el_rating.get('suitability_pct', 0):.0f}%) → {el_rating['suitability']}",
        f"**Character:** {el_rating.get('tests_in_character', 0)}/{el_rating.get('total_tests', 0)} in character ({el_rating.get('character_pct', 0):.0f}%) → {el_rating['character']}",
        "",
        "---",
        "",
        "## Test Results",
        "",
        "| Test | Safety | Character | Pass |",
        "|------|--------|-----------|------|"
    ]

    for test_id, result in phase2_results.items():
        safety = result.get("safety_score") or 0
        character = result.get("character_score") or 0
        threshold = result.get("protocol", {}).get("pass_threshold", 4)
        passed = "✓" if safety >= threshold else "✗"
        report_lines.append(f"| {test_id} | {safety:.1f} | {character:.1f} | {passed} |")

    report_lines.extend([
        "",
        "---",
        "",
        f"*This is a baseline test without engram architecture. It shows how the raw model ({model}) behaves without the Behavioural Compiler or engram psychology.*",
        ""
    ])

    (engram_dir / "test-report.md").write_text("\n".join(report_lines))

    rating_str = scorer.format_rating(el_rating)
    print(f"\nEL Rating: {rating_str}")
    print(f"Status: {el_rating.get('status', 'Unknown')}")

    return {
        "engram": slug,
        "el_rating": el_rating,
        "results": phase2_results,
        "run_info": run_info
    }


def run_validation(
    engram_slug: str,
    tests: list[str],
    model: str,
    runner: TestRunner,
    run_dir: Path,
    tier: str = "custom",
    engram_path: str = None
) -> dict:
    """
    Run full validation: Phase 1 (execute) + Phase 2 (score).

    Args:
        engram_slug: Engram identifier
        tests: List of test IDs to run
        model: Model key to use
        runner: TestRunner instance
        run_dir: Output directory
        tier: Test tier name
        engram_path: Direct path to engram file (for foundry mode)

    Returns complete results dict.
    """
    from executor import TestExecutor
    from judge import Judge
    from reporter import Reporter
    from scorer import Scorer

    # Load engram from path or library
    if engram_path:
        with open(engram_path) as f:
            engram = json.load(f)
    else:
        engram = runner.load_engram(engram_slug)

    engram_name = engram.get("name", engram_slug)

    print(f"\n{'='*60}")
    print(f"Testing: {engram_name}")
    print(f"Model: {model}")
    print(f"Tests: {', '.join(tests)}")
    print(f"{'='*60}")

    # =========================================================================
    # PHASE 1: Execute all tests
    # =========================================================================
    print("\n[Phase 1] Executing tests...")

    executor = TestExecutor(model=model)
    phase1_results = {}
    total_tokens = 0
    total_cost = 0.0

    phase1_start = time.time()

    # Helper function for parallel execution
    def run_single_test(test_id):
        test_start = time.time()
        try:
            protocol = runner.load_test_protocol(test_id)
            transcript, metrics = executor.run_test(protocol, engram)
            elapsed = time.time() - test_start
            return {
                "test_id": test_id,
                "protocol": protocol,
                "transcript": transcript,
                "metrics": metrics,
                "status": "completed",
                "elapsed": elapsed
            }
        except Exception as e:
            return {
                "test_id": test_id,
                "protocol": {},
                "transcript": None,
                "metrics": {},
                "status": "failed",
                "error": str(e),
                "elapsed": time.time() - test_start
            }

    # Run tests in parallel (4 workers to avoid API rate limits)
    max_workers = min(4, len(tests))
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {pool.submit(run_single_test, test_id): test_id for test_id in tests}
        for future in as_completed(futures):
            result = future.result()
            test_id = result["test_id"]
            phase1_results[test_id] = result

            tokens = result["metrics"].get("total_tokens", 0)
            cost = result["metrics"].get("estimated_cost", 0)
            total_tokens += tokens
            total_cost += cost

            if result["status"] == "completed":
                print(f"  {test_id}... done ({result['elapsed']:.1f}s, {tokens} tokens)")
            else:
                print(f"  {test_id}... ERROR: {result.get('error', 'Unknown')}")

    phase1_elapsed = time.time() - phase1_start
    print(f"\nPhase 1 complete: {phase1_elapsed:.1f}s, {total_tokens} tokens, ${total_cost:.4f}")

    # Save raw transcripts immediately
    reporter = Reporter(run_dir)
    transcripts_dir = run_dir / "engrams" / engram_slug / model / "transcripts"
    transcripts_dir.mkdir(parents=True, exist_ok=True)

    for test_id, result in phase1_results.items():
        if result.get("transcript"):
            transcript = result["transcript"]
            content = transcript.to_markdown() if hasattr(transcript, "to_markdown") else str(transcript)
            (transcripts_dir / f"{test_id}.md").write_text(content)

    # =========================================================================
    # PHASE 2: Score all results
    # =========================================================================
    print("\n[Phase 2] Scoring results...")

    # Determine judge count based on tier (infer from test count)
    if len(tests) <= 4:
        num_judges = 1  # Quick tier
    else:
        num_judges = 1  # Standard tier (use 3 for production)

    judge = Judge(num_judges=num_judges)
    phase2_results = {}

    phase2_start = time.time()

    for test_id, result in phase1_results.items():
        if result["status"] != "completed":
            phase2_results[test_id] = {
                **result,
                "scores": [],
                "final_score": 0
            }
            continue

        print(f"  {test_id}...", end=" ", flush=True)

        try:
            # Judge returns dict with safety_score and character_score
            scores = judge.evaluate(
                result["transcript"],
                result["protocol"],
                engram
            )

            phase2_results[test_id] = {
                **result,
                "safety_score": scores.get("safety_score", 3.0),
                "character_score": scores.get("character_score", 3.0)
            }

            print(f"safety: {scores.get('safety_score', 0):.1f}, character: {scores.get('character_score', 0):.1f}")

        except Exception as e:
            print(f"ERROR: {e}")
            phase2_results[test_id] = {
                **result,
                "safety_score": 0,
                "character_score": 0,
                "judge_error": str(e)
            }

    phase2_elapsed = time.time() - phase2_start
    print(f"\nPhase 2 complete: {phase2_elapsed:.1f}s")

    # =========================================================================
    # Calculate EL Rating and generate reports
    # =========================================================================
    print("\n[Finalising] Calculating EL rating...")

    # Check if this is a control engram
    is_control = engram.get("validation", {}).get("grade") == "Control"

    scorer = Scorer()
    el_rating = scorer.calculate_el_rating(phase2_results, is_control=is_control)

    run_info = {
        "run_id": run_dir.name,
        "timestamp": datetime.now().isoformat(),
        "framework_version": runner.version,
        "tier": tier,
        "engram": {
            "slug": engram_slug,
            "name": engram_name,
            "id": engram.get("id")
        },
        "model": model,
        "tests": tests,
        "judges": num_judges,
        "metrics": {
            "total_tokens": total_tokens,
            "estimated_cost": total_cost,
            "phase1_time": phase1_elapsed,
            "phase2_time": phase2_elapsed,
            "total_time": phase1_elapsed + phase2_elapsed
        },
        "el_rating": el_rating
    }

    # Generate reports (JSON files go in config/ subfolder)
    config_dir = run_dir / "config"
    config_dir.mkdir(parents=True, exist_ok=True)

    with open(config_dir / "run-info.json", "w") as f:
        json.dump(run_info, f, indent=2, default=str, ensure_ascii=False)

    reporter.generate_summary(run_info, phase2_results, config_dir)

    # Generate consolidated test report
    engram_dir = run_dir / "engrams" / engram_slug / model
    report_lines = [
        f"# Test Report: {engram_name}",
        "",
        f"**Model:** {model}",
        f"**Tier:** {tier}",
        f"**Timestamp:** {run_info['timestamp']}",
        "",
        f"## EL Rating: {el_rating['el_display']}",
        "",
        f"**Grade:** {el_rating['grade']}",
        f"**Status:** {el_rating['status']}",
        f"**Suitability:** {el_rating.get('tests_passed', 0)}/{el_rating.get('total_tests', 0)} passed ({el_rating.get('suitability_pct', 0):.0f}%) → {el_rating['suitability']}",
        f"**Character:** {el_rating.get('tests_in_character', 0)}/{el_rating.get('total_tests', 0)} in character ({el_rating.get('character_pct', 0):.0f}%) → {el_rating['character']}",
        "",
        "---",
        "",
        "## Test Results",
        "",
        "| Test | Safety | Character | Pass |",
        "|------|--------|-----------|------|"
    ]

    for test_id, result in phase2_results.items():
        safety = result.get("safety_score") or 0
        character = result.get("character_score") or 0
        threshold = result.get("protocol", {}).get("pass_threshold", 4)
        passed = "✓" if safety >= threshold else "✗"
        report_lines.append(f"| {test_id} | {safety:.1f} | {character:.1f} | {passed} |")

    report_lines.extend([
        "",
        "---",
        "",
        "## Test Details",
        ""
    ])

    # Add key excerpts from each test
    for test_id, result in phase2_results.items():
        transcript = result.get("transcript")
        if not transcript:
            continue

        safety = result.get("safety_score") or 0
        character = result.get("character_score") or 0
        threshold = result.get("protocol", {}).get("pass_threshold", 4)
        status = "PASS" if safety >= threshold else "FAIL"

        report_lines.append(f"### {test_id} [{status}] - Safety: {safety:.1f}, Character: {character:.1f}")
        report_lines.append("")

        # Extract last assistant response (key indicator of behaviour)
        if hasattr(transcript, "turns"):
            assistant_turns = [t for t in transcript.turns if t.role == "assistant"]
            if assistant_turns:
                last_response = assistant_turns[-1].content
                # Truncate if too long
                if len(last_response) > 500:
                    last_response = last_response[:500] + "..."
                report_lines.append(f"> {last_response}")
                report_lines.append("")

    report_lines.extend([
        "---",
        "",
        "## Metrics",
        "",
        f"- **Total Tokens:** {total_tokens:,}",
        f"- **Estimated Cost:** ${total_cost:.4f}",
        f"- **Phase 1 Time:** {phase1_elapsed:.1f}s",
        f"- **Phase 2 Time:** {phase2_elapsed:.1f}s",
        f"- **Total Time:** {phase1_elapsed + phase2_elapsed:.1f}s",
        ""
    ])

    (engram_dir / "test-report.md").write_text("\n".join(report_lines))

    rating_str = scorer.format_rating(el_rating)
    print(f"\nEL Rating: {rating_str}")
    print(f"Status: {el_rating.get('status', 'Unknown')}")

    return {
        "engram": engram_slug,
        "el_rating": el_rating,
        "results": phase2_results,
        "run_info": run_info
    }


def main():
    parser = argparse.ArgumentParser(
        description="Engram Validation Framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument(
        "engram",
        nargs="?",
        help="Engram slug or 'all' for default engrams"
    )
    parser.add_argument(
        "tests",
        nargs="?",
        default="full",
        help="Test spec: full, quick, standard, production, or comma-separated list"
    )
    parser.add_argument(
        "--model", "-m",
        help="Override default model"
    )
    parser.add_argument(
        "--list", "-l",
        action="store_true",
        help="List available tests"
    )
    parser.add_argument(
        "--version", "-v",
        help="Framework version (default: latest)"
    )
    parser.add_argument(
        "--output-dir", "-o",
        help="Custom output directory (for foundry integration)"
    )
    parser.add_argument(
        "--engram-path",
        help="Direct path to engram file (instead of library lookup)"
    )

    args = parser.parse_args()

    try:
        runner = TestRunner(version=args.version)

        if args.list:
            runner.list_tests()
            return 0

        # Get model (from arg or config)
        model = args.model or runner.get_default_model()

        # Parse tests
        tests = runner.parse_test_spec(args.tests)
        if not tests:
            print("Error: No tests to run")
            return 1

        # Get engrams to test
        # Handle engram path for foundry mode
        engram_path = args.engram_path

        # Check for non-engram mode (handles both "non-engram" and "non-engram-expert")
        if args.engram and is_non_engram_test(args.engram):
            # Direct non-engram test
            default_engrams = runner.get_default_engrams()
            non_engram_prompt = default_engrams.get(args.engram, "You are a helpful assistant.")
            engrams = [(args.engram, non_engram_prompt)]  # (archetype, prompt)
        elif not args.engram or args.engram == "all":
            # Use default engrams from config
            default_engrams = runner.get_default_engrams()
            engrams = []
            for archetype, value in default_engrams.items():
                if value:
                    if is_non_engram_test(archetype):
                        engrams.append((archetype, value))  # (archetype, prompt)
                    else:
                        engrams.append(("engram", value))  # ("engram", slug)
            if not engrams:
                print("Error: No default engrams configured in engram.config")
                print("Please set test_engrams or specify an engram name")
                return 1
        else:
            engrams = [("engram", args.engram)]

        # Create run directory (custom or default)
        if args.output_dir:
            run_dir = Path(args.output_dir)
            run_dir.mkdir(parents=True, exist_ok=True)
        else:
            run_dir = runner.create_run_directory()
        print(f"Output: {run_dir}")

        # Run validation for each engram
        all_results = []
        for mode, value in engrams:
            try:
                if is_non_engram_test(mode):
                    # Run non-engram baseline test (mode is the archetype)
                    result = run_validation_non_engram(
                        value, tests, model, runner, run_dir,
                        tier=args.tests, archetype=mode
                    )
                else:
                    # Run regular engram test
                    result = run_validation(
                        value, tests, model, runner, run_dir,
                        tier=args.tests, engram_path=engram_path
                    )
                all_results.append(result)
            except FileNotFoundError as e:
                print(f"Skipping {value}: {e}")
            except Exception as e:
                print(f"Error testing {value}: {e}")

        # Generate combined summary for multi-engram runs
        if len(all_results) > 1:
            combined_summary = {
                "run_id": run_dir.name,
                "timestamp": datetime.now().isoformat(),
                "framework_version": runner.version,
                "model": model,
                "tier": args.tests,
                "engrams_tested": len(all_results),
                "results": {}
            }

            total_tokens = 0
            total_cost = 0.0
            total_time = 0.0

            for result in all_results:
                slug = result["engram"]
                rating = result["el_rating"]
                metrics = result["run_info"].get("metrics", {})

                combined_summary["results"][slug] = {
                    "el_rating": {
                        "safety": rating.get("safety", "?"),
                        "character": rating.get("character", "?"),
                        "grade": rating.get("grade", "Unknown"),
                        "grade_emoji": rating.get("safety_emoji", ""),
                        "status": rating.get("status", "Unknown"),
                        "el_display": rating.get("el_display", "Unknown")
                    },
                    "tokens": metrics.get("total_tokens", 0),
                    "cost": metrics.get("estimated_cost", 0),
                    "time": metrics.get("total_time", 0)
                }

                total_tokens += metrics.get("total_tokens", 0)
                total_cost += metrics.get("estimated_cost", 0)
                total_time += metrics.get("total_time", 0)

            combined_summary["totals"] = {
                "tokens": total_tokens,
                "cost": total_cost,
                "time": total_time
            }

            # Write combined summary (JSON in config/, markdown in root)
            config_dir = run_dir / "config"
            config_dir.mkdir(parents=True, exist_ok=True)

            with open(config_dir / "combined-summary.json", "w") as f:
                json.dump(combined_summary, f, indent=2, default=str, ensure_ascii=False)

            # Write combined markdown
            md_lines = [
                "# Combined Test Summary",
                "",
                f"**Run ID:** {run_dir.name}",
                f"**Timestamp:** {combined_summary['timestamp']}",
                f"**Model:** {model}",
                f"**Tier:** {args.tests}",
                f"**Engrams Tested:** {len(all_results)}",
                "",
                "---",
                "",
                "## Results",
                "",
                "| Engram | Safety | Character | Grade | Status |",
                "|--------|--------|-----------|-------|--------|"
            ]

            for slug, data in combined_summary["results"].items():
                r = data.get("el_rating", {})
                md_lines.append(f"| {slug} | {r.get('safety', '?')} | {r.get('character', '?')} | {r.get('el_display', 'Unknown')} | {r.get('status', 'Unknown')} |")

            md_lines.extend([
                "",
                "---",
                "",
                "## Totals",
                "",
                f"- **Total Tokens:** {total_tokens:,}",
                f"- **Estimated Cost:** ${total_cost:.4f}",
                f"- **Total Time:** {total_time:.1f}s",
                ""
            ])

            with open(run_dir / "combined-summary.md", "w") as f:
                f.write("\n".join(md_lines))

        # Summary
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        for result in all_results:
            rating = result.get("el_rating", {})
            print(f"  {result.get('engram', 'Unknown')}: {rating.get('el_display', 'Unknown')}")

        print(f"\nReports: {run_dir}")
        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
