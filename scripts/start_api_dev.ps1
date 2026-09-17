param(
    [string]$HostAddress = "127.0.0.1",
    [int]$Port = 8000
)

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "Starting QuantPortfolio API in development mode..."
Write-Host "Host: $HostAddress"
Write-Host "Port: $Port"
Write-Host ""

python -m uvicorn `
    quantportfolio.api.app:app `
    --host $HostAddress `
    --port $Port `
    --reload