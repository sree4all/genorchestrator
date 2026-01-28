# First-Time User Questions & Concerns

This document addresses common questions that first-time visitors to the GenOrchestrator repository might have.

## ❓ Common Questions

### Setup & Installation

**Q: Which installation guide should I follow?**
- **A**: Start with [QUICK_START.md](QUICK_START.md) for a 5-minute setup, then refer to [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md) for detailed instructions.

**Q: Do I need Docker?**
- **A**: Docker is recommended but not required. You can install PostgreSQL and Redis manually. See [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md) for both options.

**Q: What Python version do I need?**
- **A**: Python 3.11+ is required. Python 3.12 is recommended for best performance.

**Q: Can I run this without PostgreSQL/Redis?**
- **A**: 
  - **PostgreSQL**: Currently required. The codebase uses SQLAlchemy (database-agnostic ORM) but leverages PostgreSQL-specific features (JSON columns, date types, some SQL syntax). Supporting other databases (MySQL, SQL Server, Oracle) would require migration and query changes.
  
  - **Redis**: Required for rate limiting and caching. However:
    - Caching can be disabled (`CACHE_ENABLED=false`) - application will work but without response caching
    - Rate limiting gracefully degrades if Redis is unavailable (allows requests to proceed)
    - Could be replaced with alternative cache/rate limiting solutions (Memcached, in-memory, etc.) with code modifications
  
  **Enterprise Considerations**: 
  - PostgreSQL and Redis are standard enterprise tools, widely supported, and available on-premises or in cloud (AWS RDS, Azure Database, Google Cloud SQL, etc.)
  - Both are open-source and have strong enterprise support
  - If your organization requires different infrastructure:
    - **Database**: SQLAlchemy provides abstraction, but PostgreSQL-specific features would need to be adapted
    - **Cache**: The caching layer could be abstracted behind an interface to support alternatives
  
  **Future**: Support for additional databases and caching backends is planned based on community needs.

### Configuration

**Q: Do I need API keys in both `.env` and database?**
- **A**: No. Provider API keys in `.env` are used as fallback. For production, configure providers in the database using `scripts/setup_providers.py`. Database configuration takes precedence.

**Q: What format are GenOrchestrator API keys?**
- **A**: GenOrchestrator API keys start with `go_` followed by a random string (e.g., `go_82gOiP5y4h1MY-PIZDHwDwlgCPW714U3vTCDXulPVyQ`). They are generated when you create a user using `scripts/create_user.py`.

**Q: How do I generate secure JWT_SECRET and API_KEY_ENCRYPTION_KEY?**
- **A**: Use Python:
  ```bash
  # JWT_SECRET (32+ characters)
  python -c "import secrets; print(secrets.token_urlsafe(32))"
  
  # API_KEY_ENCRYPTION_KEY (exactly 32 characters)
  python -c "import secrets; print(secrets.token_urlsafe(24)[:32])"
  ```

**Q: What happens if I change API_KEY_ENCRYPTION_KEY after storing keys?**
- **A**: You won't be able to decrypt existing encrypted keys. Only change this before storing any provider keys, or re-encrypt all keys.

### API Usage

**Q: How do I get my API key?**
- **A**: Run `python scripts/create_user.py your@email.com` and save the displayed API key. It starts with `go_`.

**Q: What's the difference between `Bearer` and `ApiKey` authorization?**
- **A**: Both work the same way. Use either format:
  - `Authorization: Bearer go_xxxxxxxxxxxxx`
  - `Authorization: ApiKey go_xxxxxxxxxxxxx`

**Q: How does provider selection work?**
- **A**: By default, GenOrchestrator automatically selects the best provider based on health, priority, and cost. You can override with `provider_preference` parameter:
  - `auto` - Automatic selection (default)
  - `cost_optimized` - Cheapest provider
  - `openai` / `anthropic` / `google` - Specific provider
  - `round_robin` - Rotate between providers

**Q: What happens when a provider fails?**
- **A**: GenOrchestrator automatically retries with another provider (failover). If all providers fail, you'll receive an error response.

### Features

**Q: How do I view analytics?**
- **A**: Analytics are stored in the database. Query the `analytics` table or use the database directly. A dashboard is planned for future releases.

**Q: How does cost optimization work?**
- **A**: GenOrchestrator tracks cost per 1K tokens for each provider and automatically routes to the cheapest provider when `provider_preference: "cost_optimized"` is used.

**Q: How do I set up A/B testing?**
- **A**: A/B testing framework exists in the codebase but requires manual setup via database. Documentation is planned for future releases.

**Q: What happens when budget limit is exceeded?**
- **A**: Requests are rejected with HTTP 402 (Payment Required) when a user's budget limit is exceeded.

### Production Deployment

**Q: How do I deploy in production?**
- **A**: See [docs/deployment.md](docs/deployment.md) for basic deployment. For production:
  1. Use strong passwords (change Docker Compose defaults)
  2. Enable HTTPS/TLS
  3. Configure proper CORS origins
  4. Set up monitoring (Prometheus metrics available at `/metrics`)
  5. Use environment variables instead of `.env` file
  6. Set up database backups

**Q: Is the default Docker password secure?**
- **A**: No! The default password `password` in `docker-compose.yml` is for development only. **Change it in production!**

**Q: How do I enable HTTPS?**
- **A**: Use a reverse proxy (nginx, Traefik) or run behind a load balancer with SSL termination. The application runs HTTP on port 8000 by default.

### Troubleshooting

**Q: Port 8000 is already in use.**
- **A**: Change the port: `uvicorn src.api.main:app --port 8001` or update `PORT` in `.env`.

**Q: Database connection failed.**
- **A**: 
  1. Verify Docker services: `docker-compose ps`
  2. Check `DATABASE_URL` matches Docker Compose settings
  3. Ensure database is healthy: `docker-compose logs db`

**Q: Redis connection failed.**
- **A**: 
  1. Verify Redis is running: `docker-compose ps redis`
  2. Check `REDIS_URL` in `.env`
  3. View logs: `docker-compose logs redis`

**Q: Provider API calls failing.**
- **A**: 
  1. Verify API keys are correct (no extra spaces)
  2. Check provider status: `python scripts/check_providers.py`
  3. Verify billing is set up (for OpenAI/Anthropic)
  4. Check provider health: `curl http://localhost:8000/health`

### Development

**Q: How do I run tests?**
- **A**: 
  ```bash
  pip install -e ".[dev]"
  pytest
  ```

**Q: How do I create a new migration?**
- **A**: 
  ```bash
  alembic revision --autogenerate -m "description"
  alembic upgrade head
  ```

**Q: What's the difference between `requirements.txt` and `pyproject.toml`?**
- **A**: `requirements.txt` is for pip installation. `pyproject.toml` is the modern Python project configuration. Use `pip install -r requirements.txt` for dependencies.

## 📚 Where to Find More Information

- **Quick Setup**: [QUICK_START.md](QUICK_START.md)
- **Detailed Installation**: [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)
- **Environment Config**: [ENV_CONFIGURATION.md](ENV_CONFIGURATION.md)
- **API Reference**: [docs/api.md](docs/api.md)
- **Architecture**: [docs/architecture.md](docs/architecture.md)
- **Use Cases**: [docs/use_cases.md](docs/use_cases.md)
- **Deployment**: [docs/deployment.md](docs/deployment.md)

## 🆘 Still Have Questions?

- Open an issue on [GitHub Issues](https://github.com/sree4all/genorchestrator/issues)
- Check [Troubleshooting](#troubleshooting) section above
- Run `python scripts/verify_setup.py` to diagnose setup issues

---

**Last Updated**: 2026-01-28
