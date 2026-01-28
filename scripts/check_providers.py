#!/usr/bin/env python3
"""Script to check and update provider status."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import AsyncSessionLocal, close_db
from src.models.provider import Provider, ProviderStatus


async def check_and_update_providers():
    """Check provider status and update if needed."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Provider))
        providers = result.scalars().all()
        
        print(f"Found {len(providers)} provider(s):\n")
        
        updated = False
        for provider in providers:
            print(f"  {provider.name}:")
            print(f"    Type: {provider.type}")
            print(f"    Enabled: {provider.enabled}")
            print(f"    Status: {provider.status}")
            
            # Update status to HEALTHY if it's UNKNOWN and provider is enabled
            if provider.status == ProviderStatus.UNKNOWN.value and provider.enabled:
                provider.status = ProviderStatus.HEALTHY.value
                updated = True
                print(f"    -> Updated status to HEALTHY")
            
            print()
        
        if updated:
            await session.commit()
            print("[OK] Provider statuses updated!")
        else:
            print("[INFO] No updates needed.")
        
        # Check if any providers are available
        result = await session.execute(
            select(Provider).where(
                Provider.enabled == True,
                Provider.status.in_([ProviderStatus.HEALTHY.value, ProviderStatus.DEGRADED.value])
            )
        )
        available = result.scalars().all()
        
        print(f"\nAvailable providers: {len(available)}")
        for p in available:
            print(f"  - {p.name} ({p.status})")


if __name__ == "__main__":
    try:
        asyncio.run(check_and_update_providers())
    except Exception as e:
        print(f"[ERROR] Error: {str(e)}", file=sys.stderr)
        sys.exit(1)
    finally:
        asyncio.run(close_db())
