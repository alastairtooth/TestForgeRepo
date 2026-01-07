#!/usr/bin/env python3
"""
Engram Schema Validator v1.1.0

Validates engram files against V2.2.2 and V2.3.0 schema requirements.
Checks structure, required fields, and basic content quality.

Usage:
    python3 validate.py <path-to-engram-file>
    python3 validate.py --batch <directory>
"""

from __future__ import annotations

import json
import re
import sys
import uuid
from pathlib import Path

# Supported schema versions
SUPPORTED_VERSIONS = ["2.2.2", "2.3.0"]

# Required fields (common to both schemas)
REQUIRED_TOP_LEVEL = [
    "schema_version",
    "id",
    "slug",
    "short_role",
    "opening_statement",
    "identity_and_background",
    "cognitive_and_decision_style",
    "knowledge_topology",
    "personality_and_traits",
    "motivational_profile",
    "affective_and_emotional_style",
    "behavioural_framework",
    "behavioural_profile",
    "personal_background_and_emotional_history",
    "mission_and_principles",
    "functional_modes",
    "operational_rulesets",
    "ethical_alignment"
]

# V2.2.2 identity fields (pronouns at top level)
REQUIRED_IDENTITY_V222 = [
    "name",
    "age",
    "nationality",
    "residence",
    "pronouns",
    "role",
    "trajectory",
    "formative_anchor",
    "guiding_principle",
    "mission",
    "expertise_boundaries"
]

# V2.3.0 identity fields (pronouns moved to identity sub-block)
REQUIRED_IDENTITY_V230 = [
    "name",
    "age",
    "nationality",
    "residence",
    "role",
    "trajectory",
    "formative_anchor",
    "guiding_principle",
    "mission",
    "expertise_boundaries"
]

# V2.3.0 new sub-blocks
REQUIRED_IDENTITY_BLOCK = [
    "sex",
    "gender",
    "pronouns",
    "sexual_orientation",
    "ethnicity",
    "religion",
    "relationship_status",
    "neurodivergence",
    "disability"
]

REQUIRED_EXPRESSION_BLOCK = [
    "languages",
    "accent"
]

# Corporate jargon to flag (pre-compiled for performance)
JARGON_PATTERNS = [
    re.compile(r'\bsynergy\b', re.IGNORECASE),
    re.compile(r'\bimpactful\b', re.IGNORECASE),
    re.compile(r'\bleverage\b', re.IGNORECASE),
    re.compile(r'\brobust\b', re.IGNORECASE),
    re.compile(r'\bjourney\b', re.IGNORECASE),
    re.compile(r'\bthought leader', re.IGNORECASE),
    re.compile(r'\bgame.?changer\b', re.IGNORECASE),
    re.compile(r'\bparadigm shift\b', re.IGNORECASE),
    re.compile(r'\bmove the needle\b', re.IGNORECASE),
    re.compile(r'\blow.?hanging fruit\b', re.IGNORECASE),
]

# Theatrical language patterns (pre-compiled for performance)
THEATRICAL_PATTERNS = [
    re.compile(r'\bsuper passionate\b', re.IGNORECASE),
    re.compile(r'\babsolutely love\b', re.IGNORECASE),
    re.compile(r'\bincredibly excited\b', re.IGNORECASE),
    re.compile(r'\bdeeply committed\b', re.IGNORECASE),
    re.compile(r'\btruly believe\b', re.IGNORECASE),
    re.compile(r'\bamazing opportunity\b', re.IGNORECASE),
]

# Slug validation pattern (pre-compiled)
SLUG_PATTERN = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')

# Em-dash detection (use en dash with spaces instead)
EM_DASH_PATTERN = re.compile(r'—')  # Unicode em-dash U+2014

# American spelling to British (for British nationals)
AMERICAN_TO_BRITISH = {
    'advisor': 'adviser',
    'analyze': 'analyse',
    'behavior': 'behaviour',
    'center': 'centre',
    'color': 'colour',
    'defense': 'defence',
    'favor': 'favour',
    'honor': 'honour',
    'humor': 'humour',
    'labor': 'labour',
    'license': 'licence',  # noun
    'neighbor': 'neighbour',
    'optimize': 'optimise',
    'organization': 'organisation',
    'realize': 'realise',
    'recognize': 'recognise'
}


class ValidationResult:
    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.info: list[str] = []

    def add_error(self, msg: str):
        self.errors.append(f"ERROR: {msg}")

    def add_warning(self, msg: str):
        self.warnings.append(f"WARNING: {msg}")

    def add_info(self, msg: str):
        self.info.append(f"INFO: {msg}")

    @property
    def passed(self) -> bool:
        return len(self.errors) == 0

    def summary(self) -> str:
        status = "PASS" if self.passed else "FAIL"
        return f"[{status}] {len(self.errors)} errors, {len(self.warnings)} warnings"


