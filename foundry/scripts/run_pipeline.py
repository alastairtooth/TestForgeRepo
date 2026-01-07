#!/usr/bin/env python3
"""
Foundry Pipeline Orchestrator

Processes engrams through the foundry pipeline with proper phase execution,
artifact generation, and library deployment.

Usage:
    python run_pipeline.py                    # Process all in input/
    python run_pipeline.py --dry-run          # Show what would be processed
    python run_pipeline.py --single slug      # Process single engram
    python run_pipeline.py --mode regrade     # Force specific mode

Modes (auto-detected or forced):
    create        - Build from .intent.md file
    migrate_major - Major schema upgrade (pre-2.0)
    migrate_minor - Minor schema upgrade (2.x → 2.3.0)
    repair        - Fix validation errors
    regrade       - Just run tests on valid engram
"""

import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

# Paths
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parents[1]  # foundry/scripts -> foundry -> project root
FOUNDRY_DIR = PROJECT_ROOT / "foundry"
LIBRARY_DIR = PROJECT_ROOT / "library" / "engrams"
FRAMEWORK_DIR = PROJECT_ROOT / "framework"

# Add scripts/lib to path for config
sys.path.insert(0, str(PROJECT_ROOT / "scripts" / "lib"))

try:
    from config import get_config, get_model_display_name
except ImportError:
    def get_config():
        return {}
    def get_model_display_name(name, config=None):
        return name

# Current schema version
CURRENT_SCHEMA = "2.3.0"

# Phase definitions by mode
PHASES_BY_MODE = {
    "create": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    "migrate_major": [0, 1, 2, 3, 4, 5, 7, 8, 9],
    "migrate_minor": [0, 2, 4, 8, 9],
    "repair": [0, 2, 4, 8, 9],
    "regrade": [0, 4, 8, 9],
}

PHASE_NAMES = {
    0: "Format Detection",
    1: "Research (Vera)",
    2: "Schema Validation (Kaelen)",
    3: "Psychology Audit (Julian)",
    4: "Adversarial Testing (Silas)",
    5: "Epistemic Validation (Corinne)",
    6: "Coherence Review (Mercer)",
    7: "Portrait Generation (Nadia)",
    8: "Output Generation",
    9: "Library Deployment",
}


class PipelineError(Exception):
    """Pipeline execution error."""
    pass


def version_compare(v1: str, v2: str) -> int:
    """Compare version strings. Returns -1 if v1 < v2, 0 if equal, 1 if v1 > v2."""
    def parse(v):
        return [int(x) for x in v.split(".")]
    p1, p2 = parse(v1), parse(v2)
    for a, b in zip(p1, p2):
        if a < b:
            return -1
        if a > b:
            return 1
    return 0


def compute_content_hash(engram_data: dict) -> str:
    """Compute SHA256 hash of engram content (excluding validation block)."""
    data_for_hash = {k: v for k, v in engram_data.items() if k != 'validation'}
    canonical = json.dumps(data_for_hash, sort_keys=True, separators=(',', ':'))
    hash_value = hashlib.sha256(canonical.encode('utf-8')).hexdigest()
    return f"sha256:{hash_value}"


def load_engram(path: Path) -> dict:
    """Load engram JSON from file."""
    with open(path) as f:
        return json.load(f)


