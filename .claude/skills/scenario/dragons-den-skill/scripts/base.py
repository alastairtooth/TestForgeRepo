#!/usr/bin/env python3
"""
Dragons Den Scenario - Base Module

Re-exports from shared scenario_base for backwards compatibility.
"""

# Add scripts/lib to path for shared module import
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).parent.parent
PROJECT_ROOT = SKILL_DIR.parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

# Re-export everything from shared base
from lib.scenario_base import (  # noqa: E402
    AGENT_TIMEOUT,
    PROJECT_ROOT,
    BaseScenario,
    logger,
)

__all__ = ['BaseScenario', 'PROJECT_ROOT', 'AGENT_TIMEOUT', 'logger']