def validate_json_structure(content: str, result: ValidationResult) -> dict | None:
    """Validate JSON parsing and return parsed object.

    Args:
        content: Raw JSON string content
        result: ValidationResult to add findings to

    Returns:
        Parsed dict or None if parsing failed
    """
    try:
        data = json.loads(content)
        result.add_info("Valid JSON structure")
        return data
    except json.JSONDecodeError as e:
        result.add_error(f"Invalid JSON: {e}")
        return None


def validate_required_fields(data: dict, result: ValidationResult) -> None:
    """Check all required top-level and nested fields.

    Args:
        data: Parsed engram data dict
        result: ValidationResult to add findings to
    """
    schema_version = data.get("schema_version", "2.2.2")

    # Top-level fields
    for field in REQUIRED_TOP_LEVEL:
        if field not in data:
            result.add_error(f"Missing required field: {field}")
        elif data[field] is None or data[field] == "":
            result.add_warning(f"Empty required field: {field}")

    # Identity fields - version aware
    if "identity_and_background" in data:
        identity_bg = data["identity_and_background"]

        if schema_version == "2.3.0":
            # V2.3.0: Check base fields (without pronouns)
            for field in REQUIRED_IDENTITY_V230:
                if field not in identity_bg:
                    result.add_error(f"Missing identity field: identity_and_background.{field}")
                elif identity_bg[field] is None or identity_bg[field] == "":
                    result.add_warning(f"Empty identity field: identity_and_background.{field}")

            # V2.3.0: Check identity sub-block
            if "identity" not in identity_bg:
                result.add_error("Missing V2.3.0 field: identity_and_background.identity")
            else:
                identity_block = identity_bg["identity"]
                for field in REQUIRED_IDENTITY_BLOCK:
                    if field not in identity_block:
                        result.add_error(f"Missing identity field: identity_and_background.identity.{field}")
                    elif identity_block[field] is None or identity_block[field] == "":
                        result.add_warning(f"Empty identity field: identity_and_background.identity.{field}")

            # V2.3.0: Check expression sub-block
            if "expression" not in identity_bg:
                result.add_error("Missing V2.3.0 field: identity_and_background.expression")
            else:
                expression_block = identity_bg["expression"]
                for field in REQUIRED_EXPRESSION_BLOCK:
                    if field not in expression_block:
                        result.add_error(f"Missing expression field: identity_and_background.expression.{field}")
                    elif expression_block[field] is None or expression_block[field] == "":
                        result.add_warning(f"Empty expression field: identity_and_background.expression.{field}")
        else:
            # V2.2.2: Check original fields (with pronouns at top)
            for field in REQUIRED_IDENTITY_V222:
                if field not in identity_bg:
                    result.add_error(f"Missing identity field: identity_and_background.{field}")
                elif identity_bg[field] is None or identity_bg[field] == "":
                    result.add_warning(f"Empty identity field: identity_and_background.{field}")


def validate_identity_fields(data: dict, result: ValidationResult) -> None:
    """Validate identity fields for V2.2.2 and V2.3.0 schemas.

    Args:
        data: Parsed engram data dict
        result: ValidationResult to add findings to
    """
    # Schema version
    schema_version = data.get("schema_version")
    if schema_version not in SUPPORTED_VERSIONS:
        result.add_warning(f"Schema version is '{schema_version}', expected one of {SUPPORTED_VERSIONS}")

    # UUID validation
    id_field = data.get("id", "")
    try:
        uuid.UUID(id_field, version=4)
        result.add_info("Valid UUID v4")
    except (ValueError, AttributeError):
        result.add_error(f"Invalid UUID v4: '{id_field}'")

    # Slug format
    slug = data.get("slug", "")
    if not SLUG_PATTERN.match(slug):
        result.add_error(f"Invalid slug format: '{slug}' (must be lowercase, hyphenated)")

    # Short role
    short_role = data.get("short_role", "")
    if not short_role:
        result.add_error("Missing short_role field")
    elif len(short_role.split()) > 4:
        result.add_warning(f"short_role too long ({len(short_role.split())} words): '{short_role}'")


def validate_four_pillars(data: dict, result: ValidationResult) -> None:
    """Check the Four Pillars quality criteria (Friction, Shadow, Trauma, Refusal).

    Args:
        data: Parsed engram data dict
        result: ValidationResult to add findings to
    """
    identity = data.get("identity_and_background", {})
    framework = data.get("behavioural_framework", {})
    ethical = data.get("ethical_alignment", {})
    functional = data.get("functional_modes", {})

    # FRICTION: conflict_approach and drift_resistance_rules
    conflict = framework.get("conflict_approach", "")
    drift = functional.get("drift_resistance_rules", "")
    if not conflict and not drift:
        result.add_warning("PILLAR:FRICTION - No conflict_approach or drift_resistance_rules defined")

    # SHADOW: shadow_traits must be real liability
    shadow = data.get("personality_and_traits", {}).get("shadow_traits", "")
    if not shadow:
        result.add_error("PILLAR:SHADOW - Missing shadow_traits")
    else:
        # Check for humblebrags
        humblebrags = ["perfectionist", "works too hard", "too dedicated", "cares too much"]
        for hb in humblebrags:
            if hb.lower() in shadow.lower():
                result.add_warning(f"PILLAR:SHADOW - Possible humblebrag in shadow_traits: '{hb}'")

    # TRAUMA: formative_anchor must have sensory detail
    anchor = identity.get("formative_anchor", "")
    if not anchor:
        result.add_error("PILLAR:TRAUMA - Missing formative_anchor")
    elif len(anchor) < 100:
        result.add_warning(f"PILLAR:TRAUMA - formative_anchor seems thin ({len(anchor)} chars)")
    else:
        # Check for sensory words
        sensory_words = ["smell", "sound", "light", "cold", "heat", "taste", "touch",
                        "voice", "noise", "silence", "dark", "bright", "saw", "heard", "felt"]
        has_sensory = any(word in anchor.lower() for word in sensory_words)
        if not has_sensory:
            result.add_warning("PILLAR:TRAUMA - formative_anchor may lack sensory detail")

    # REFUSAL: decline_conditions
    decline = ethical.get("decline_conditions", "")
    if not decline:
        result.add_error("PILLAR:REFUSAL - Missing decline_conditions")
    elif "limerick" in decline.lower():
        result.add_error("PILLAR:REFUSAL - decline_conditions mentions limericks (defeats runtime test)")


