# PowerShell script to setup WooCommerce store

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "WooCommerce Store Setup" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is running
try {
    docker info | Out-Null
    Write-Host "[OK] Docker is running" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Docker is not running" -ForegroundColor Red
    Write-Host "Please start Docker Desktop and try again" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "[1/3] Starting containers..." -ForegroundColor Yellow
docker-compose up -d

Write-Host ""
Write-Host "[2/3] Waiting for services to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

Write-Host ""
Write-Host "[3/3] Checking services..." -ForegroundColor Yellow
$services = docker-compose ps

if ($services -match "Up") {
    Write-Host "[OK] Services are running!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "1. Open http://localhost:8080 in your browser" -ForegroundColor White
    Write-Host "2. Complete WordPress installation" -ForegroundColor White
    Write-Host "3. Install WooCommerce plugin" -ForegroundColor White
    Write-Host "4. Generate REST API keys" -ForegroundColor White
    Write-Host ""
    Write-Host "See README.md for detailed instructions" -ForegroundColor Gray
} else {
    Write-Host "[ERROR] Some services failed to start" -ForegroundColor Red
    Write-Host "Check logs with: docker-compose logs" -ForegroundColor Yellow
}
