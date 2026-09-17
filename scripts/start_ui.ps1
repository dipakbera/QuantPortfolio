param(
    [int]$Port = 8501
)

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "Starting QuantPortfolio Streamlit UI..."
Write-Host "Port: $Port"
Write-Host ""

python -m streamlit run `
    src\quantportfolio\ui\app.py `
    --server.port $Port `
    --server.address 0.0.0.0