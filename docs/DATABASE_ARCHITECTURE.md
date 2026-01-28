# Database Architecture: PostgreSQL & Redis

This document explains how PostgreSQL and Redis are used in GenOrchestrator, their roles, and why each technology was chosen.

## Overview

GenOrchestrator uses **two databases** for different purposes:

- **PostgreSQL** - Persistent relational database for structured data
- **Redis** - In-memory cache and rate limiting store

---

## 🐘 PostgreSQL - Persistent Data Storage

PostgreSQL is the **primary database** for storing all persistent, structured data. It's a relational database that ensures data integrity, supports complex queries, and provides ACID transactions.

### What PostgreSQL Stores

#### 1. **Users Table** (`users`)
Stores user accounts and API key authentication:

```python
- id (Primary Key)
- email (Unique, Indexed)
- api_key_hash (SHA-256 hash of API key)
- name
- budget_limit (Maximum spending allowed)
- budget_used (Current spending)
- rate_limit_requests (Requests per window)
- rate_limit_window (Time window in seconds)
- team_id (Foreign Key to teams)
- is_active (Account status)
- is_admin (Admin privileges)
- created_at, updated_at
```

**Purpose**: User management, authentication, budget tracking, rate limit configuration

#### 2. **Providers Table** (`providers`)
Stores AI provider configurations:

```python
- id (Primary Key)
- name (Unique, e.g., "OpenAI Production")
- type (openai, anthropic, google, open_source)
- api_key_encrypted (Fernet-encrypted provider API key)
- base_url (Custom API endpoint)
- config (JSON - provider-specific settings)
- status (healthy, degraded, unhealthy, unknown)
- last_health_check (Timestamp)
- health_check_interval (Seconds)
- cost_per_1k_tokens_input (Cost per 1K input tokens)
- cost_per_1k_tokens_output (Cost per 1K output tokens)
- supports_streaming, supports_embeddings, supports_vision
- priority (Higher = more preferred)
- enabled (Active/disabled)
- created_at, updated_at
```

**Purpose**: Provider configuration, health monitoring, cost tracking, routing decisions

#### 3. **Requests Table** (`requests`)
Logs every API request for analytics and auditing:

```python
- id (Primary Key)
- user_id (Foreign Key - who made the request)
- provider_id (Foreign Key - which provider was used)
- endpoint (e.g., "/v1/chat/completions")
- model (e.g., "gpt-3.5-turbo")
- prompt_tokens, completion_tokens, total_tokens
- cost (Calculated cost)
- latency_ms (Response time)
- status (success, error, timeout)
- error_message (If failed)
- request_body (JSON - request payload)
- response_body (JSON - response payload)
- created_at, updated_at
```

**Purpose**: Request logging, analytics, cost tracking, debugging, compliance/auditing

#### 4. **Analytics Table** (`analytics`)
Daily aggregated analytics for reporting:

```python
- date (Primary Key)
- provider_id (Primary Key)
- total_requests (Count)
- successful_requests (Count)
- failed_requests (Count)
- total_tokens (Sum)
- total_cost (Sum)
- avg_latency_ms (Average)
- p95_latency_ms (95th percentile)
- p99_latency_ms (99th percentile)
```

**Purpose**: Performance dashboards, cost reports, trend analysis

#### 5. **Teams Table** (`teams`)
Team/organization management:

```python
- id (Primary Key)
- name (Unique)
- description
- budget_limit (Team budget)
- budget_used (Current spending)
- created_at, updated_at
```

**Purpose**: Multi-tenant support, team-level budget management

#### 6. **A/B Tests Tables** (`ab_tests`, `ab_test_variants`, `ab_test_results`)
A/B testing framework:

```python
- Test configurations
- Variant definitions
- Test results and metrics
```

**Purpose**: Model comparison, provider evaluation, performance testing

### Why PostgreSQL?

✅ **ACID Compliance** - Ensures data consistency and integrity  
✅ **Complex Queries** - SQL for analytics, reporting, filtering  
✅ **Relationships** - Foreign keys maintain referential integrity  
✅ **Durability** - Data persists across restarts  
✅ **JSON Support** - Stores flexible configs and request/response bodies  
✅ **Indexes** - Fast lookups on email, API keys, timestamps  
✅ **Transactions** - Atomic operations for budget updates  

