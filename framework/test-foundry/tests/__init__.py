"""
Foundry Test Suites

Each test file contains a suite of related tests for validating
the refactored foundry architecture.
"""

from .test_01_structure import StructureTests
from .test_02_commands import CommandTests
from .test_03_schema import SchemaTests
from .test_04_modes import ModeTests
from .test_05_artifacts import ArtifactTests
from .test_06_backlog import BacklogTests
from .test_07_index import IndexTests
from .test_08_routing import RoutingTests
from .test_09_cleanup import CleanupTests
from .test_10_errors import ErrorTests

__all__ = [
    'StructureTests',
    'CommandTests',
    'SchemaTests',
    'ModeTests',
    'ArtifactTests',
    'BacklogTests',
    'IndexTests',
    'RoutingTests',
    'CleanupTests',
    'ErrorTests',
]
