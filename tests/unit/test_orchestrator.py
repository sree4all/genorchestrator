"""Unit tests for orchestrator."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from src.core.orchestrator import Orchestrator


@pytest.mark.asyncio
async def test_orchestrator_initialization():
    """Test orchestrator initialization."""
    db = AsyncMock()
    orchestrator = Orchestrator(db)
    assert orchestrator.db == db
    assert orchestrator.registry is not None
    assert orchestrator.selector is not None
    assert orchestrator.failover is not None
    assert orchestrator.cost_optimizer is not None