### PostgreSQL Usage Examples

```python
# User authentication
user = session.query(User).filter(User.api_key_hash == hashed_key).first()

# Provider selection
providers = session.query(Provider).filter(
    Provider.enabled == True,
    Provider.status.in_(["healthy", "degraded"])
).order_by(Provider.priority.desc()).all()

# Request logging
request_log = RequestLog(
    user_id=user.id,
    provider_id=provider.id,
    endpoint="/v1/chat/completions",
    model="gpt-3.5-turbo",
    total_tokens=150,
    cost=0.0003,
    latency_ms=1250.5,
    status="success"
)
session.add(request_log)
session.commit()

# Analytics query
daily_stats = session.query(Analytics).filter(
    Analytics.date >= start_date,
    Analytics.provider_id == provider_id
).all()
```

---

## 🔴 Redis - In-Memory Cache & Rate Limiting

Redis is an **in-memory data store** used for fast, temporary data that doesn't need persistence. It's extremely fast (microsecond latency) and perfect for caching and rate limiting.

### What Redis Stores

#### 1. **Rate Limiting Counters**
Tracks API request counts per user:

```
Key: rate_limit:{api_key_hash}
Value: {count}
TTL: rate_limit_window seconds (default: 60)
```

**Example**:
```
rate_limit:a1b2c3d4... → 45
```

**Purpose**: Enforce per-user rate limits (e.g., 100 requests per 60 seconds)

**How it works**:
1. On each request, check current count
2. If count >= limit → return 429 Too Many Requests
3. Increment counter atomically
4. Set TTL to auto-expire after window

#### 2. **Response Cache**
Caches API responses to avoid duplicate provider calls:

```
Key: cache:chat:{model}:{messages_hash}
Value: {cached_response_json}
TTL: CACHE_TTL seconds (default: 3600)
```

**Example**:
```
cache:chat:gpt-3.5-turbo:abc123... → {"choices": [...], "usage": {...}}
```

**Purpose**: Reduce costs, improve latency, reduce provider load

**How it works**:
1. Generate cache key from request parameters
2. Check Redis for cached response
3. If found → return cached response (skip provider call)
4. If not found → call provider, cache response, return

#### 3. **Provider Health Status** (Optional)
Caches provider health checks:

```
Key: provider_health:{provider_id}
Value: {status_json}
TTL: health_check_interval seconds
```

**Purpose**: Avoid frequent database queries for provider status

#### 4. **Session Data** (Future)
Could store temporary session data, tokens, etc.

### Why Redis?

✅ **Speed** - Microsecond latency vs milliseconds for PostgreSQL  
✅ **Atomic Operations** - INCR, EXPIRE ensure accurate rate limiting  
✅ **TTL Support** - Automatic expiration (perfect for rate limits)  
✅ **High Throughput** - Handles millions of operations per second  
✅ **Simple Data Structures** - Strings, counters perfect for caching  
✅ **Pub/Sub** (Future) - Could notify on rate limit violations  

### Redis Usage Examples

```python
# Rate Limiting
rate_limit_key = f"rate_limit:{api_key_hash}"
current_count = await redis_client.get(rate_limit_key) or 0

if int(current_count) >= RATE_LIMIT_REQUESTS:
    raise RateLimitError("Too many requests")

# Atomic increment with expiration
pipe = redis_client.pipeline()
pipe.incr(rate_limit_key)
pipe.expire(rate_limit_key, RATE_LIMIT_WINDOW)
await pipe.execute()

# Caching
cache_key = f"cache:chat:{model}:{hash(messages)}"
cached_response = await redis_client.get(cache_key)

if cached_response:
    return json.loads(cached_response)  # Return cached

# Call provider, then cache
response = await provider.chat_completion(...)
await redis_client.setex(
    cache_key,
    CACHE_TTL,
    json.dumps(response)
)
```

---

## 🔄 How They Work Together

### Request Flow Example

