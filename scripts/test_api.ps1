# PowerShell script to test GenOrchestrator API

param(
    [Parameter(Mandatory=$true)]
    [string]$ApiKey,
    
    [Parameter(Mandatory=$false)]
    [string]$Endpoint = "http://localhost:8000/v1/chat/completions",
    
    [Parameter(Mandatory=$false)]
    [string]$Message = "Hello!",
    
    [Parameter(Mandatory=$false)]
    [string]$Model = "gpt-3.5-turbo"
)

# Set up headers
$headers = @{
    'Authorization' = "Bearer $ApiKey"
    'Content-Type' = 'application/json'
}

# Set up request body
$body = @{
    messages = @(
        @{
            role = "user"
            content = $Message
        }
    )
    model = $Model
} | ConvertTo-Json -Depth 10

Write-Host "Testing API endpoint: $Endpoint" -ForegroundColor Cyan
Write-Host "Model: $Model" -ForegroundColor Cyan
Write-Host "Message: $Message" -ForegroundColor Cyan
Write-Host ""

try {
    $response = Invoke-RestMethod -Uri $Endpoint -Method Post -Headers $headers -Body $body
    
    Write-Host "✅ Success!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Response:" -ForegroundColor Yellow
    $response | ConvertTo-Json -Depth 10
} catch {
    Write-Host "❌ Error: $($_.Exception.Message)" -ForegroundColor Red
    
    if ($_.ErrorDetails.Message) {
        Write-Host ""
        Write-Host "Error Details:" -ForegroundColor Yellow
        $_.ErrorDetails.Message | ConvertFrom-Json | ConvertTo-Json -Depth 10
    }
}
