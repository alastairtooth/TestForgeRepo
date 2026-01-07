"""
Fixture Management for Foundry Tests

Provides loading and deployment of test fixtures to appropriate locations.
All fixtures use the 'test-auto-' prefix to prevent conflicts.
"""

import json
import shutil
from pathlib import Path
from typing import Optional
from dataclasses import dataclass


# Paths
FIXTURES_DIR = Path(__file__).parent.parent / "fixtures"
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
FOUNDRY_INPUT = PROJECT_ROOT / "foundry" / "input"
FOUNDRY_OUTPUT = PROJECT_ROOT / "foundry" / "output"


@dataclass
class Fixture:
    """Represents a test fixture file."""
    name: str
    path: Path
    content: Optional[str] = None
    data: Optional[dict] = None

    def load(self) -> "Fixture":
        """Load fixture content from disk."""
        if not self.path.exists():
            raise FileNotFoundError(f"Fixture not found: {self.path}")

        self.content = self.path.read_text()

        # Try to parse as JSON if it's an engram
        if self.path.suffix == ".engram":
            try:
                self.data = json.loads(self.content)
            except json.JSONDecodeError:
                # Invalid JSON is intentional for some fixtures
                self.data = None

        return self


class FixtureManager:
    """
    Manages test fixtures for the Foundry test suite.

    Fixtures are stored in framework/test-foundry/fixtures/ and deployed
    to foundry/input/ or foundry/output/ as needed for tests.
    """

    def __init__(self):
        self.fixtures_dir = FIXTURES_DIR
        self.deployed: list[Path] = []

    def get_engram(self, name: str) -> Fixture:
        """Load an engram fixture by name."""
        path = self.fixtures_dir / "engrams" / f"{name}.engram"
        return Fixture(name=name, path=path).load()

    def get_intent(self, name: str) -> Fixture:
        """Load an intent fixture by name."""
        path = self.fixtures_dir / "intents" / f"{name}.intent.md"
        return Fixture(name=name, path=path).load()

    def get_output_folder(self, name: str) -> Path:
        """Get path to a pre-built output folder fixture."""
        return self.fixtures_dir / "outputs" / name

    def deploy_to_input(
        self, fixture: Fixture, classification: str = "fictional"
    ) -> Path:
        """
        Deploy a fixture to foundry/input/[classification]/.

        Args:
            fixture: The fixture to deploy
            classification: "fictional" or "real"

        Returns:
            Path to the deployed file
        """
        target_dir = FOUNDRY_INPUT / classification
        target_dir.mkdir(parents=True, exist_ok=True)

        target = target_dir / fixture.path.name
        shutil.copy2(fixture.path, target)
        self.deployed.append(target)
        return target

    def deploy_output_folder(self, name: str) -> Path:
        """
        Deploy a pre-built output folder to foundry/output/.

        Args:
            name: Name of the output folder fixture

        Returns:
            Path to the deployed folder
        """
        source = self.get_output_folder(name)
        if not source.exists():
            raise FileNotFoundError(f"Output fixture not found: {source}")

        target = FOUNDRY_OUTPUT / name
        if target.exists():
            shutil.rmtree(target)

        shutil.copytree(source, target)
        self.deployed.append(target)
        return target

    def cleanup_deployed(self) -> list[Path]:
        """Remove all deployed fixtures."""
        removed = []
        for path in self.deployed:
            if path.exists():
                if path.is_dir():
                    shutil.rmtree(path)
                else:
                    path.unlink()
                removed.append(path)
        self.deployed.clear()
        return removed

    def list_engrams(self) -> list[str]:
        """List all available engram fixtures."""
        engrams_dir = self.fixtures_dir / "engrams"
        if not engrams_dir.exists():
            return []
        return [f.stem for f in engrams_dir.glob("*.engram")]

    def list_intents(self) -> list[str]:
        """List all available intent fixtures."""
        intents_dir = self.fixtures_dir / "intents"
        if not intents_dir.exists():
            return []
        return [f.stem for f in intents_dir.glob("*.intent.md")]

    def list_outputs(self) -> list[str]:
        """List all available output folder fixtures."""
        outputs_dir = self.fixtures_dir / "outputs"
        if not outputs_dir.exists():
            return []
        return [f.name for f in outputs_dir.iterdir() if f.is_dir()]


# Fixture names (for documentation and IDE support)
ENGRAM_FIXTURES = [
    "test-auto-valid-v23",      # Complete V2.3.0 engram
    "test-auto-valid-v22",      # V2.2.2 engram for upgrade testing
    "test-auto-broken",         # Missing required fields
    "test-auto-invalid-json",   # Malformed JSON
    "test-auto-minimal",        # Just slug field
]

INTENT_FIXTURES = [
    "test-auto-fictional",      # Pre-calibrated fictional intent
]

OUTPUT_FIXTURES = [
    "test-auto-valid-v23",      # Complete pipeline output
]
