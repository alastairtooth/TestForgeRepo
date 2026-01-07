#!/usr/bin/env python3
"""Quality audit script - check project files against best practices.

Usage:
    python3 audit.py [--type TYPE] [--format FORMAT]

Types: readme, skill, command, script, all (default)
Formats: markdown (default), json

Output format is defined in templates/audit-report-template.md
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import NamedTuple

# Project root (audit.py -> scripts -> audit-skill -> quality -> skills -> .claude -> root)
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.parent.parent
TEMPLATE_DIR = Path(__file__).parent.parent / "templates"

# Add scripts/lib to path for template import
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
try:
    from lib.template import TemplateRenderer
    TEMPLATE_AVAILABLE = True
except ImportError:
    TEMPLATE_AVAILABLE = False


class AuditResult(NamedTuple):
    """Result of auditing a single file."""
    path: str
    status: str  # 'passed', 'issues', 'missing'
    issues: list[str]


class AuditReport(NamedTuple):
    """Complete audit report for a type."""
    type_name: str
    passed: list[AuditResult]
    issues: list[AuditResult]
    missing: list[AuditResult]


def audit_readmes() -> AuditReport:
    """Audit README files in the project."""
    passed = []
    issues = []
    missing = []

    # Folders that should have READMEs
    required_readme_folders = [
        PROJECT_ROOT,
        PROJECT_ROOT / "foundry",
        PROJECT_ROOT / "library",
        PROJECT_ROOT / "scripts",
        PROJECT_ROOT / "framework",
        PROJECT_ROOT / "docs",
        PROJECT_ROOT / ".claude",
    ]

    # Find all existing READMEs
    existing_readmes = {}
    for readme in PROJECT_ROOT.rglob("README.md"):
        # Skip node_modules, venv, etc.
        rel_parts = readme.relative_to(PROJECT_ROOT).parts
        if 'node_modules' in rel_parts or 'venv' in rel_parts:
            continue
        if '__pycache__' in rel_parts:
            continue
        existing_readmes[readme.resolve()] = readme

    # Check required folders
    for folder in required_readme_folders:
        if not folder.exists():
            continue
        readme_path = (folder / "README.md").resolve()
        if readme_path not in existing_readmes:
            missing.append(AuditResult(
                path=str((folder / "README.md").relative_to(PROJECT_ROOT)),
                status='missing',
                issues=['README.md does not exist']
            ))

    # Check existing READMEs
    for _readme_resolved, readme in existing_readmes.items():
        file_issues = check_readme(readme)
        rel_path = str(readme.relative_to(PROJECT_ROOT))
        if file_issues:
            issues.append(AuditResult(path=rel_path, status='issues', issues=file_issues))
        else:
            passed.append(AuditResult(path=rel_path, status='passed', issues=[]))

    return AuditReport(type_name='README Files', passed=passed, issues=issues, missing=missing)


def check_readme(path: Path) -> list[str]:
    """Check a README against best practices."""
    issues = []
    try:
        content = path.read_text()
    except Exception as e:
        return [f"Cannot read file: {e}"]

    lines = content.strip().split('\n')

    # Check for title (# heading)
    if not lines or not lines[0].startswith('# '):
        issues.append("Missing title (# heading)")

    # Check for description (paragraph after title)
    if len(lines) < 3 or not lines[2].strip():
        issues.append("Missing description paragraph after title")

    # Check for headers (scannable structure)
    header_count = sum(1 for line in lines if line.startswith('## '))
    if header_count < 2 and len(content) > 500:
        issues.append("Lacks structure (fewer than 2 sections for a long README)")

    # Check for outdated markers
    if 'TODO' in content or 'FIXME' in content:
        issues.append("Contains TODO/FIXME markers")

    return issues


def audit_skills() -> AuditReport:
    """Audit SKILL.md files."""
    passed = []
    issues = []
    missing = []

    skills_dir = PROJECT_ROOT / ".claude" / "skills"
    if not skills_dir.exists():
        return AuditReport(type_name='Skills', passed=[], issues=[], missing=[])

    # Find all skill folders (contain SKILL.md)
    for skill_md in skills_dir.rglob("SKILL.md"):
        file_issues = check_skill(skill_md)
        rel_path = str(skill_md.relative_to(PROJECT_ROOT))
        if file_issues:
            issues.append(AuditResult(path=rel_path, status='issues', issues=file_issues))
        else:
            passed.append(AuditResult(path=rel_path, status='passed', issues=[]))

    # Check for skill folders without SKILL.md
    for folder in skills_dir.rglob("*-skill"):
        if folder.is_dir():
            skill_md = folder / "SKILL.md"
            if not skill_md.exists():
                missing.append(AuditResult(
                    path=str(skill_md.relative_to(PROJECT_ROOT)),
                    status='missing',
                    issues=['SKILL.md does not exist']
                ))

    return AuditReport(type_name='Skills', passed=passed, issues=issues, missing=missing)


def check_skill(path: Path) -> list[str]:
    """Check a SKILL.md against best practices."""
    issues = []
    try:
        content = path.read_text()
    except Exception as e:
        return [f"Cannot read file: {e}"]

    # Check for frontmatter
    if not content.startswith('---'):
        issues.append("Missing frontmatter (---)")
    else:
        # Check frontmatter contents
        frontmatter_end = content.find('---', 3)
        if frontmatter_end > 0:
            frontmatter = content[3:frontmatter_end]
            if 'name:' not in frontmatter:
                issues.append("Frontmatter missing 'name' field")
            if 'description:' not in frontmatter:
                issues.append("Frontmatter missing 'description' field")
            # Check description starts with /command
            desc_match = re.search(r'description:\s*(.+)', frontmatter)
            if desc_match and not desc_match.group(1).strip().startswith('/'):
                issues.append("Description should start with /command-name")

    # Check for required sections
    required_sections = ['When to Use', 'Instructions', 'Examples']
    for section in required_sections:
        if f'## {section}' not in content and f'### {section}' not in content:
            issues.append(f"Missing '{section}' section")

    # Check for See Also
    if '## See Also' not in content and '### See Also' not in content:
        issues.append("Missing 'See Also' section")

    return issues


def audit_commands() -> AuditReport:
    """Audit command files."""
    passed = []
    issues = []
    missing = []

    commands_dir = PROJECT_ROOT / ".claude" / "commands"
    if not commands_dir.exists():
        return AuditReport(type_name='Commands', passed=[], issues=[], missing=[])

    # Load engram-help to check command registration
    help_content = ""
    help_path = commands_dir / "engram-help.md"
    if help_path.exists():
        help_content = help_path.read_text()

    for cmd_file in commands_dir.glob("*.md"):
        if cmd_file.name == "engram-help.md":
            continue

        file_issues = check_command(cmd_file, help_content)
        rel_path = str(cmd_file.relative_to(PROJECT_ROOT))
        if file_issues:
            issues.append(AuditResult(path=rel_path, status='issues', issues=file_issues))
        else:
            passed.append(AuditResult(path=rel_path, status='passed', issues=[]))

    return AuditReport(type_name='Commands', passed=passed, issues=issues, missing=missing)


def check_command(path: Path, help_content: str) -> list[str]:
    """Check a command file against best practices."""
    issues = []
    try:
        content = path.read_text()
    except Exception as e:
        return [f"Cannot read file: {e}"]

    lines = content.strip().split('\n')

    # Check first line format: /command-name - description
    if not lines or not lines[0].startswith('/'):
        issues.append("First line should be '/command-name [args] - description'")
    else:
        first_line = lines[0]
        if ' - ' not in first_line:
            issues.append("First line missing description after ' - '")

    # Check for Usage section
    if '## Usage' not in content:
        issues.append("Missing 'Usage' section")

    # Check for Examples section
    if '## Examples' not in content and '## Example' not in content:
        issues.append("Missing 'Examples' section")

    # Check if listed in engram-help
    cmd_name = path.stem  # e.g., 'foundry-cleanup'
    if f'/{cmd_name}' not in help_content:
        issues.append("Not listed in engram-help.md")

    return issues


def audit_scripts() -> AuditReport:
    """Audit script files."""
    passed = []
    issues = []
    missing = []

    scripts_dir = PROJECT_ROOT / "scripts"
    if not scripts_dir.exists():
        return AuditReport(type_name='Scripts', passed=[], issues=[], missing=[])

    # Load scripts README for documentation check
    readme_content = ""
    readme_path = scripts_dir / "README.md"
    if readme_path.exists():
        readme_content = readme_path.read_text()

    # Find all Python and Bash scripts (top-level only, not in lib/)
    for script in scripts_dir.glob("*.py"):
        if script.name == "__init__.py":
            continue
        file_issues = check_script(script, readme_content)
        rel_path = str(script.relative_to(PROJECT_ROOT))
        if file_issues:
            issues.append(AuditResult(path=rel_path, status='issues', issues=file_issues))
        else:
            passed.append(AuditResult(path=rel_path, status='passed', issues=[]))

    for script in scripts_dir.glob("*.sh"):
        file_issues = check_script(script, readme_content)
        rel_path = str(script.relative_to(PROJECT_ROOT))
        if file_issues:
            issues.append(AuditResult(path=rel_path, status='issues', issues=file_issues))
        else:
            passed.append(AuditResult(path=rel_path, status='passed', issues=[]))

    return AuditReport(type_name='Scripts', passed=passed, issues=issues, missing=missing)


def check_script(path: Path, readme_content: str) -> list[str]:
    """Check a script against best practices."""
    issues = []
    try:
        content = path.read_text()
    except Exception as e:
        return [f"Cannot read file: {e}"]

    lines = content.strip().split('\n')

    # Check for shebang
    if not lines or not lines[0].startswith('#!'):
        issues.append("Missing shebang line")

    # Check executable permissions
    if not os.access(path, os.X_OK):
        issues.append("Not executable (missing chmod +x)")

    # Check for --help support
    if '--help' not in content and 'argparse' not in content:
        issues.append("No --help support detected")

    # Check if documented in README
    script_name = path.name
    if script_name not in readme_content:
        issues.append("Not documented in scripts/README.md")

    return issues


def format_markdown(reports: list[AuditReport]) -> str:
    """Format reports as markdown using template."""
    total_passed = sum(len(r.passed) for r in reports)
    total_issues = sum(len(r.issues) for r in reports)
    total_missing = sum(len(r.missing) for r in reports)

    # Build report sections
    report_sections = []
    for report in reports:
        if not report.passed and not report.issues and not report.missing:
            continue

        section_lines = [f"## {report.type_name}", ""]

        if report.passed:
            section_lines.append(f"### Passed ({len(report.passed)})")
            for item in sorted(report.passed, key=lambda x: x.path):
                section_lines.append(f"- {item.path}")
            section_lines.append("")

        if report.issues:
            section_lines.append(f"### Issues ({len(report.issues)})")
            for item in sorted(report.issues, key=lambda x: x.path):
                section_lines.append(f"- **{item.path}**")
                for issue in item.issues:
                    section_lines.append(f"  - {issue}")
            section_lines.append("")

        if report.missing:
            section_lines.append(f"### Missing ({len(report.missing)})")
            for item in sorted(report.missing, key=lambda x: x.path):
                section_lines.append(f"- {item.path}")
            section_lines.append("")

        report_sections.append("\n".join(section_lines))

    # Use template if available
    if TEMPLATE_AVAILABLE:
        try:
            renderer = TemplateRenderer(base_path=TEMPLATE_DIR)
            # Template handles header, we append sections
            header = renderer.render_string(
                "# Quality Audit Report\n\n"
                "**Summary:** {{total_passed}} passed, {{total_issues}} with issues, {{total_missing}} missing\n",
                {
                    "total_passed": total_passed,
                    "total_issues": total_issues,
                    "total_missing": total_missing,
                }
            )
            return header + "\n" + "\n".join(report_sections)
        except Exception:
            pass  # Fall through to inline generation

    # Fallback: generate inline
    lines = [
        "# Quality Audit Report",
        "",
        f"**Summary:** {total_passed} passed, {total_issues} with issues, {total_missing} missing",
        "",
    ]
    lines.append("\n".join(report_sections))
    return '\n'.join(lines)


def format_json(reports: list[AuditReport]) -> str:
    """Format reports as JSON."""
    data = {}
    for report in reports:
        data[report.type_name] = {
            'passed': [{'path': r.path, 'issues': r.issues} for r in report.passed],
            'issues': [{'path': r.path, 'issues': r.issues} for r in report.issues],
            'missing': [{'path': r.path, 'issues': r.issues} for r in report.missing],
        }
    return json.dumps(data, indent=2)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--type', '-t', default='all',
                        choices=['readme', 'skill', 'command', 'script', 'all'],
                        help='What to audit (default: all)')
    parser.add_argument('--format', '-f', default='markdown',
                        choices=['markdown', 'json'],
                        help='Output format (default: markdown)')
    args = parser.parse_args()

    reports = []

    if args.type in ('readme', 'all'):
        reports.append(audit_readmes())

    if args.type in ('skill', 'all'):
        reports.append(audit_skills())

    if args.type in ('command', 'all'):
        reports.append(audit_commands())

    if args.type in ('script', 'all'):
        reports.append(audit_scripts())

    if args.format == 'json':
        print(format_json(reports))
    else:
        print(format_markdown(reports))


if __name__ == '__main__':
    main()