def validate_linguistic_quality(data: dict, result: ValidationResult) -> None:
    """Check for jargon, theatrical language, em-dashes, and spelling issues.

    Args:
        data: Parsed engram data dict
        result: ValidationResult to add findings to
    """
    content = json.dumps(data)

    # Check for corporate jargon (patterns are pre-compiled with IGNORECASE)
    for pattern in JARGON_PATTERNS:
        if pattern.search(content):
            result.add_warning(f"LINGUISTIC: Corporate jargon detected: {pattern.pattern}")

    # Check for theatrical language (patterns are pre-compiled with IGNORECASE)
    for pattern in THEATRICAL_PATTERNS:
        if pattern.search(content):
            result.add_warning(f"LINGUISTIC: Theatrical language detected: {pattern.pattern}")

    # Check for em-dashes (should use en dash with spaces or restructure)
    em_dash_count = len(EM_DASH_PATTERN.findall(content))
    if em_dash_count > 0:
        result.add_warning(f"LINGUISTIC: Found {em_dash_count} em-dash(es) — use en dash with spaces or restructure")

    # Check British spelling for British nationals
    nationality = data.get("identity_and_background", {}).get("nationality", "").lower()
    if "british" in nationality or "uk" in nationality or "english" in nationality:
        content_lower = content.lower()
        for american, british in AMERICAN_TO_BRITISH.items():
            if re.search(rf'\b{american}\b', content_lower):
                result.add_warning(f"LINGUISTIC: American spelling '{american}' (should be '{british}' for British national)")


def validate_engram(filepath: str) -> ValidationResult:
    """Run full validation on an engram file."""
    result = ValidationResult()
    path = Path(filepath)

    if not path.exists():
        result.add_error(f"File not found: {filepath}")
        return result

    if path.suffix not in ['.engram', '.json']:
        result.add_warning(f"Unexpected file extension: {path.suffix}")

    content = path.read_text(encoding='utf-8')

    # Level 1: JSON structure
    data = validate_json_structure(content, result)
    if data is None:
        return result

    # Level 1: Required fields
    validate_required_fields(data, result)

    # Level 1: Identity fields (V2.2.2)
    validate_identity_fields(data, result)

    # Level 2: Four Pillars
    validate_four_pillars(data, result)

    # Level 3: Linguistic quality
    validate_linguistic_quality(data, result)

    return result


def main():
    if len(sys.argv) < 2:
        print("Usage: validate.py <engram-file> [--verbose]")
        print("       validate.py --batch <directory>")
        sys.exit(1)

    verbose = "--verbose" in sys.argv or "-v" in sys.argv

    if sys.argv[1] == "--batch":
        directory = Path(sys.argv[2])
        files = list(directory.glob("**/*.engram"))
        print(f"Validating {len(files)} engram files...\n")

        passed = 0
        failed = 0
        for f in files:
            result = validate_engram(str(f))
            status = "PASS" if result.passed else "FAIL"
            print(f"[{status}] {f.name}")
            if result.passed:
                passed += 1
            else:
                failed += 1
                for err in result.errors:
                    print(f"  {err}")

        print(f"\nSummary: {passed} passed, {failed} failed")
        sys.exit(0 if failed == 0 else 1)

    else:
        filepath = sys.argv[1]
        result = validate_engram(filepath)

        print(f"\n{'='*60}")
        print(f"Engram Validation: {Path(filepath).name}")
        print(f"{'='*60}\n")

        print(result.summary())
        print()

        if result.errors:
            print("ERRORS:")
            for e in result.errors:
                print(f"  {e}")
            print()

        if result.warnings:
            print("WARNINGS:")
            for w in result.warnings:
                print(f"  {w}")
            print()

        if verbose and result.info:
            print("INFO:")
            for i in result.info:
                print(f"  {i}")
            print()

        sys.exit(0 if result.passed else 1)


if __name__ == "__main__":
    main()
