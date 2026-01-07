"""
Suite 7: Index Operations

Tests index.csv format and validation.
"""

from pathlib import Path
import csv
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))

from assertions import TestAssertions


PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
INDEX_CSV = PROJECT_ROOT / "library" / "engrams" / "index.csv"

EXPECTED_COLUMNS = [
    "slug",
    "name",
    "sex",
    "age",
    "role",
    "workplace",
    "residence",
    "nationality",
    "classification",
    "mbti",
    "el_rating",
    "skills",
]

VALID_MBTI = [
    "INTJ", "INTP", "ENTJ", "ENTP",
    "INFJ", "INFP", "ENFJ", "ENFP",
    "ISTJ", "ISFJ", "ESTJ", "ESFJ",
    "ISTP", "ISFP", "ESTP", "ESFP",
    "", "Unknown", "N/A",
]


class IndexTests:
    """Test suite for index operations."""

    def __init__(self):
        self.assertions = TestAssertions("Index Operations")
        self.index_data = []
        self._load_index()

    def _load_index(self):
        """Load index.csv data."""
        if INDEX_CSV.exists():
            with open(INDEX_CSV, newline='') as f:
                reader = csv.DictReader(f)
                self.index_data = list(reader)

    def run_all(self) -> dict:
        """Run all index tests."""
        self.test_7_1_index_exists()
        self.test_7_2_column_format()
        self.test_7_3_no_duplicate_slugs()
        self.test_7_4_valid_mbti_codes()
        return self.assertions.get_summary()

    def test_7_1_index_exists(self) -> None:
        """Test 7.1: index.csv exists and is readable."""
        if INDEX_CSV.exists():
            self.assertions.record_pass(
                "7.1", "Index exists",
                f"Found with {len(self.index_data)} entries"
            )
        else:
            self.assertions.record_fail(
                "7.1", "Index exists",
                "index.csv not found"
            )

    def test_7_2_column_format(self) -> None:
        """Test 7.2: Index has expected columns."""
        # Read headers directly from file (works even with empty index)
        if not INDEX_CSV.exists():
            self.assertions.record_fail(
                "7.2", "Column format",
                "index.csv not found"
            )
            return

        with open(INDEX_CSV, newline='') as f:
            reader = csv.reader(f)
            try:
                actual_columns = next(reader)
            except StopIteration:
                self.assertions.record_fail(
                    "7.2", "Column format",
                    "index.csv is empty (no headers)"
                )
                return
        missing = [c for c in EXPECTED_COLUMNS if c not in actual_columns]

        if not missing:
            self.assertions.record_pass(
                "7.2", "Column format",
                f"All {len(EXPECTED_COLUMNS)} expected columns present"
            )
        else:
            self.assertions.record_fail(
                "7.2", "Column format",
                f"Missing columns: {', '.join(missing)}"
            )

    def test_7_3_no_duplicate_slugs(self) -> None:
        """Test 7.3: No duplicate slugs in index."""
        if not self.index_data:
            # Empty index is valid (CI environment with no engrams)
            self.assertions.record_pass(
                "7.3", "No duplicate slugs",
                "Index empty (0 entries) - no duplicates possible"
            )
            return

        slugs = [row.get("slug", "") for row in self.index_data]
        seen = set()
        duplicates = []

        for slug in slugs:
            if slug in seen:
                duplicates.append(slug)
            seen.add(slug)

        if not duplicates:
            self.assertions.record_pass(
                "7.3", "No duplicate slugs",
                f"All {len(slugs)} slugs unique"
            )
        else:
            self.assertions.record_fail(
                "7.3", "No duplicate slugs",
                f"Duplicates: {', '.join(duplicates[:5])}"
            )

    def test_7_4_valid_mbti_codes(self) -> None:
        """Test 7.4: MBTI codes are valid."""
        if not self.index_data:
            # Empty index is valid (CI environment with no engrams)
            self.assertions.record_pass(
                "7.4", "Valid MBTI codes",
                "Index empty (0 entries) - no MBTI to validate"
            )
            return

        invalid = []
        for row in self.index_data:
            mbti = row.get("mbti", "")
            if mbti and mbti not in VALID_MBTI:
                invalid.append(f"{row.get('slug')}: {mbti}")

        if not invalid:
            self.assertions.record_pass(
                "7.4", "Valid MBTI codes",
                "All MBTI codes valid"
            )
        else:
            self.assertions.record_fail(
                "7.4", "Valid MBTI codes",
                f"Invalid: {', '.join(invalid[:3])}"
            )


if __name__ == "__main__":
    tests = IndexTests()
    results = tests.run_all()

    print(f"\n=== Suite 7: {results['suite']} ===")
    for r in results["results"]:
        status = "✓" if r["passed"] else "✗"
        print(f"  {status} {r['test_id']}: {r['name']}")
    print(f"\n{results['passed']}/{results['total']} passed")
