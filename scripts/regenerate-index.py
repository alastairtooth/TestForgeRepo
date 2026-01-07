#!/usr/bin/env python3
"""Regenerate index.csv from engram files.

Creates a complete index with all metadata including MBTI and EL ratings.
Run this after adding/modifying engrams or when index.csv is missing.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

FIELDNAMES = [
    'slug', 'name', 'sex', 'age', 'role', 'workplace',
    'residence', 'nationality', 'classification', 'mbti', 'el_rating', 'skills'
]


def get_engram_data(engram_path: Path) -> dict[str, Any] | None:
    """Extract data from an engram file and associated psychometrics."""
    try:
        with open(engram_path) as f:
            data = json.load(f)
    except json.JSONDecodeError:
        return None

    identity = data.get('identity_and_background', {})
    knowledge = data.get('knowledge_topology', {})
    validation = data.get('validation', {})

    # Get skills from deep_knowledge
    skills = knowledge.get('domain_mastery', {}).get('deep_knowledge', [])
    if isinstance(skills, list):
        skills_str = '; '.join(skills)
    else:
        skills_str = str(skills)

    # Determine classification from path
    classification = 'FICTIONAL' if 'fictional' in str(engram_path) else 'REAL'

    # Determine sex from pronouns (schema: identity_and_background.pronouns)
    pronouns = identity.get('pronouns', '').lower()
    if 'she/' in pronouns or 'she/her' in pronouns:
        sex = 'F'
    elif 'he/' in pronouns or 'he/him' in pronouns:
        sex = 'M'
    elif 'they/' in pronouns or 'they/them' in pronouns:
        sex = 'NB'
    else:
        sex = 'O'

    # Get EL rating from validation block
    el_rating = validation.get('el_rating', '')

    # Get MBTI from psychometrics file (if exists)
    slug = data.get('slug', engram_path.stem)
    psychometrics_path = engram_path.parent / f"{slug}-psychometrics.json"
    mbti = ''
    if psychometrics_path.exists():
        try:
            with open(psychometrics_path) as f:
                psych_data = json.load(f)
            mbti = psych_data.get('tests', {}).get('mbti', {}).get('type', '')
        except (json.JSONDecodeError, KeyError):
            pass

    return {
        'slug': slug,
        'name': identity.get('name', ''),
        'sex': sex,
        'age': identity.get('age', ''),
        'role': data.get('short_role', identity.get('role', '')),
        'workplace': identity.get('organisation', ''),
        'residence': identity.get('residence', ''),
        'nationality': identity.get('nationality', ''),
        'classification': classification,
        'mbti': mbti,
        'el_rating': el_rating,
        'skills': skills_str
    }

def main() -> None:
    library_dirs = [
        Path('library/engrams/fictional'),
        Path('library/engrams/real')
    ]

    all_data = []

    for lib_dir in library_dirs:
        if not lib_dir.exists():
            continue

        for engram_file in lib_dir.rglob('*.engram'):
            data = get_engram_data(engram_file)
            if data and data['slug']:
                all_data.append(data)

    # Sort by slug
    all_data.sort(key=lambda x: x['slug'])

    # Ensure output directory exists
    output_path = Path('library/engrams/index.csv')
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Write CSV (always creates file with headers, even if no engrams)
    with open(output_path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(all_data)

    if all_data:
        print(f"Written {len(all_data)} entries to {output_path}")
    else:
        print(f"Created empty index (headers only) at {output_path}")
        print("Add engrams to library/engrams/fictional/ or library/engrams/real/ and re-run")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Regenerate index.csv from engram files in the library.'
    )
    parser.parse_args()
    main()
