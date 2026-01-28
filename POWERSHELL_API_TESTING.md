# PowerShell API Testing Guide

PowerShell has an alias for `curl` that maps to `Invoke-WebRequest`, which uses different syntax. This guide shows you how to test the GenOrchestrator API using PowerShell.

## 🚀 Quick Test Script

Use the provided PowerShell script:

```powershell
# Test chat completions endpoint
.\scripts\test_api.ps1 -ApiKey "YOUR_API_KEY_HERE"

# With custom message
.\scripts\test_api.ps1 -ApiKey "YOUR_API_KEY_HERE" -Message "What is Python?"

# With custom model
.\scripts\test_api.ps1 -ApiKey "YOUR_API_KEY_HERE" -Model "gpt-4"
```

## 📝 Manual PowerShell Commands

### Method 1: Using Invoke-RestMethod (Recommended)

```powershell
# Set up headers
$headers = @{
    'Authorization' = 'Bearer YOUR_API_KEY_HERE'
    'Content-Type' = 'application/json'
}

# Set up request body
$body = @{
    messages = @(
        @{
            role = "user"
            content = "Hello!"
        }
    )
    model = "gpt-3.5-turbo"
} | ConvertTo-Json -Depth 10

# Make the request
Invoke-RestMethod -Uri 'http://localhost:8000/v1/chat/completions' -Method Post -Headers $headers -Body $body
```

### Method 2: Using curl.exe (If Available)

If you have `curl.exe` installed (Windows 10+), you can use it directly:

```powershell
# Use curl.exe explicitly (not the alias)
curl.exe -X POST http://localhost:8000/v1/chat/completions `
  -H "Authorization: Bearer YOUR_API_KEY_HERE" `
  -H "Content-Type: application/json" `
  -d '{\"messages\": [{\"role\": \"user\", \"content\": \"Hello!\"}], \"model\": \"gpt-3.5-turbo\"}'
```

**Note:** Use backticks (`) for line continuation in PowerShell, not backslashes (\).

### Method 3: Using Invoke-WebRequest

```powershell
$headers = @{
    'Authorization' = 'Bearer YOUR_API_KEY_HERE'
    'Content-Type' = 'application/json'
}

$body = @{
    messages = @(
        @{
            role = "user"
            content = "Hello!"
        }
    )
    model = "gpt-3.5-turbo"
} | ConvertTo-Json -Depth 10

$response = Invoke-WebRequest -Uri 'http://localhost:8000/v1/chat/completions' -Method Post -Headers $headers -Body $body
$response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 10
```

## 🔍 Testing Different Endpoints

### Health Check

```powershell
Invoke-RestMethod -Uri 'http://localhost:8000/health'
```

### Models List

```powershell
$headers = @{
    'Authorization' = 'Bearer YOUR_API_KEY_HERE'
}
Invoke-RestMethod -Uri 'http://localhost:8000/v1/models' -Headers $headers
```

### Chat Completions

```powershell
$headers = @{
    'Authorization' = 'Bearer YOUR_API_KEY_HERE'
    'Content-Type' = 'application/json'
}

$body = @{
    messages = @(
        @{ role = "user"; content = "Hello!" }
    )
    model = "gpt-3.5-turbo"
} | ConvertTo-Json -Depth 10

Invoke-RestMethod -Uri 'http://localhost:8000/v1/chat/completions' -Method Post -Headers $headers -Body $body
```

### Text Completions

```powershell
$headers = @{
    'Authorization' = 'Bearer YOUR_API_KEY_HERE'
    'Content-Type' = 'application/json'
}

$body = @{
    prompt = "The capital of France is"
    model = "gpt-3.5-turbo-instruct"
} | ConvertTo-Json

Invoke-RestMethod -Uri 'http://localhost:8000/v1/completions' -Method Post -Headers $headers -Body $body
```

### Embeddings

```powershell
$headers = @{
    'Authorization' = 'Bearer YOUR_API_KEY_HERE'
    'Content-Type' = 'application/json'
}

$body = @{
    input = "The food was delicious and the waiter..."
    model = "text-embedding-ada-002"
} | ConvertTo-Json

Invoke-RestMethod -Uri 'http://localhost:8000/v1/embeddings' -Method Post -Headers $headers -Body $body
```

## 🐛 Common Issues

### Issue: "curl: command not found" or Wrong Syntax

**Problem:** PowerShell's `curl` alias doesn't work like Unix curl.

**Solution:** Use `Invoke-RestMethod` or `curl.exe` instead.

### Issue: JSON Parsing Errors

**Problem:** PowerShell needs proper JSON formatting.

**Solution:** Use `ConvertTo-Json -Depth 10` for nested objects.

### Issue: Line Continuation Not Working

**Problem:** Using backslashes `\` instead of backticks `` ` ``

**Solution:** Use backticks for line continuation in PowerShell:
```powershell
# Correct
curl.exe -X POST http://localhost:8000/endpoint `
  -H "Header: value"

# Wrong
curl.exe -X POST http://localhost:8000/endpoint \
  -H "Header: value"
```

## 📚 Example: Complete Test Script

```powershell
# Test GenOrchestrator API
# Replace with your actual API key from: python scripts/create_user.py
$apiKey = "YOUR_API_KEY_HERE"
$baseUrl = "http://localhost:8000"

# Test 1: Health Check
Write-Host "Testing Health Endpoint..." -ForegroundColor Cyan
try {
    $health = Invoke-RestMethod -Uri "$baseUrl/health"
    Write-Host "✅ Health: $($health.status)" -ForegroundColor Green
} catch {
    Write-Host "❌ Health check failed: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 2: Models List
Write-Host "`nTesting Models Endpoint..." -ForegroundColor Cyan
try {
    $headers = @{ 'Authorization' = "Bearer $apiKey" }
    $models = Invoke-RestMethod -Uri "$baseUrl/v1/models" -Headers $headers
    Write-Host "✅ Found $($models.data.Count) models" -ForegroundColor Green
} catch {
    Write-Host "❌ Models request failed: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 3: Chat Completions
Write-Host "`nTesting Chat Completions..." -ForegroundColor Cyan
try {
    $headers = @{
        'Authorization' = "Bearer $apiKey"
        'Content-Type' = 'application/json'
    }
    $body = @{
        messages = @(
            @{ role = "user"; content = "Say hello in one word" }
        )
        model = "gpt-3.5-turbo"
    } | ConvertTo-Json -Depth 10
    
    $response = Invoke-RestMethod -Uri "$baseUrl/v1/chat/completions" -Method Post -Headers $headers -Body $body
    Write-Host "✅ Response: $($response.choices[0].message.content)" -ForegroundColor Green
} catch {
    Write-Host "❌ Chat completions failed: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.ErrorDetails.Message) {
        Write-Host "Details: $($_.ErrorDetails.Message)" -ForegroundColor Yellow
    }
}
```

## 🔗 Related Documentation

- **API Documentation**: See `docs/api.md` for complete API reference
- **Installation**: See `INSTALLATION_GUIDE.md` for setup instructions
- **Environment Config**: See `ENV_CONFIGURATION.md` for API key setup

---

**Note:** Replace `YOUR_API_KEY_HERE` with your actual API key. Generate one using:
```powershell
python scripts/create_user.py admin@example.com --admin
```
Save the API key that's displayed - you'll need it for all API requests.
