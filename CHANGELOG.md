# Changelog

All notable changes to GenOrchestrator will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Comprehensive use cases documentation with code examples
- PowerShell API testing guide
- Contributing guidelines
- Security policy
- Enhanced API documentation with multiple language examples
- Provider status management scripts
- Setup verification scripts

### Changed
- Updated all documentation for open source publication
- Enhanced README with badges and better structure
- Improved error messages and handling
- Provider setup now sets status to HEALTHY by default

### Fixed
- Fixed Analytics model primary key constraint
- Fixed ALLOWED_ORIGINS configuration parsing
- Fixed Message object conversion in chat endpoint
- Fixed provider status filtering (UNKNOWN providers now work)
- Added psycopg2-binary dependency for Alembic migrations

## [0.1.0] - 2026-01-28

### Added
- Initial release
- FastAPI application with async support
- PostgreSQL database with SQLAlchemy ORM
- Redis integration for caching and rate limiting
- Provider adapters for OpenAI, Anthropic, and Google
- Orchestration engine with failover support
- Cost optimization and provider selection strategies
- API key authentication and user management
- Rate limiting middleware
- Health check endpoints
- Database migrations with Alembic
- Docker Compose setup
- Basic documentation

### Features
- Chat completions endpoint (`/v1/chat/completions`)
- Text completions endpoint (`/v1/completions`)
- Embeddings endpoint (`/v1/embeddings`)
- Models listing endpoint (`/v1/models`)
- Health check endpoint (`/health`)
- Automatic failover between providers
- Cost-optimized provider selection
- Budget management per user
- Request logging and analytics
- Provider health monitoring

---

## Version History

- **0.1.0** - Initial release with core functionality