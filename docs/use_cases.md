# Use Cases & Examples

This document provides detailed use cases and code examples for GenOrchestrator.

## Table of Contents

1. [Multi-Provider Application](#1-multi-provider-application)
2. [Cost Optimization](#2-cost-optimization)
3. [High Availability & Failover](#3-high-availability--failover)
4. [A/B Testing Models](#4-ab-testing-models)
5. [Budget Management](#5-budget-management)
6. [Enterprise Compliance & Auditing](#6-enterprise-compliance--auditing)
7. [Multi-Tenant SaaS Platform](#7-multi-tenant-saas-platform)
8. [Content Generation Pipeline](#8-content-generation-pipeline)

---

## 1. Multi-Provider Application

### Problem
You're building an application that needs AI capabilities, but you don't want to be locked into a single provider. Different providers have different strengths, and you want the flexibility to switch or use multiple providers.

### Solution
Use GenOrchestrator as a unified API layer. Your application code stays the same regardless of which provider is actually used.

### Example: Chat Application

```python
import requests
import os

# Your application code - no provider-specific logic needed
API_KEY = os.getenv("GENORCHESTRATOR_API_KEY")
BASE_URL = os.getenv("GENORCHESTRATOR_URL", "http://localhost:8000")

def chat_with_ai(message: str, model: str = "gpt-3.5-turbo"):
    """Send a chat message - works with any provider."""
    response = requests.post(
        f"{BASE_URL}/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "messages": [{"role": "user", "content": message}],
            "model": model
        }
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]

# Use it - GenOrchestrator handles provider selection
response = chat_with_ai("Explain quantum computing in simple terms")
print(response)
```

### Benefits
- ✅ No vendor lock-in
- ✅ Easy to switch providers
- ✅ Consistent API interface
- ✅ Automatic provider selection

---

## 2. Cost Optimization

### Problem
Different AI providers have vastly different pricing. GPT-4 might cost $0.03/1K tokens while GPT-3.5-turbo costs $0.0015/1K tokens. You want to minimize costs while maintaining quality.

### Solution
Use GenOrchestrator's cost-optimized routing to automatically select the cheapest provider that meets your requirements.

### Example: Cost-Optimized Content Generation

```python
import requests

def generate_content_cost_optimized(prompt: str, max_cost: float = 0.10):
    """Generate content using the most cost-effective provider."""
    response = requests.post(
        "http://localhost:8000/v1/chat/completions",
        headers={
            "Authorization": "Bearer YOUR_API_KEY",
            "Content-Type": "application/json"
        },
        json={
            "messages": [{"role": "user", "content": prompt}],
            "model": "gpt-3.5-turbo",  # GenOrchestrator will find cheapest compatible model
            "provider_preference": "cost_optimized",
            "budget_limit": max_cost
        }
    )
    result = response.json()
    
    print(f"Provider used: {result['provider']}")
    print(f"Cost: ${result['cost']:.4f}")
    print(f"Response: {result['choices'][0]['message']['content']}")
    
    return result

# Generate content with cost optimization
generate_content_cost_optimized(
    "Write a 200-word article about renewable energy",
    max_cost=0.05  # Won't exceed $0.05
)
```

### PowerShell Example

```powershell
$headers = @{
    'Authorization' = 'Bearer YOUR_API_KEY'
    'Content-Type' = 'application/json'
}

$body = @{
    messages = @(
        @{ role = "user"; content = "Summarize the benefits of cloud computing" }
    )
    model = "gpt-3.5-turbo"
    provider_preference = "cost_optimized"
    budget_limit = 0.10
} | ConvertTo-Json -Depth 10

$response = Invoke-RestMethod -Uri 'http://localhost:8000/v1/chat/completions' `
    -Method Post -Headers $headers -Body $body

Write-Host "Provider: $($response.provider)"
Write-Host "Cost: `$$($response.cost)"
Write-Host "Response: $($response.choices[0].message.content)"
```

### Benefits
- ✅ Automatic cost optimization
- ✅ Budget enforcement
- ✅ Cost tracking per request
- ✅ Provider cost comparison

---

## 3. High Availability & Failover

### Problem
Your application depends on AI services, but providers occasionally have outages, rate limits, or errors. You need 99.9% uptime.

### Solution
GenOrchestrator automatically handles failover. If one provider fails, it seamlessly switches to another.

### Example: Resilient Chatbot

```python
import requests
import time

def robust_chat(message: str, retries: int = 3):
    """Chat with automatic failover - never fails."""
    for attempt in range(retries):
        try:
            response = requests.post(
                "http://localhost:8000/v1/chat/completions",
                headers={
                    "Authorization": "Bearer YOUR_API_KEY",
                    "Content-Type": "application/json"
                },
                json={
                    "messages": [{"role": "user", "content": message}],
                    "model": "gpt-3.5-turbo",
                    "fallback_enabled": True  # Enable automatic failover
                },
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            if attempt < retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                print(f"Attempt {attempt + 1} failed, retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise
    
    return None

# This will automatically failover if OpenAI is down
response = robust_chat("What is machine learning?")
print(response["choices"][0]["message"]["content"])
```

### Real-World Scenario

```
1. Request sent to OpenAI → Rate limit (429)
2. GenOrchestrator automatically retries with Anthropic
3. If Anthropic fails → Falls back to Google
4. User gets response without knowing about failures
```

### Benefits
- ✅ 99.9% uptime guarantee
- ✅ Automatic failover
- ✅ No code changes needed
- ✅ Transparent to end users

---

## 4. A/B Testing Models

### Problem
You want to compare different models (GPT-4 vs Claude vs Gemini) to find which performs best for your use case.

### Solution
Use GenOrchestrator's A/B testing framework to automatically split traffic and track performance.

### Example: Model Comparison

```python
import requests
import json

def ab_test_models(prompt: str, variants: list):
    """Test multiple models and compare results."""
    results = []
    
    for variant in variants:
        response = requests.post(
            "http://localhost:8000/v1/chat/completions",
            headers={
                "Authorization": "Bearer YOUR_API_KEY",
                "Content-Type": "application/json"
            },
            json={
                "messages": [{"role": "user", "content": prompt}],
                "model": variant["model"],
                "provider_preference": variant["provider"]
            }
        )
        result = response.json()
        
        results.append({
            "provider": result["provider"],
            "model": result["model"],
            "response": result["choices"][0]["message"]["content"],
            "cost": result["cost"],
            "latency_ms": result["latency_ms"],
            "tokens": result["usage"]["total_tokens"]
        })
    
    return results

# Compare GPT-4 vs Claude vs Gemini
prompt = "Explain the theory of relativity"
variants = [
    {"model": "gpt-4", "provider": "openai"},
    {"model": "claude-3-opus", "provider": "anthropic"},
    {"model": "gemini-pro", "provider": "google"}
]

results = ab_test_models(prompt, variants)

# Compare results
for r in results:
    print(f"{r['provider']} ({r['model']}):")
    print(f"  Cost: ${r['cost']:.4f}")
    print(f"  Latency: {r['latency_ms']:.0f}ms")
    print(f"  Tokens: {r['tokens']}")
    print(f"  Response: {r['response'][:100]}...")
    print()
```

### Benefits
- ✅ Easy model comparison
- ✅ Automatic metrics tracking
- ✅ Cost comparison
- ✅ Performance analysis

---

## 5. Budget Management

### Problem
You're running a SaaS platform and need to control costs per customer or team. Some users might abuse the API, leading to unexpected bills.

### Solution
GenOrchestrator provides per-user budget limits and automatic enforcement.

### Example: Budget-Controlled API Access

```python
# Create user with budget limit
# python scripts/create_user.py customer@example.com --budget-limit 100.0

import requests

def generate_with_budget(prompt: str, api_key: str):
    """Generate content with budget enforcement."""
    response = requests.post(
        "http://localhost:8000/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "messages": [{"role": "user", "content": prompt}],
            "model": "gpt-3.5-turbo",
            "budget_limit": 0.50  # Additional per-request limit
        }
    )
    
    if response.status_code == 402:  # Payment Required
        return {"error": "Budget limit exceeded"}
    
    return response.json()

# This will fail if user has exceeded their budget
result = generate_with_budget(
    "Write a long article about AI",
    api_key="customer-api-key"
)
```

### Team Budget Management

```python
# Create team with shared budget
# python scripts/create_user.py team-lead@company.com --budget-limit 5000.0

# All team members share the budget
# GenOrchestrator tracks usage and enforces limits
```

### Benefits
- ✅ Per-user budget limits
- ✅ Team budget sharing
- ✅ Automatic enforcement
- ✅ Usage tracking

---

## 6. Enterprise Compliance & Auditing

### Problem
Your organization needs to track all AI usage for compliance, security audits, or cost analysis.

### Solution
GenOrchestrator logs every request with full details for compliance and auditing.

### Example: Audit Log Query

```python
# All requests are automatically logged to the database
# Query audit logs

from sqlalchemy import create_engine, text
import pandas as pd

# Connect to database
engine = create_engine("postgresql://user:pass@localhost/genorchestrator")

# Query audit logs
query = """
SELECT 
    u.email,
    p.name as provider,
    r.endpoint,
    r.model,
    r.cost,
    r.latency_ms,
    r.status,
    r.created_at
FROM requests r
JOIN users u ON r.user_id = u.id
JOIN providers p ON r.provider_id = p.id
WHERE r.created_at > NOW() - INTERVAL '7 days'
ORDER BY r.created_at DESC
"""

df = pd.read_sql(query, engine)
print(df)

# Generate compliance report
print("\n=== Compliance Report ===")
print(f"Total requests: {len(df)}")
print(f"Total cost: ${df['cost'].sum():.2f}")
print(f"Success rate: {(df['status'] == 'success').mean() * 100:.1f}%")
print(f"Average latency: {df['latency_ms'].mean():.0f}ms")
```

### Benefits
- ✅ Complete audit trail
- ✅ Compliance ready
- ✅ Security monitoring
- ✅ Cost analysis

---

## 7. Multi-Tenant SaaS Platform

### Problem
You're building a SaaS platform where each customer needs their own AI access with usage limits and billing.

### Solution
Use GenOrchestrator's user management and budget features to create isolated tenants.

### Example: Multi-Tenant Setup

```python
# Create tenant users
# python scripts/create_user.py tenant1@saas.com --budget-limit 1000.0
# python scripts/create_user.py tenant2@saas.com --budget-limit 500.0

import requests

class TenantAI:
    def __init__(self, tenant_api_key: str):
        self.api_key = tenant_api_key
        self.base_url = "http://localhost:8000"
    
    def chat(self, message: str):
        """Tenant-specific AI chat."""
        response = requests.post(
            f"{self.base_url}/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            },
            json={
                "messages": [{"role": "user", "content": message}],
                "model": "gpt-3.5-turbo"
            }
        )
        return response.json()

# Each tenant has isolated access
tenant1 = TenantAI("tenant1-api-key")
tenant2 = TenantAI("tenant2-api-key")

# Usage is tracked separately
response1 = tenant1.chat("Hello from tenant 1")
response2 = tenant2.chat("Hello from tenant 2")
```

### Benefits
- ✅ Tenant isolation
- ✅ Per-tenant budgets
- ✅ Usage tracking
- ✅ Billing integration ready

---

## 8. Content Generation Pipeline

### Problem
You need to generate large amounts of content (articles, product descriptions, etc.) using multiple AI providers for different tasks.

### Solution
Use GenOrchestrator to route different tasks to optimal providers.

### Example: Content Pipeline

```python
import requests
import asyncio
import aiohttp

async def generate_content_async(session, prompt: str, provider: str):
    """Generate content asynchronously."""
    async with session.post(
        "http://localhost:8000/v1/chat/completions",
        headers={
            "Authorization": "Bearer YOUR_API_KEY",
            "Content-Type": "application/json"
        },
        json={
            "messages": [{"role": "user", "content": prompt}],
            "model": "gpt-3.5-turbo",
            "provider_preference": provider
        }
    ) as response:
        return await response.json()

async def content_pipeline():
    """Generate multiple pieces of content in parallel."""
    tasks = [
        ("Write a product description for a laptop", "openai"),
        ("Create a blog post about AI", "anthropic"),
        ("Generate social media posts", "google"),
    ]
    
    async with aiohttp.ClientSession() as session:
        results = await asyncio.gather(*[
            generate_content_async(session, prompt, provider)
            for prompt, provider in tasks
        ])
    
    return results

# Run pipeline
results = asyncio.run(content_pipeline())
for result in results:
    print(result["choices"][0]["message"]["content"])
    print(f"Provider: {result['provider']}, Cost: ${result['cost']:.4f}\n")
```

### Benefits
- ✅ Parallel processing
- ✅ Provider optimization per task
- ✅ Cost tracking
- ✅ High throughput

---

## Additional Examples

### cURL Examples

```bash
# Basic chat completion
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "Hello!"}],
    "model": "gpt-3.5-turbo"
  }'

# With provider preference
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "Explain AI"}],
    "model": "gpt-3.5-turbo",
    "provider_preference": "openai"
  }'

# Cost-optimized
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "Summarize this"}],
    "model": "gpt-3.5-turbo",
    "provider_preference": "cost_optimized",
    "budget_limit": 0.10
  }'
```

### JavaScript/Node.js Example

```javascript
const axios = require('axios');

async function chatWithAI(message) {
  const response = await axios.post(
    'http://localhost:8000/v1/chat/completions',
    {
      messages: [{ role: 'user', content: message }],
      model: 'gpt-3.5-turbo'
    },
    {
      headers: {
        'Authorization': 'Bearer YOUR_API_KEY',
        'Content-Type': 'application/json'
      }
    }
  );
  
  return response.data.choices[0].message.content;
}

// Use it
chatWithAI('Hello!').then(console.log);
```

---

## Need Help?

- Check [API Documentation](api.md) for complete API reference
- See [Architecture](architecture.md) for system design
- Review [Deployment Guide](deployment.md) for production setup

---

**Ready to get started?** Check out the [Quick Start Guide](../../QUICK_START.md)!
