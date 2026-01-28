# Architecture

This document describes the architecture and design of GenOrchestrator.

## Table of Contents

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Components](#components)
- [Data Flow](#data-flow)
- [Technology Stack](#technology-stack)
- [Design Patterns](#design-patterns)
- [Scalability](#scalability)

---

## Overview

GenOrchestrator is designed as a microservices-ready orchestration layer that sits between client applications and multiple GenAI providers. It provides a unified API interface, automatic failover, cost optimization, and enterprise features.

### Key Design Principles

- **Vendor Agnostic**: No lock-in to any single provider
- **High Availability**: Automatic failover ensures 99.9% uptime
- **Cost Efficient**: Intelligent routing minimizes costs
- **Observable**: Comprehensive logging and metrics
- **Secure**: API key management, encryption, audit logs
- **Scalable**: Async architecture supports high throughput

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Client Applications                       │
│  (Web Apps, Mobile Apps, Services, Scripts)                 │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ HTTP/REST API
                     │
┌────────────────────▼────────────────────────────────────────┐
│              API Gateway Layer (FastAPI)                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Authentication Middleware                           │   │
│  │  - API Key Validation                                │   │
│  │  - User Context                                      │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Rate Limiting Middleware                            │   │
│  │  - Per-API-key limits                                │   │
│  │  - Redis-based tracking                              │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Request Routes                                       │   │
│  │  - /v1/chat/completions                              │   │
│  │  - /v1/completions                                   │   │
│  │  - /v1/embeddings                                    │   │
│  │  - /v1/models                                        │   │
│  │  - /health                                           │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ Orchestration
                     │
┌────────────────────▼────────────────────────────────────────┐
│              Orchestration Engine                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Provider Selector                                    │   │
│  │  - Cost-optimized selection                          │   │
│  │  - Priority-based selection                          │   │
│  │  - Round-robin selection                             │   │
│  │  - Auto selection (health + priority)                │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Failover Manager                                    │   │
│  │  - Automatic retry                                    │   │
│  │  - Provider failover                                 │   │
│  │  - Health tracking                                   │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Cost Optimizer                                      │   │
│  │  - Cost calculation                                  │   │
│  │  - Budget enforcement                                │   │
│  │  - Cost tracking                                     │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ Provider Adapters
                     │
┌────────────────────▼────────────────────────────────────────┐
│              Provider Adapter Layer                          │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐       │
│  │   OpenAI     │ │  Anthropic   │ │    Google    │       │
│  │   Adapter    │ │   Adapter    │ │   Adapter    │       │
│  │              │ │              │ │              │       │
│  │ - Chat API   │ │ - Messages   │ │ - Gemini API │       │
│  │ - Completions│ │   API        │ │ - Embeddings │       │
│  │ - Embeddings │ │ - Streaming  │ │ - Chat       │       │
│  └──────────────┘ └──────────────┘ └──────────────┘       │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐ │
│  │  Adapter Registry                                    │ │
│  │  - Provider registration                              │ │
│  │  - API key management                                │ │
│  │  - Health monitoring                                 │ │
│  └──────────────────────────────────────────────────────┘ │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ External APIs
                     │
┌────────────────────▼────────────────────────────────────────┐
│              AI Providers                                    │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐       │
│  │   OpenAI      │ │  Anthropic   │ │    Google    │       │
│  │   API         │ │   API        │ │   Cloud AI   │       │
│  └──────────────┘ └──────────────┘ └──────────────┘       │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│              Data & Infrastructure Layer                     │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐       │
│  │  PostgreSQL  │ │    Redis     │ │   Logging    │       │
│  │              │ │              │ │              │       │
│  │ - Users      │ │ - Rate Limit │ │ - Request    │       │
│  │ - Providers  │ │   Tracking   │ │   Logs       │       │
│  │ - Requests   │ │ - Caching    │ │ - Errors     │       │
│  │ - Analytics  │ │ - Sessions   │ │ - Metrics    │       │
│  └──────────────┘ └──────────────┘ └──────────────┘       │
└─────────────────────────────────────────────────────────────┘
```

---

## Components

### 1. API Gateway Layer

**Technology**: FastAPI

**Responsibilities**:
- Request routing and validation
- Authentication and authorization
- Rate limiting
- Request/response transformation
- Error handling

**Key Files**:
- `src/api/main.py` - Application entry point
- `src/api/middleware/auth.py` - Authentication
- `src/api/middleware/rate_limit.py` - Rate limiting
- `src/api/routes/` - API endpoints

### 2. Orchestration Engine

**Technology**: Python async/await

**Responsibilities**:
- Provider selection based on strategy
- Request routing and failover
- Cost optimization
- A/B testing coordination

**Key Files**:
- `src/core/orchestrator.py` - Main orchestration logic
- `src/core/provider_selector.py` - Provider selection
- `src/core/failover.py` - Failover management
- `src/core/cost_optimizer.py` - Cost calculations

### 3. Provider Adapter Layer

**Technology**: HTTPX (async HTTP client)

**Responsibilities**:
- Provider-specific API communication
- Response normalization
- Error handling
- Health checking

**Key Files**:
- `src/adapters/base.py` - Base adapter interface
- `src/adapters/openai_adapter.py` - OpenAI implementation
- `src/adapters/anthropic_adapter.py` - Anthropic implementation
- `src/adapters/google_adapter.py` - Google implementation
- `src/adapters/registry.py` - Adapter registry

### 4. Data Layer

**Technology**: SQLAlchemy (ORM), PostgreSQL, Redis

**Responsibilities**:
- User management
- Provider configuration
- Request logging
- Analytics and metrics
- Caching

**Key Files**:
- `src/models/` - Database models
- `src/db/session.py` - Database session management
- `src/services/cache.py` - Redis caching

---

## Data Flow

### Request Flow

1. **Client Request**
   ```
   Client → API Gateway → Authentication → Rate Limiting
   ```

2. **Orchestration**
   ```
   Rate Limiting → Route Handler → Orchestrator → Provider Selector
   ```

3. **Provider Selection**
   ```
   Provider Selector → Cost Optimizer → Provider Selection
   ```

4. **Execution**
   ```
   Selected Provider → Adapter → External API → Response
   ```

5. **Response Processing**
   ```
   Response → Normalization → Cost Calculation → Logging → Client
   ```

### Failover Flow

```
Primary Provider (Error)
    ↓
Retry Logic (3 attempts)
    ↓
Failover to Secondary Provider
    ↓
Success → Return Response
    ↓
All Providers Failed → Error Response
```

---

## Technology Stack

### Backend

- **Framework**: FastAPI 0.104+
- **Language**: Python 3.11+
- **Async**: asyncio, asyncpg
- **HTTP Client**: HTTPX
- **ORM**: SQLAlchemy 2.0+
- **Migrations**: Alembic

### Database

- **Primary**: PostgreSQL 15+
- **Cache**: Redis 7+
- **Driver**: asyncpg (async), psycopg2 (sync)

### Infrastructure

- **Containerization**: Docker, Docker Compose
- **Process Manager**: Uvicorn
- **Monitoring**: Prometheus (planned)

### Development

- **Testing**: pytest, pytest-asyncio
- **Linting**: ruff, black, mypy
- **Documentation**: Markdown, FastAPI auto-docs

---

## Design Patterns

### 1. Adapter Pattern

Provider adapters implement a common interface (`BaseAdapter`), allowing easy addition of new providers.

```python
class BaseAdapter:
    async def chat_completion(...) -> Dict[str, Any]
    async def completion(...) -> Dict[str, Any]
    async def embedding(...) -> Dict[str, Any]
```

### 2. Strategy Pattern

Provider selection uses different strategies (cost-optimized, priority-based, round-robin).

### 3. Registry Pattern

Adapter registry manages provider instances and their lifecycle.

### 4. Middleware Pattern

FastAPI middleware handles cross-cutting concerns (auth, rate limiting, logging).

### 5. Repository Pattern

Database models abstract data access (via SQLAlchemy).

---

## Scalability

### Horizontal Scaling

- **Stateless API**: Can run multiple instances behind load balancer
- **Database**: PostgreSQL supports read replicas
- **Cache**: Redis cluster support
- **Async**: Non-blocking I/O supports high concurrency

### Performance Optimizations

- **Connection Pooling**: Database and HTTP connection pools
- **Caching**: Redis caching for frequently accessed data
- **Async Operations**: All I/O operations are async
- **Batch Processing**: Support for batch requests

### Deployment Options

1. **Docker Compose**: Single-server deployment
2. **Kubernetes**: Production-scale deployment (planned)
3. **Bare Metal**: Direct server deployment

---

## Security Architecture

### Authentication

- API key-based authentication
- SHA-256 hashing for API keys
- Per-user rate limiting

### Encryption

- Provider API keys encrypted at rest (Fernet)
- Encryption key derivation (PBKDF2)

### Network Security

- HTTPS/TLS in production
- CORS configuration
- Rate limiting per API key

### Data Security

- SQL injection protection (SQLAlchemy)
- Input validation (Pydantic)
- Secure password storage

---

## Monitoring & Observability

### Logging

- Structured logging with levels
- Request/response logging
- Error tracking

### Metrics

- Request count
- Latency tracking
- Cost tracking
- Provider health

### Health Checks

- Database connectivity
- Redis connectivity
- Provider health status

---

## Future Enhancements

- [ ] GraphQL API
- [ ] WebSocket support for streaming
- [ ] Advanced analytics dashboard
- [ ] Kubernetes Helm charts
- [ ] Prometheus metrics export
- [ ] Distributed tracing (OpenTelemetry)
- [ ] Webhook support
- [ ] More provider adapters

---

## Related Documentation

- [API Documentation](api.md) - API reference
- [Use Cases](use_cases.md) - Usage examples
- [Deployment Guide](deployment.md) - Production deployment
- [Installation Guide](../../INSTALLATION_GUIDE.md) - Setup guide

---

**Questions?** Open an issue on [GitHub](https://github.com/sree4all/genorchestrator/issues).
