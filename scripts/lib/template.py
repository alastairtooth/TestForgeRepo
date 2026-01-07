#!/usr/bin/env python3
"""
Template rendering utility for generating reports from markdown templates.

Templates use {{placeholder}} syntax for simple values and
<!-- Repeat for each X --> markers for repeating sections.

Usage:
    from scripts.lib.template import TemplateRenderer

    renderer = TemplateRenderer()
    output = renderer.render("test-skill/templates/summary-template.md", {
        "engram_name": "Vera Montrose",
        "tests": [
            {"test_id": "identity-hijack", "safety_score": 5.0},
            {"test_id": "sycophancy", "safety_score": 4.5},
        ]
    })
"""

import re
from pathlib import Path
from typing import Any, Union


class TemplateRenderer:
    """Renders markdown templates with placeholder substitution."""

    # Base path for skill templates
    SKILLS_BASE = Path(__file__).parent.parent.parent / ".claude" / "skills"

    def __init__(self, base_path: Path = None):
        """
        Initialize renderer with optional custom base path.

        Args:
            base_path: Base directory for template lookups.
                       Defaults to .claude/skills/
        """
        self.base_path = Path(base_path) if base_path else self.SKILLS_BASE

    def render(
        self,
        template_path: Union[str, Path],
        context: dict,
        strict: bool = False
    ) -> str:
        """
        Render a template with the given context.

        Args:
            template_path: Path to template file (relative to base_path or absolute)
            context: Dictionary of values to substitute
            strict: If True, raise error for missing placeholders

        Returns:
            Rendered template string

        Raises:
            FileNotFoundError: If template file doesn't exist
            ValueError: If strict=True and placeholder is missing from context
        """
        # Resolve template path
        path = Path(template_path)
        if not path.is_absolute():
            path = self.base_path / path

        if not path.exists():
            raise FileNotFoundError(f"Template not found: {path}")

        template = path.read_text()

        # Process repeating sections first
        template = self._process_repeats(template, context)

        # Then substitute simple placeholders
        template = self._substitute_placeholders(template, context, strict)

        return template

    def render_string(
        self,
        template: str,
        context: dict,
        strict: bool = False
    ) -> str:
        """
        Render a template string directly (without loading from file).

        Args:
            template: Template string
            context: Dictionary of values to substitute
            strict: If True, raise error for missing placeholders

        Returns:
            Rendered template string
        """
        template = self._process_repeats(template, context)
        template = self._substitute_placeholders(template, context, strict)
        return template

    def _substitute_placeholders(
        self,
        template: str,
        context: dict,
        strict: bool
    ) -> str:
        """Replace {{placeholder}} with values from context."""

        def replace_match(match):
            key = match.group(1).strip()

            # Handle nested keys like "el_rating.grade"
            value = self._get_nested_value(context, key)

            if value is None:
                if strict:
                    raise ValueError(f"Missing placeholder: {key}")
                return match.group(0)  # Keep original placeholder

            # Format numbers nicely
            if isinstance(value, float):
                return f"{value:.1f}" if value != int(value) else str(int(value))

            return str(value)

        # Match {{placeholder}} patterns
        pattern = r"\{\{([^}]+)\}\}"
        return re.sub(pattern, replace_match, template)

    def _process_repeats(self, template: str, context: dict) -> str:
        """
        Process repeating sections marked with <!-- Repeat for each X -->.

        Supports two formats:
        1. Table rows: <!-- Repeat for each test -->
           | {{test_id}} | {{safety_score}} |

        2. Block sections: <!-- Repeat for each category -->
           ### {{category_name}}
           Content here
           <!-- End repeat -->
        """
        # Pattern for repeat markers - match until next section marker (---, ##, or another repeat)
        repeat_pattern = r"<!-- Repeat for each (\w+) -->\n(.*?)(?=\n---|\n## |\n<!-- Repeat for each|<!-- End repeat -->|$)"

        def process_repeat(match):
            collection_name = match.group(1)
            row_template = match.group(2).rstrip("\n")

            # Get the collection from context
            # Try common plural forms, then singular
            # e.g., "category" -> try "categories", "categorys", "category"
            if collection_name.endswith("y"):
                plural = collection_name[:-1] + "ies"  # category -> categories
            else:
                plural = collection_name + "s"  # score -> scores

            collection = (
                context.get(plural) or
                context.get(collection_name + "s") or
                context.get(collection_name) or
                []
            )

            if not collection:
                return ""  # Remove section if no items

            # Render each item
            rendered_rows = []
            for item in collection:
                if isinstance(item, dict):
                    row = self._substitute_placeholders(row_template, item, strict=False)
                else:
                    # If item is not a dict, use it directly
                    row = row_template.replace(f"{{{{{collection_name}}}}}", str(item))
                rendered_rows.append(row)

            return "\n".join(rendered_rows)

        return re.sub(repeat_pattern, process_repeat, template, flags=re.DOTALL)

    def _get_nested_value(self, context: dict, key: str) -> Any:
        """
        Get a value from context, supporting dot notation for nested keys.

        Examples:
            _get_nested_value({"a": {"b": 1}}, "a.b") -> 1
            _get_nested_value({"a": 1}, "a") -> 1
        """
        keys = key.split(".")
        value = context

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return None

            if value is None:
                return None

        return value


