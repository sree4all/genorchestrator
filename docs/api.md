# API Documentation

Complete API reference for GenOrchestrator.

## Table of Contents

- [Base URL](#base-url)
- [Authentication](#authentication)
- [Endpoints](#endpoints)
  - [Chat Completions](#chat-completions)
  - [Text Completions](#text-completions)
  - [Embeddings](#embeddings)
  - [List Models](#list-models)
  - [Health Check](#health-check)
- [Error Handling](#error-handling)
- [Rate Limiting](#rate-limiting)
- [Examples](#examples)

---

## Base URL

```
http://localhost:8000
```

For production, replace with your GenOrchestrator instance URL.

---

## Authentication

All API keys are generated when you create a user (see [Installation Guide](../../INSTALLATION_GUIDE.md)).

### Authorization Header

Use one of these formats:

```
Authorization: Bearer <api_key>
```

or

```
Authorization: ApiKey <api_key>
```

### Example

```bash
curl -H "Authorization: Bearer go_xxxxxxxxxxxxx" \
     http://localhost:8000/v1/models
```

---

## Endpoints

### Chat Completions

Create a chat completion using the OpenAI-compatible format.

**Endpoint:** `POST /v1/chat/completions`

**Request Body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `messages` | Array | Yes | Array of message objects |
| `model` | String | No | Model to use (default: gpt-3.5-turbo) |
| `temperature` | Float | No | Sampling temperature (0-2) |
| `max_tokens` | Integer | No | Maximum tokens to generate |
| `provider_preference` | String | No | Provider selection strategy |
| `budget_limit` | Float | No | Maximum cost for this request |
| `fallback_enabled` | Boolean | No | Enable automatic failover (default: true) |

**Provider Preference Options:**
- `auto` - Automatic selection (default)
- `cost_optimized` - Select cheapest provider
- `openai` - Use OpenAI
- `anthropic` - Use Anthropic
- `google` - Use Google
- `round_robin` - Round-robin selection

**Request Example:**

```json
{
  "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Explain quantum computing"}
  ],
  "model": "gpt-3.5-turbo",
  "temperature": 0.7,
  "max_tokens": 500,
  "provider_preference": "auto",
  "budget_limit": 0.10,
  "fallback_enabled": true
}
```

**Response:**

```json
{
  "id": "genorchestrator-1704067200",
  "object": "chat.completion",
  "created": 1704067200,
  "model": "gpt-3.5-turbo",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Quantum computing is a type of computation..."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 15,
    "completion_tokens": 150,
    "total_tokens": 165
  },
  "provider": "openai",
  "cost": 0.0002475,
  "latency_ms": 1250.5
}
```

**cURL Example:**

```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "Hello!"}],
    "model": "gpt-3.5-turbo"
  }'
```

**Python Example:**

```python
import requests

response = requests.post(
    "http://localhost:8000/v1/chat/completions",
    headers={
        "Authorization": "Bearer YOUR_API_KEY",
        "Content-Type": "application/json"
    },
    json={
        "messages": [{"role": "user", "content": "Hello!"}],
        "model": "gpt-3.5-turbo"
    }
)
print(response.json())
```

**PowerShell Example:**

```powershell
$headers = @{
    'Authorization' = 'Bearer YOUR_API_KEY'
    'Content-Type' = 'application/json'
}
$body = @{
    messages = @(
        @{ role = "user"; content = "Hello!" }
    )
    model = "gpt-3.5-turbo"
} | ConvertTo-Json -Depth 10

Invoke-RestMethod -Uri 'http://localhost:8000/v1/chat/completions' `
    -Method Post -Headers $headers -Body $body
```

---

### Text Completions

Create a text completion (legacy endpoint).

**Endpoint:** `POST /v1/completions`

**Request Body:**

```json
{
  "prompt": "The capital of France is",
  "model": "gpt-3.5-turbo-instruct",
  "temperature": 0.7,
  "max_tokens": 100,
  "provider_preference": "auto"
}
```

**Response:**

```json
{
  "id": "genorchestrator-1704067201",
  "object": "text_completion",
  "created": 1704067200,
  "model": "gpt-3.5-turbo-instruct",
  "choices": [
    {
      "text": " Paris.",
      "index": 0,
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 5,
    "completion_tokens": 2,
    "total_tokens": 7
  },
  "provider": "openai",
  "cost": 0.0000105,
  "latency_ms": 450.2
}
```

---

### Embeddings

Create embeddings for text.

**Endpoint:** `POST /v1/embeddings`

**Request Body:**

```json
{
  "input": "The food was delicious and the waiter...",
  "model": "text-embedding-ada-002",
  "provider_preference": "auto"
}
```

**Response:**

```json
{
  "object": "list",
  "data": [
    {
      "object": "embedding",
      "embedding": [0.0023064255, -0.009327292, ...],
      "index": 0
    }
  ],
  "model": "text-embedding-ada-002",
  "usage": {
    "prompt_tokens": 8,
    "total_tokens": 8
  },
  "provider": "openai",
  "cost": 0.0000012,
  "latency_ms": 125.3
}
```

**Example with Multiple Inputs:**

```json
{
  "input": [
    "The food was delicious",
    "The service was excellent"
  ],
  "model": "text-embedding-ada-002"
}
```

---

### List Models

List all available models from configured providers.

**Endpoint:** `GET /v1/models`

**Response:**

```json
{
  "object": "list",
  "data": [
    {
      "id": "gpt-3.5-turbo",
      "object": "model",
      "created": 1677610602,
      "owned_by": "openai"
    },
    {
      "id": "gpt-4",
      "object": "model",
      "created": 1677610602,
      "owned_by": "openai"
    }
  ],
  "providers": {
    "openai": "healthy",
    "anthropic": "healthy"
  }
}
```

**Example:**

```bash
curl -H "Authorization: Bearer YOUR_API_KEY" \
     http://localhost:8000/v1/models
```

---

### Health Check

Check the health status of the service and all components.

**Endpoint:** `GET /health`

**No authentication required.**

**Response:**

```json
{
  "status": "healthy",
  "version": "0.1.0",
  "database": "healthy",
  "redis": "healthy",
  "providers": {
    "openai": "healthy",
    "anthropic": "healthy",
    "google": "unhealthy"
  }
}
```

**Status Values:**
- `healthy` - Component is working normally
- `degraded` - Component has issues but is functional
- `unhealthy` - Component is not working
- `unknown` - Status cannot be determined

---

## Error Handling

### Error Response Format

All errors follow this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

### HTTP Status Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Invalid or missing API key |
| 402 | Payment Required - Budget limit exceeded |
| 404 | Not Found - Endpoint or resource not found |
| 429 | Too Many Requests - Rate limit exceeded |
| 500 | Internal Server Error - Server error |
| 503 | Service Unavailable - Provider unavailable |

### Common Errors

**401 Unauthorized:**
```json
{
  "detail": "Invalid API key"
}
```

**402 Payment Required:**
```json
{
  "detail": "Budget limit exceeded"
}
```

**429 Too Many Requests:**
```json
{
  "detail": "Rate limit exceeded. Try again in 60 seconds."
}
```

**500 Internal Server Error:**
```json
{
  "detail": "Internal server error: All providers failed. Last error: OpenAI API error: 429"
}
```

### Error Handling Example

```python
import requests

try:
    response = requests.post(
        "http://localhost:8000/v1/chat/completions",
        headers={"Authorization": "Bearer YOUR_API_KEY"},
        json={"messages": [{"role": "user", "content": "Hello"}]}
    )
    response.raise_for_status()
    print(response.json())
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 401:
        print("Invalid API key")
    elif e.response.status_code == 429:
        print("Rate limit exceeded")
    else:
        print(f"Error: {e.response.json()['detail']}")
```

---

## Rate Limiting

GenOrchestrator implements rate limiting to prevent abuse. Default limits:

- **100 requests per 60 seconds** per API key
- Configurable via environment variables

### Rate Limit Headers

Responses include rate limit headers:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1704067260
```

### Rate Limit Exceeded

When rate limit is exceeded, you'll receive:

**Status:** `429 Too Many Requests`

**Response:**
```json
{
  "detail": "Rate limit exceeded. Try again in 45 seconds."
}
```

---

## Examples

### Complete Python Example

```python
import requests
import os

class GenOrchestratorClient:
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def chat(self, message: str, model: str = "gpt-3.5-turbo", **kwargs):
        """Send a chat message."""
        response = requests.post(
            f"{self.base_url}/v1/chat/completions",
            headers=self.headers,
            json={
                "messages": [{"role": "user", "content": message}],
                "model": model,
                **kwargs
            }
        )
        response.raise_for_status()
        return response.json()
    
    def list_models(self):
        """List available models."""
        response = requests.get(
            f"{self.base_url}/v1/models",
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()

# Usage
client = GenOrchestratorClient(
    base_url="http://localhost:8000",
    api_key=os.getenv("GENORCHESTRATOR_API_KEY")
)

# Chat
result = client.chat("Hello, how are you?")
print(result["choices"][0]["message"]["content"])

# List models
models = client.list_models()
print(f"Available models: {len(models['data'])}")
```

### Complete JavaScript Example

```javascript
class GenOrchestratorClient {
  constructor(baseUrl, apiKey) {
    this.baseUrl = baseUrl;
    this.apiKey = apiKey;
  }

  async chat(message, model = 'gpt-3.5-turbo', options = {}) {
    const response = await fetch(`${this.baseUrl}/v1/chat/completions`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.apiKey}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        messages: [{ role: 'user', content: message }],
        model,
        ...options
      })
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.status}`);
    }

    return await response.json();
  }

  async listModels() {
    const response = await fetch(`${this.baseUrl}/v1/models`, {
      headers: {
        'Authorization': `Bearer ${this.apiKey}`
      }
    });

    return await response.json();
  }
}

// Usage
const client = new GenOrchestratorClient(
  'http://localhost:8000',
  process.env.GENORCHESTRATOR_API_KEY
);

const result = await client.chat('Hello!');
console.log(result.choices[0].message.content);
```

---

## Additional Resources

- [Use Cases](../use_cases.md) - Real-world examples
- [Architecture](../architecture.md) - System design
- [Installation Guide](../../INSTALLATION_GUIDE.md) - Setup guide
- [Quick Start](../../QUICK_START.md) - Quick reference

---

**Need help?** Open an issue on [GitHub](https://github.com/sree4all/genorchestrator/issues).
