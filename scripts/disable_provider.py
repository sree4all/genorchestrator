#!/usr/bin/env python3
"""Script to disable a provider."""

import asyncio
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import AsyncSessionLocal, close_db
from src.models.provider import Provider


async def disable_provider(name: str):
    """Disable a provider by name."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Provider).where(Provider.name == name))
        provider = result.scalar_one_or_none()
        
        if not provider:
            print(f"[ERROR] Provider '{name}' not found")
            return
        
        provider.enabled = False
        await session.commit()
        print(f"[OK] Provider '{name}' disabled")


if __name__ == "__main__":
    provider_name = sys.argv[1] if len(sys.argv) > 1 else "google"
    try:
        asyncio.run(disable_provider(provider_name))
    except Exception as e:
        print(f"[ERROR] Error: {str(e)}", file=sys.stderr)
        sys.exit(1)
    finally:
        asyncio.run(close_db())