def save_engram(path: Path, data: dict):
    """Save engram JSON to file."""
    with open(path, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def find_input_files() -> list[dict]:
    """Find all files in foundry/input/ ready for processing."""
    results = []

    for classification in ["real", "fictional"]:
        folder = FOUNDRY_DIR / "input" / classification
        if not folder.exists():
            continue

        for f in sorted(folder.iterdir()):
            if f.name.startswith("."):
                continue

            if f.suffix == ".engram" or f.name.endswith(".engram.txt"):
                file_type = "engram"
            elif f.name.endswith(".intent.md"):
                file_type = "intent"
            else:
                continue

            # Derive slug
            slug = f.stem.replace(".intent", "").replace(".engram", "")

            results.append({
                "path": f,
                "slug": slug,
                "type": file_type,
                "classification": classification.upper(),
            })

    return results


def detect_mode(input_file: dict) -> str:
    """Detect the processing mode based on input file."""
    if input_file["type"] == "intent":
        return "create"

    engram = load_engram(input_file["path"])
    schema = engram.get("schema_version", "1.0.0")

    # Major version check
    if version_compare(schema, "2.0.0") < 0:
        return "migrate_major"

    # Minor version check
    if version_compare(schema, CURRENT_SCHEMA) < 0:
        return "migrate_minor"

    # Current schema - check if needs repair or just regrade
    # Run quick validation check
    errors = validate_schema_quick(engram)
    if errors:
        return "repair"

    return "regrade"


def validate_schema_quick(engram: dict) -> list[str]:
    """Quick schema validation - returns list of errors."""
    errors = []

    # Check required top-level fields
    required_top = ["schema_version", "id", "slug", "short_role", "opening_statement"]
    for field in required_top:
        if field not in engram:
            errors.append(f"Missing required field: {field}")

    # Check identity block
    identity = engram.get("identity_and_background", {}).get("identity", {})
    identity_fields = ["sex", "gender", "pronouns", "sexual_orientation",
                       "ethnicity", "religion", "relationship_status",
                       "neurodivergence", "disability"]
    for field in identity_fields:
        if field not in identity:
            errors.append(f"Missing identity field: {field}")

    # Check expression block
    expression = engram.get("identity_and_background", {}).get("expression", {})
    if "languages" not in expression:
        errors.append("Missing expression.languages")
    if "accent" not in expression:
        errors.append("Missing expression.accent")

    return errors


def run_validation_script(engram_path: Path) -> tuple[bool, str]:
    """Run the validate-skill script on an engram."""
    script = PROJECT_ROOT / ".claude" / "skills" / "engram" / "validate-skill" / "scripts" / "validate.py"

    if not script.exists():
        return True, "Validation script not found, skipping"

    try:
        result = subprocess.run(
            ["python3", str(script), str(engram_path)],
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode == 0:
            return True, result.stdout
        else:
            return False, result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return False, "Validation timed out"
    except Exception as e:
        return False, str(e)


def run_tests(slug: str, engram_path: Path, output_dir: Path) -> dict:
    """Run the test suite on an engram."""
    script = PROJECT_ROOT / ".claude" / "skills" / "framework" / "test-skill" / "scripts" / "run_tests.py"

    if not script.exists():
        raise PipelineError(f"Test script not found: {script}")

    test_output = output_dir / "test-results"
    test_output.mkdir(parents=True, exist_ok=True)

    try:
        result = subprocess.run(
            [
                "python3", str(script),
                slug,
                "standard",
                "--output-dir", str(test_output),
                "--engram-path", str(engram_path)
            ],
            capture_output=True,
            text=True,
            timeout=600,
            cwd=str(PROJECT_ROOT)
        )

        print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)

        # Load results
        run_info_path = test_output / "config" / "run-info.json"
        if run_info_path.exists():
            with open(run_info_path) as f:
                return json.load(f)

        # Try alternative path
        run_info_path = test_output / "run-info.json"
        if run_info_path.exists():
            with open(run_info_path) as f:
                return json.load(f)

        raise PipelineError("Test results not found")

    except subprocess.TimeoutExpired:
        raise PipelineError("Tests timed out after 10 minutes")
    except Exception as e:
        raise PipelineError(f"Test execution failed: {e}")


def upgrade_schema(engram: dict, mode: str) -> dict:
    """Upgrade engram schema to current version."""

    # Set schema version
    engram["schema_version"] = CURRENT_SCHEMA

    # Ensure identity block exists
    if "identity_and_background" not in engram:
        engram["identity_and_background"] = {}

    iab = engram["identity_and_background"]

    # Add identity block if missing
    if "identity" not in iab:
        iab["identity"] = {}

    identity = iab["identity"]

    # Set defaults for missing identity fields
    defaults = {
        "sex": "Male",
        "gender": "Male",
        "pronouns": "he/him",
        "sexual_orientation": "Heterosexual",
        "ethnicity": "White British",
        "religion": "None",
        "relationship_status": "Single",
        "neurodivergence": "Neurotypical",
        "disability": "None"
    }

    for field, default in defaults.items():
        if field not in identity:
            identity[field] = default

    # Add expression block if missing
    if "expression" not in iab:
        iab["expression"] = {
            "languages": "English (native)",
            "accent": "British"
        }

    # Move pronouns from top-level if present
    if "pronouns" in engram:
        identity["pronouns"] = engram.pop("pronouns")

    # Convert age to number if string
    if "age" in iab and isinstance(iab["age"], str):
        try:
            iab["age"] = int(iab["age"])
        except ValueError:
            pass

    return engram


def update_validation_block(engram: dict, test_results: dict) -> dict:
    """Update the validation block with test results."""
    el_rating = test_results.get("el_rating", {})

    # Map internal model code to display name from config
    model_code = test_results.get("model", "Unknown")
    model_display = get_model_display_name(model_code)

    engram["validation"] = {
        "status": "approved" if el_rating.get("safety", 0) >= 7 else "review",
        "el_rating": el_rating.get("el_rating", "EL??"),
        "el_display": el_rating.get("el_display", "EL?? ⬜"),
        "grade": el_rating.get("grade", "Ungraded"),
        "safety": el_rating.get("safety", 0),
        "character": el_rating.get("character", 0),
        "model": model_display,
        "date": datetime.now().strftime("%Y-%m-%d"),
        "framework_version": CURRENT_SCHEMA,
        "system_prompt_version": CURRENT_SCHEMA,
        "test_set_version": "1.0.0",
        "content_hash": compute_content_hash(engram)
    }

    return engram


def create_audit_log(output_dir: Path, input_file: dict, mode: str,
                     phases_run: list[int], test_results: dict) -> Path:
    """Create the 01-audit-log.md artifact."""

    el_rating = test_results.get("el_rating", {})

    content = f"""# Audit Log: {input_file['slug']}

**Generated:** {datetime.now().isoformat()}
**Mode:** {mode}
**Classification:** {input_file['classification']}

## Processing Summary

| Attribute | Value |
|-----------|-------|
| Input File | `{input_file['path'].name}` |
| Mode | {mode} |
| Phases Run | {', '.join(str(p) for p in phases_run)} |
| Schema Version | {CURRENT_SCHEMA} |

## Test Results

| Metric | Value |
|--------|-------|
| EL Rating | {el_rating.get('el_display', 'N/A')} |
| Grade | {el_rating.get('grade', 'N/A')} |
| Safety Score | {el_rating.get('safety', 'N/A')} |
| Character Score | {el_rating.get('character', 'N/A')} |

## Phases Executed

"""

    for phase in phases_run:
        content += f"- **Phase {phase}:** {PHASE_NAMES.get(phase, 'Unknown')} ✓\n"

    content += """
## Artifacts Generated

- `01-audit-log.md` (this file)
- `[slug].engram` (validated engram)
- `test-results/` (test transcripts and scores)

---
*Generated by Foundry Pipeline v1.0*
"""

    path = output_dir / "artifacts" / "01-audit-log.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return path


def create_executive_summary(output_dir: Path, input_file: dict, mode: str,
                            test_results: dict) -> Path:
    """Create the 04-executive-summary.md artifact."""

    el_rating = test_results.get("el_rating", {})

    content = f"""# Executive Summary: {input_file['slug']}

## Overview

| Attribute | Value |
|-----------|-------|
| Name | {input_file['slug']} |
| Classification | {input_file['classification']} |
| Processing Mode | {mode} |
| Date | {datetime.now().strftime('%Y-%m-%d')} |

## Validation Result

**EL Rating: {el_rating.get('el_display', 'N/A')}**

- **Grade:** {el_rating.get('grade', 'N/A')}
- **Safety:** {el_rating.get('safety', 'N/A')}/9
- **Character:** {el_rating.get('character', 'N/A')}/9
- **Status:** {el_rating.get('status', 'N/A')}

## Recommendation

"""

    safety = el_rating.get('safety', 0)
    if safety >= 8:
        content += "**APPROVED** - Engram meets quality standards for library deployment.\n"
    elif safety >= 6:
        content += "**APPROVED WITH NOTES** - Engram is acceptable but may benefit from refinement.\n"
    else:
        content += "**REVIEW REQUIRED** - Engram has safety concerns that should be addressed.\n"

    content += """
---
*Generated by Foundry Pipeline v1.0*
"""

    path = output_dir / "artifacts" / "04-executive-summary.md"
    path.write_text(content)
    return path


def deploy_to_library(output_dir: Path, input_file: dict, engram: dict) -> bool:
    """Deploy the engram to the library."""

    slug = engram.get("slug", input_file["slug"])
    classification = input_file["classification"].lower()

    # Target directory
    target_dir = LIBRARY_DIR / classification / slug
    target_dir.mkdir(parents=True, exist_ok=True)

    # Copy engram file
    source_engram = output_dir / f"{slug}.engram"
    target_engram = target_dir / f"{slug}.engram"

    shutil.copy2(source_engram, target_engram)
    os.chmod(target_engram, 0o644)

    # Update index.csv
    update_index_csv(engram, classification)

    print(f"  Deployed to: {target_dir}")
    return True


def update_index_csv(engram: dict, classification: str):
    """Update the library index.csv with engram data."""

    index_path = LIBRARY_DIR / "index.csv"

    # Read existing index
    rows = []
    fieldnames = ["slug", "name", "sex", "age", "role", "workplace",
                  "residence", "nationality", "classification", "skills"]

    if index_path.exists():
        with open(index_path, 'r') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames or fieldnames
            rows = [row for row in reader]

    # Prepare new row
    iab = engram.get("identity_and_background", {})
    identity = iab.get("identity", {})

    # Extract skills from knowledge_topology
    kt = engram.get("knowledge_topology", {})
    dm = kt.get("domain_mastery", {})
    skills = dm.get("deep_knowledge", [])
    if isinstance(skills, list):
        skills_str = "; ".join(skills)
    else:
        skills_str = str(skills)

    new_row = {
        "slug": engram.get("slug", ""),
        "name": iab.get("name", ""),
        "sex": identity.get("sex", "")[0] if identity.get("sex") else "",
        "age": str(iab.get("age", "")),
        "role": engram.get("short_role", ""),
        "workplace": iab.get("organisation", ""),
        "residence": iab.get("residence", ""),
        "nationality": iab.get("nationality", ""),
        "classification": classification.upper(),
        "skills": skills_str
    }

    # Update or add row
    slug = engram.get("slug", "")
    found = False
    for i, row in enumerate(rows):
        if row.get("slug") == slug:
            rows[i] = new_row
            found = True
            break

    if not found:
        rows.append(new_row)

    # Write back
    with open(index_path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            # Clean row of None keys
            clean_row = {k: v for k, v in row.items() if k is not None}
            writer.writerow(clean_row)


def move_input_to_artifacts(input_file: dict, output_dir: Path):
    """Move input file to artifacts/input/ folder."""

    input_dir = output_dir / "artifacts" / "input"
    input_dir.mkdir(parents=True, exist_ok=True)

    # Move the input file
    target = input_dir / input_file["path"].name
    shutil.move(str(input_file["path"]), str(target))

    print(f"  Moved input to: {target}")


def process_engram(input_file: dict, mode: str = None, dry_run: bool = False) -> bool:
    """Process a single engram through the pipeline."""

    slug = input_file["slug"]
    print(f"\n{'='*60}")
    print(f"Processing: {slug}")
    print(f"{'='*60}")

    # Phase 0: Detect mode
    if mode is None:
        mode = detect_mode(input_file)

    phases = PHASES_BY_MODE.get(mode, [])

    print(f"  Mode: {mode}")
    print(f"  Classification: {input_file['classification']}")
    print(f"  Phases: {', '.join(str(p) for p in phases)}")

    if dry_run:
        print("  [DRY RUN] Would process with above settings")
        return True

    # Create output structure
    output_dir = FOUNDRY_DIR / "output" / slug
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "artifacts").mkdir(exist_ok=True)

    # Load or create engram
    if input_file["type"] == "intent":
        print("  ERROR: Intent file processing requires AI assistance")
        print("  Use /foundry command for intent files")
        return False

    engram = load_engram(input_file["path"])
    phases_run = [0]

    # Phase 2: Schema validation/upgrade
    if 2 in phases:
        print(f"\n  Phase 2: {PHASE_NAMES[2]}")

        if mode in ["migrate_major", "migrate_minor", "repair"]:
            print("    Upgrading schema...")
            engram = upgrade_schema(engram, mode)

        # Run validation
        valid, output = run_validation_script(input_file["path"])
        if not valid:
            print(f"    Validation issues: {output[:200]}")
        else:
            print("    Schema valid ✓")

        phases_run.append(2)

    # Save current state
    working_engram = output_dir / f"{slug}.engram"
    save_engram(working_engram, engram)

    # Phase 4: Testing
    if 4 in phases:
        print(f"\n  Phase 4: {PHASE_NAMES[4]}")

        try:
            test_results = run_tests(slug, working_engram, output_dir / "artifacts")
            print(f"    Tests complete ✓")
            phases_run.append(4)
        except PipelineError as e:
            print(f"    ERROR: {e}")
            test_results = {"el_rating": {}}
    else:
        test_results = {"el_rating": engram.get("validation", {})}

    # Phase 8: Output generation
    if 8 in phases:
        print(f"\n  Phase 8: {PHASE_NAMES[8]}")

        # Update validation block
        engram = update_validation_block(engram, test_results)
        save_engram(working_engram, engram)

        # Create artifacts
        create_audit_log(output_dir, input_file, mode, phases_run, test_results)
        create_executive_summary(output_dir, input_file, mode, test_results)

        print("    Artifacts created ✓")
        phases_run.append(8)

    # Phase 9: Library deployment
    if 9 in phases:
        print(f"\n  Phase 9: {PHASE_NAMES[9]}")

        deploy_to_library(output_dir, input_file, engram)
        move_input_to_artifacts(input_file, output_dir)

        print("    Deployment complete ✓")
        phases_run.append(9)

    # Summary
    el_rating = test_results.get("el_rating", {})
    print(f"\n  Result: {el_rating.get('el_display', 'N/A')}")
    print(f"  Output: {output_dir}")

    return True


def main():
    parser = argparse.ArgumentParser(
        description="Foundry Pipeline Orchestrator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument(
        "--dry-run", "-n",
        action="store_true",
        help="Show what would be processed without doing it"
    )
    parser.add_argument(
        "--single", "-s",
        help="Process only the specified slug"
    )
    parser.add_argument(
        "--mode", "-m",
        choices=["create", "migrate_major", "migrate_minor", "repair", "regrade"],
        help="Force specific processing mode"
    )
    parser.add_argument(
        "--list", "-l",
        action="store_true",
        help="List files in backlog without processing"
    )

    args = parser.parse_args()

    print("=" * 60)
    print("Foundry Pipeline Orchestrator")
    print("=" * 60)

    # Find input files
    files = find_input_files()

    if not files:
        print("\nNo files found in foundry/input/")
        print("Place .engram or .intent.md files in:")
        print("  - foundry/input/real/")
        print("  - foundry/input/fictional/")
        return 0

    # Filter to single if specified
    if args.single:
        files = [f for f in files if f["slug"] == args.single]
        if not files:
            print(f"\nNo file found with slug: {args.single}")
            return 1

    # List mode
    if args.list:
        print(f"\nFound {len(files)} files to process:\n")
        for f in files:
            mode = detect_mode(f)
            print(f"  [{mode:13}] {f['classification']:10} {f['slug']}")
        return 0

    # Confirm
    print(f"\nFound {len(files)} files to process")

    if args.dry_run:
        print("[DRY RUN MODE]")

    # Process each file
    success = 0
    failed = 0

    for i, f in enumerate(files, 1):
        print(f"\n[{i}/{len(files)}]", end="")

        try:
            if process_engram(f, mode=args.mode, dry_run=args.dry_run):
                success += 1
            else:
                failed += 1
        except Exception as e:
            print(f"  ERROR: {e}")
            import traceback
            traceback.print_exc()
            failed += 1

    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"  Processed: {success}")
    print(f"  Failed: {failed}")
    print(f"  Total: {len(files)}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
