# PowerShell script to test OpenAI specifically

param(
    [Parameter(Mandatory=$true)]
    [string]$ApiKey
)

$baseUrl = "http://localhost:8000"

Write-Host "Testing GenOrchestrator with OpenAI Provider" -ForegroundColor Cyan
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host ""

# Test 1: Health Check
Write-Host "1. Testing Health Endpoint..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "$baseUrl/health"
    Write-Host "   Status: $($health.status)" -ForegroundColor Green
    Write-Host "   Database: $($health.database)" -ForegroundColor Green
    Write-Host "   Redis: $($health.redis)" -ForegroundColor Green
    Write-Host "   Providers:" -ForegroundColor Green
    $health.providers.PSObject.Properties | ForEach-Object {
        Write-Host "     - $($_.Name): $($_.Value)" -ForegroundColor Green
    }
} catch {
    Write-Host "   [ERROR] Health check failed: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Test 2: Models List
Write-Host "2. Testing Models Endpoint..." -ForegroundColor Yellow
try {
    $headers = @{ 'Authorization' = "Bearer $ApiKey" }
    $models = Invoke-RestMethod -Uri "$baseUrl/v1/models" -Headers $headers
    Write-Host "   Found $($models.data.Count) models" -ForegroundColor Green
    if ($models.data.Count -gt 0) {
        Write-Host "   First 3 models:" -ForegroundColor Green
        $models.data | Select-Object -First 3 | ForEach-Object {
            Write-Host "     - $($_.id)" -ForegroundColor Gray
        }
    }
} catch {
    Write-Host "   [ERROR] Models request failed: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.ErrorDetails.Message) {
        $errorDetail = $_.ErrorDetails.Message | ConvertFrom-Json
        Write-Host "   Detail: $($errorDetail.detail)" -ForegroundColor Yellow
    }
}
Write-Host ""

# Test 3: Chat Completions (with OpenAI preference)
Write-Host "3. Testing Chat Completions (OpenAI)..." -ForegroundColor Yellow
try {
    $headers = @{
        'Authorization' = "Bearer $ApiKey"
        'Content-Type' = 'application/json'
    }
    $body = @{
        messages = @(
            @{ role = "user"; content = "Say 'Hello from OpenAI' in exactly 3 words" }
        )
        model = "gpt-3.5-turbo"
        provider_preference = "openai"
    } | ConvertTo-Json -Depth 10
    
    $response = Invoke-RestMethod -Uri "$baseUrl/v1/chat/completions" -Method Post -Headers $headers -Body $body
    
    Write-Host "   [SUCCESS] Chat completion successful!" -ForegroundColor Green
    Write-Host "   Model: $($response.model)" -ForegroundColor Green
    Write-Host "   Provider: $($response.provider)" -ForegroundColor Green
    Write-Host "   Response: $($response.choices[0].message.content)" -ForegroundColor Green
    Write-Host "   Tokens used: $($response.usage.total_tokens)" -ForegroundColor Green
    Write-Host "   Cost: `$$($response.cost)" -ForegroundColor Green
    Write-Host "   Latency: $($response.latency_ms)ms" -ForegroundColor Green
} catch {
    Write-Host "   [ERROR] Chat completion failed: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.ErrorDetails.Message) {
        $errorDetail = $_.ErrorDetails.Message | ConvertFrom-Json
        Write-Host "   Detail: $($errorDetail.detail)" -ForegroundColor Yellow
        
        if ($errorDetail.detail -like "*429*") {
            Write-Host ""
            Write-Host "   [INFO] OpenAI rate limit exceeded. This means:" -ForegroundColor Cyan
            Write-Host "     - Authentication is working" -ForegroundColor Cyan
            Write-Host "     - API calls are reaching OpenAI" -ForegroundColor Cyan
            Write-Host "     - You've hit OpenAI's rate limit" -ForegroundColor Cyan
            Write-Host "     - Wait a few minutes and try again" -ForegroundColor Cyan
        }
    }
}
Write-Host ""

Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host "Test Complete!" -ForegroundColor Cyan
