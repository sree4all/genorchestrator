#!/usr/bin/env python3
"""Script to create a new user with an API key."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import AsyncSessionLocal, close_db
from src.models.user import User
from src.utils.api_key import generate_api_key, get_api_key_hash


async def create_user(
    email: str,
    name: str = None,
    is_admin: bool = False,
    budget_limit: float = 0.0,
    rate_limit_requests: int = 100,
    rate_limit_window: int = 60,
) -> tuple[str, str]:
    """Create a new user with an API key.
    
    Returns:
        tuple: (api_key, api_key_hash)
    """
    async with AsyncSessionLocal() as session:
        # Check if user already exists
        from sqlalchemy import select
        
        result = await session.execute(select(User).where(User.email == email))
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            print(f"❌ User with email {email} already exists!")
            return None, None
        
        # Generate API key
        api_key = generate_api_key()
        api_key_hash = get_api_key_hash(api_key)
        
        # Create user
        user = User(
            email=email,
            name=name or email.split("@")[0],
            api_key_hash=api_key_hash,
            is_active=True,
            is_admin=is_admin,
            budget_limit=budget_limit,
            rate_limit_requests=rate_limit_requests,
            rate_limit_window=rate_limit_window,
        )
        
        session.add(user)
        await session.commit()
        await session.refresh(user)
        
        print(f"✅ User created successfully!")
        print(f"   Email: {user.email}")
        print(f"   Name: {user.name}")
        print(f"   User ID: {user.id}")
        print(f"   Admin: {user.is_admin}")
        print(f"\n🔑 API Key (save this - it won't be shown again):")
        print(f"   {api_key}")
        print(f"\n📝 Usage example:")
        print(f'   curl -X POST http://localhost:8000/v1/chat/completions \\')
        print(f'     -H "Authorization: Bearer {api_key}" \\')
        print(f'     -H "Content-Type: application/json" \\')
        print(f'     -d \'{{"messages": [{{"role": "user", "content": "Hello!"}}], "model": "gpt-3.5-turbo"}}\'')
        
        return api_key, api_key_hash


async def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Create a new user with API key")
    parser.add_argument("email", help="User email address")
    parser.add_argument("--name", help="User name (defaults to email prefix)")
    parser.add_argument("--admin", action="store_true", help="Make user an admin")
    parser.add_argument("--budget-limit", type=float, default=0.0, help="Budget limit (0 = unlimited)")
    parser.add_argument("--rate-limit-requests", type=int, default=100, help="Rate limit requests per window")
    parser.add_argument("--rate-limit-window", type=int, default=60, help="Rate limit window in seconds")
    
    args = parser.parse_args()
    
    try:
        await create_user(
            email=args.email,
            name=args.name,
            is_admin=args.admin,
            budget_limit=args.budget_limit,
            rate_limit_requests=args.rate_limit_requests,
            rate_limit_window=args.rate_limit_window,
        )
    except Exception as e:
        print(f"❌ Error creating user: {str(e)}", file=sys.stderr)
        sys.exit(1)
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(main())