```
1. API Request Arrives
   ↓
2. Redis: Check Rate Limit
   ├─ If exceeded → Return 429
   └─ If OK → Continue
   ↓
3. Redis: Check Cache
   ├─ If cached → Return cached response
   └─ If not cached → Continue
   ↓
4. PostgreSQL: Authenticate User
   ├─ Query users table by API key hash
   └─ Get user budget, limits
   ↓
5. PostgreSQL: Select Provider
   ├─ Query providers table
   ├─ Filter by status, enabled, priority
   └─ Select best provider
   ↓
6. Call External AI Provider
   ↓
7. PostgreSQL: Log Request
   ├─ Insert into requests table
   ├─ Update user budget_used
   └─ Update provider stats
   ↓
8. Redis: Cache Response
   └─ Store response for future requests
   ↓
9. Return Response to Client
```

### Data Flow Diagram

```
┌─────────────────────────────────────────────────┐
│              API Request                         │
└────────────────┬────────────────────────────────┘
                 │
        ┌────────▼────────┐
        │   Redis Cache   │  ← Fast lookup
        │  - Rate limits   │
        │  - Response cache│
        └────────┬────────┘
                 │
        ┌────────▼────────┐
        │   PostgreSQL    │  ← Persistent data
        │  - Users         │
        │  - Providers     │
        │  - Requests      │
        │  - Analytics     │
        └──────────────────┘
```

---

## 📊 Performance Characteristics

### PostgreSQL
- **Latency**: 1-10ms per query
- **Use Case**: Persistent data, complex queries, relationships
- **Durability**: ✅ Data survives restarts
- **Best For**: User data, provider configs, request logs, analytics

### Redis
- **Latency**: 0.1-1ms per operation
- **Use Case**: Fast lookups, counters, temporary data
- **Durability**: ⚠️ Optional (can persist, but typically not needed)
- **Best For**: Rate limiting, caching, session data

---

## 🔧 Configuration

### PostgreSQL Connection
```python
# In .env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/genorchestrator
```

### Redis Connection
```python
# In .env
REDIS_URL=redis://localhost:6379/0
CACHE_ENABLED=true
CACHE_TTL=3600  # seconds
```

---

## 🎯 Key Benefits of This Architecture

### 1. **Performance**
- Redis handles high-frequency operations (rate limiting, caching)
- PostgreSQL handles complex queries and data relationships
- Reduces database load by caching frequently accessed data

### 2. **Scalability**
- Redis can be scaled horizontally (Redis Cluster)
- PostgreSQL can use read replicas for analytics queries
- Each service optimized for its use case

### 3. **Reliability**
- PostgreSQL ensures data persistence
- Redis provides fast failover (can work without cache)
- Rate limiting works even if PostgreSQL is slow

### 4. **Cost Efficiency**
- Caching reduces external API calls (saves money)
- Rate limiting prevents abuse (protects budget)
- Efficient data storage (right tool for each job)

---

## 📝 Summary

| Feature | PostgreSQL | Redis |
|---------|-----------|-------|
| **Purpose** | Persistent data storage | Fast cache & rate limiting |
| **Data Type** | Structured, relational | Key-value, simple |
| **Persistence** | ✅ Permanent | ⚠️ Optional/Temporary |
| **Speed** | Fast (ms) | Very Fast (μs) |
| **Use Cases** | Users, providers, logs, analytics | Rate limits, response cache |
| **Queries** | Complex SQL | Simple GET/SET |
| **Durability** | ACID compliant | Eventually consistent |

**Together**, PostgreSQL and Redis provide:
- ✅ Fast API responses (Redis caching)
- ✅ Reliable rate limiting (Redis counters)
- ✅ Persistent data storage (PostgreSQL)
- ✅ Complex analytics (PostgreSQL queries)
- ✅ High performance (right tool for each job)

---

## 🔗 Related Documentation

- [Architecture Overview](architecture.md) - System design
- [API Documentation](api.md) - API endpoints
- [Environment Configuration](../../ENV_CONFIGURATION.md) - Database setup
- [Infrastructure Setup](../../INFRASTRUCTURE_SETUP.md) - Installation guide

---

**Questions?** Open an issue on [GitHub](https://github.com/sree4all/genorchestrator/issues).
