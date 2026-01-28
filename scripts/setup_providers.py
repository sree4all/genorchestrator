#!/usr/bin/env python3
"""Script to set up providers with encrypted API keys."""

import asyncio
import sys
from pathlib import Path

# Fix Windows console encoding
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import AsyncSessionLocal, close_db
from src.models.provider import Provider, ProviderStatus, ProviderType
from src.utils.config import settings
from src.utils.encryption import encrypt_api_key


# Default provider configurations
DEFAULT_PROVIDERS = {
    ProviderType.OPENAI: {
        "name": "openai",
        "cost_per_1k_tokens_input": 0.0015,  # gpt-3.5-turbo
        "cost_per_1k_tokens_output": 0.002,
        "supports_streaming": True,
        "supports_embeddings": True,
        "supports_vision": False,
        "priority": 10,
    },
    ProviderType.ANTHROPIC: {
        "name": "anthropic",
        "cost_per_1k_tokens_input": 0.003,  # claude-3-haiku
        "cost_per_1k_tokens_output": 0.015,
        "supports_streaming": True,
        "supports_embeddings": False,
        "supports_vision": True,
        "priority": 8,
    },
    ProviderType.GOOGLE: {
        "name": "google",
        "cost_per_1k_tokens_input": 0.0005,  # gemini-pro
        "cost_per_1k_tokens_output": 0.0015,
        "supports_streaming": True,
        "supports_embeddings": True,
        "supports_vision": True,
        "priority": 7,
    },
}


async def setup_provider(
    provider_type: ProviderType,
    api_key: str = None,
    name: str = None,
    enabled: bool = True,
    priority: int = None,
) -> Provider:
    """Set up a provider with encrypted API key."""
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        
        # Get default config
        default_config = DEFAULT_PROVIDERS.get(provider_type, {})
        provider_name = name or default_config.get("name", provider_type.value)
        
        # Check if provider already exists
        result = await session.execute(select(Provider).where(Provider.name == provider_name))
        existing_provider = result.scalar_one_or_none()
        
        # Get API key from environment if not provided
        if not api_key:
            if provider_type == ProviderType.OPENAI:
                api_key = settings.OPENAI_API_KEY
            elif provider_type == ProviderType.ANTHROPIC:
                api_key = settings.ANTHROPIC_API_KEY
            elif provider_type == ProviderType.GOOGLE:
                api_key = settings.GOOGLE_API_KEY
            else:
                api_key = ""
        
        if not api_key:
            print(f"[WARNING] No API key provided for {provider_name}. Skipping...")
            return None
        
        # Encrypt API key
        encrypted_key = encrypt_api_key(api_key)
        
        if existing_provider:
            # Update existing provider
            existing_provider.api_key_encrypted = encrypted_key
            existing_provider.enabled = enabled
            if priority is not None:
                existing_provider.priority = priority
            else:
                existing_provider.priority = priority or default_config.get("priority", 0)
            
            await session.commit()
            await session.refresh(existing_provider)
            
            print(f"[OK] Updated provider: {provider_name} ({provider_type.value})")
            return existing_provider
        else:
            # Create new provider
            provider = Provider(
                name=provider_name,
                type=provider_type.value,
                api_key_encrypted=encrypted_key,
                status=ProviderStatus.HEALTHY.value,  # Set to HEALTHY by default
                enabled=enabled,
                priority=priority or default_config.get("priority", 0),
                cost_per_1k_tokens_input=default_config.get("cost_per_1k_tokens_input", 0.0),
                cost_per_1k_tokens_output=default_config.get("cost_per_1k_tokens_output", 0.0),
                supports_streaming=default_config.get("supports_streaming", True),
                supports_embeddings=default_config.get("supports_embeddings", False),
                supports_vision=default_config.get("supports_vision", False),
            )
            
            session.add(provider)
            await session.commit()
            await session.refresh(provider)
            
            print(f"[OK] Created provider: {provider_name} ({provider_type.value})")
            print(f"   Priority: {provider.priority}")
            print(f"   Enabled: {provider.enabled}")
            print(f"   Cost (input): ${provider.cost_per_1k_tokens_input}/1k tokens")
            print(f"   Cost (output): ${provider.cost_per_1k_tokens_output}/1k tokens")
            
            return provider


async def setup_all_providers():
    """Set up all providers from environment variables."""
    print("[INFO] Setting up providers...\n")
    
    providers_setup = []
    
    for provider_type in [ProviderType.OPENAI, ProviderType.ANTHROPIC, ProviderType.GOOGLE]:
        try:
            provider = await setup_provider(provider_type)
            if provider:
                providers_setup.append(provider)
        except Exception as e:
            print(f"[ERROR] Error setting up {provider_type.value}: {str(e)}")
    
    print(f"\n[OK] Setup complete! {len(providers_setup)} provider(s) configured.")
    return providers_setup


async def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Set up providers with encrypted API keys")
    parser.add_argument(
        "--provider",
        choices=["openai", "anthropic", "google"],
        help="Set up a specific provider (default: all)",
    )
    parser.add_argument("--api-key", help="API key for the provider (overrides env var)")
    parser.add_argument("--name", help="Custom provider name")
    parser.add_argument("--disabled", action="store_true", help="Create provider as disabled")
    parser.add_argument("--priority", type=int, help="Provider priority (higher = more preferred)")
    
    args = parser.parse_args()
    
    try:
        if args.provider:
            # Set up single provider
            provider_type_map = {
                "openai": ProviderType.OPENAI,
                "anthropic": ProviderType.ANTHROPIC,
                "google": ProviderType.GOOGLE,
            }
            provider_type = provider_type_map[args.provider]
            
            await setup_provider(
                provider_type=provider_type,
                api_key=args.api_key,
                name=args.name,
                enabled=not args.disabled,
                priority=args.priority,
            )
        else:
            # Set up all providers
            await setup_all_providers()
            
    except Exception as e:
        print(f"[ERROR] Error: {str(e)}", file=sys.stderr)
        sys.exit(1)
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(main())