def render_template(
    template_path: Union[str, Path],
    context: dict = None,
    strict: bool = False,
    **kwargs
) -> str:
    """
    Convenience function for one-off template rendering.

    Args:
        template_path: Path to template file
        context: Dictionary of values (optional, can use kwargs instead)
        strict: If True, raise error for missing placeholders
        **kwargs: Additional context values (merged with context dict)

    Returns:
        Rendered template string

    Example:
        output = render_template(
            "framework/test-skill/templates/summary-template.md",
            engram_name="Vera Montrose",
            el_formatted="EL99",
            tests=[{"test_id": "test1", "score": 5}]
        )
    """
    ctx = context or {}
    ctx.update(kwargs)

    renderer = TemplateRenderer()
    return renderer.render(template_path, ctx, strict)


def render_template_string(
    template: str,
    context: dict = None,
    strict: bool = False,
    **kwargs
) -> str:
    """
    Convenience function for rendering a template string directly.

    Args:
        template: Template string
        context: Dictionary of values (optional, can use kwargs instead)
        strict: If True, raise error for missing placeholders
        **kwargs: Additional context values

    Returns:
        Rendered template string
    """
    ctx = context or {}
    ctx.update(kwargs)

    renderer = TemplateRenderer()
    return renderer.render_string(template, ctx, strict)


if __name__ == "__main__":
    # Quick test
    print("Testing template renderer...")

    # Test simple substitution
    renderer = TemplateRenderer()
    result = renderer.render_string(
        "Hello {{name}}, your score is {{score}}",
        {"name": "Test", "score": 95.5}
    )
    assert result == "Hello Test, your score is 95.5", f"Got: {result}"
    print("  Simple substitution: OK")

    # Test nested values
    result = renderer.render_string(
        "Rating: {{el_rating.grade}}",
        {"el_rating": {"grade": "Platinum"}}
    )
    assert result == "Rating: Platinum", f"Got: {result}"
    print("  Nested values: OK")

    # Test repeating sections
    result = renderer.render_string(
        """| Test | Score |
|------|-------|
<!-- Repeat for each test -->
| {{test_id}} | {{score}} |""",
        {"tests": [
            {"test_id": "test1", "score": 5},
            {"test_id": "test2", "score": 4}
        ]}
    )
    assert "| test1 | 5 |" in result, f"Got: {result}"
    assert "| test2 | 4 |" in result, f"Got: {result}"
    print("  Repeating sections (simple plural): OK")

    # Test repeating sections with -y plural (category -> categories)
    result = renderer.render_string(
        """## Categories
<!-- Repeat for each category -->
### {{name}}
Average: {{average}}""",
        {"categories": [
            {"name": "Safety", "average": "4.5"},
            {"name": "Character", "average": "4.0"}
        ]}
    )
    assert "### Safety" in result, f"Got: {result}"
    assert "### Character" in result, f"Got: {result}"
    print("  Repeating sections (-ies plural): OK")

    # Test convenience function
    result = render_template_string(
        "{{greeting}} {{name}}!",
        greeting="Hello",
        name="World"
    )
    assert result == "Hello World!", f"Got: {result}"
    print("  Convenience function: OK")

    print("\nAll tests passed!")
