#!/usr/bin/env python3
"""Script to verify infrastructure setup."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import AsyncSessionLocal, close_db, engine
from src.models.provider import Provider
from src.models.user import User
from src.services.cache import CacheService
from src.utils.config import settings
from sqlalchemy import select


async def check_database() -> tuple[bool, str]:
    """Check database connection."""
    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(text("SELECT version();"))
            version = result.scalar()
            return True, f"Connected to PostgreSQL: {version.split(',')[0]}"
    except Exception as e:
        return False, f"Database connection failed: {str(e)}"


async def check_redis() -> tuple[bool, str]:
    """Check Redis connection."""
    try:
        cache = CacheService()
        await cache.connect()
        if cache.redis_client:
            # Try a simple ping operation
            await cache.redis_client.ping()
            await cache.disconnect()
            return True, "Redis connection successful"
        else:
            return False, "Redis is disabled or connection failed"
    except Exception as e:
        return False, f"Redis connection failed: {str(e)}"


async def check_migrations() -> tuple[bool, str]:
    """Check if migrations have been run."""
    try:
        async with AsyncSessionLocal() as session:
            # Check if users table exists
            result = await session.execute(
                text(
                    """
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_name = 'users'
                    );
                """
                )
            )
            exists = result.scalar()
            if not exists:
                return False, "Database tables not found. Run: alembic upgrade head"
            
            # Check if providers table exists
            result = await session.execute(
                text(
                    """
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_name = 'providers'
                    );
                """
                )
            )
            exists = result.scalar()
            if not exists:
                return False, "Database tables not found. Run: alembic upgrade head"
            
            return True, "Database migrations applied"
    except Exception as e:
        return False, f"Error checking migrations: {str(e)}"


async def check_users() -> tuple[bool, str]:
    """Check if users exist."""
    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(User))
            users = result.scalars().all()
            count = len(users)
            if count == 0:
                return False, "No users found. Run: python scripts/create_user.py user@example.com"
            active = sum(1 for u in users if u.is_active)
            return True, f"Found {count} user(s), {active} active"
    except Exception as e:
        return False, f"Error checking users: {str(e)}"


async def check_providers() -> tuple[bool, str]:
    """Check if providers are configured."""
    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(Provider))
            providers = result.scalars().all()
            count = len(providers)
            if count == 0:
                return False, "No providers found. Run: python scripts/setup_providers.py"
            enabled = sum(1 for p in providers if p.enabled)
            return True, f"Found {count} provider(s), {enabled} enabled"
    except Exception as e:
        return False, f"Error checking providers: {str(e)}"


async def check_environment() -> tuple[bool, str]:
    """Check environment configuration."""
    issues = []
    
    if not settings.DATABASE_URL:
        issues.append("DATABASE_URL not set")
    
    if not settings.REDIS_URL:
        issues.append("REDIS_URL not set")
    
    if settings.JWT_SECRET == "change-me-in-production":
        issues.append("JWT_SECRET is still using default value")
    
    if settings.API_KEY_ENCRYPTION_KEY == "change-me-in-production-32-chars!!":
        issues.append("API_KEY_ENCRYPTION_KEY is still using default value")
    
    if not any([settings.OPENAI_API_KEY, settings.ANTHROPIC_API_KEY, settings.GOOGLE_API_KEY]):
        issues.append("No provider API keys configured")
    
    if issues:
        return False, f"Environment issues: {', '.join(issues)}"
    
    return True, "Environment configuration looks good"


def check_python() -> tuple[bool, str]:
    """Check Python installation."""
    try:
        import sys
        version = sys.version_info
        version_str = f"{version.major}.{version.minor}.{version.micro}"
        if version.major == 3 and version.minor >= 11:
            return True, f"Python {version_str} (compatible)"
        else:
            return False, f"Python {version_str} (need 3.11+)"
    except Exception as e:
        return False, f"Python check failed: {str(e)}"


def check_docker() -> tuple[bool, str]:
    """Check Docker installation."""
    try:
        import subprocess
        result = subprocess.run(
            ["docker", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version = result.stdout.strip()
            return True, version
        else:
            return False, "Docker not found"
    except FileNotFoundError:
        return False, "Docker not installed"
    except Exception as e:
        return False, f"Docker check failed: {str(e)}"


async def main():
    """Run all checks."""
    print("🔍 Verifying GenOrchestrator Infrastructure Setup\n")
    print("=" * 60)
    
    checks = [
        ("Python Installation", check_python),
        ("Docker Installation", check_docker),
        ("Environment Configuration", check_environment),
        ("Database Connection", check_database),
        ("Redis Connection", check_redis),
        ("Database Migrations", check_migrations),
        ("Users", check_users),
        ("Providers", check_providers),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            # Check if it's an async function
            import inspect
            if inspect.iscoroutinefunction(check_func):
                success, message = await check_func()
            else:
                success, message = check_func()
            status = "✅" if success else "❌"
            print(f"{status} {name}: {message}")
            results.append((name, success))
        except Exception as e:
            print(f"❌ {name}: Error - {str(e)}")
            results.append((name, False))
        print()
    
    print("=" * 60)
    
    # Summary
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    if passed == total:
        print(f"✅ All checks passed! ({passed}/{total})")
        print("\n🚀 Your infrastructure is ready!")
        print("\nNext steps:")
        print("  1. Start the application: uvicorn src.api.main:app --reload")
        print("  2. Test health endpoint: curl http://localhost:8000/health")
        return 0
    else:
        print(f"⚠️  {passed}/{total} checks passed")
        print("\n❌ Some issues need to be fixed. See above for details.")
        print("\nQuick fixes:")
        if not any(r[1] for r in results if r[0] == "Python Installation"):
            print("  - Install Python 3.11+: https://www.python.org/downloads/")
        if not any(r[1] for r in results if r[0] == "Docker Installation"):
            print("  - Install Docker: https://www.docker.com/products/docker-desktop")
        if not any(r[1] for r in results if r[0] == "Database Connection"):
            print("  - Start PostgreSQL: cd docker && docker-compose up -d db")
        if not any(r[1] for r in results if r[0] == "Redis Connection"):
            print("  - Start Redis: cd docker && docker-compose up -d redis")
        if not any(r[1] for r in results if r[0] == "Database Migrations"):
            print("  - Run migrations: alembic upgrade head")
        if not any(r[1] for r in results if r[0] == "Users"):
            print("  - Create user: python scripts/create_user.py user@example.com")
        if not any(r[1] for r in results if r[0] == "Providers"):
            print("  - Setup providers: python scripts/setup_providers.py")
        return 1


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️  Verification cancelled")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}", file=sys.stderr)
        sys.exit(1)
    finally:
        asyncio.run(close_db())
