# PowerShell script to start PostgreSQL on Windows

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "PostgreSQL Startup Helper" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Try to find PostgreSQL service
$services = Get-Service | Where-Object {$_.DisplayName -like "*PostgreSQL*"}

if ($services.Count -eq 0) {
    Write-Host "[ERROR] PostgreSQL service not found." -ForegroundColor Red
    Write-Host ""
    Write-Host "Options:" -ForegroundColor Yellow
    Write-Host "1. Install PostgreSQL from: https://www.postgresql.org/download/windows/" -ForegroundColor White
    Write-Host "2. Use Docker: docker run --name postgres -e POSTGRES_PASSWORD=postgres -p 5432:5432 -d postgres" -ForegroundColor White
    Write-Host "3. Use SQLite (modify code to use SQLite instead)" -ForegroundColor White
    exit 1
}

Write-Host "Found PostgreSQL services:" -ForegroundColor Green
foreach ($service in $services) {
    Write-Host "  - $($service.DisplayName) ($($service.Name)): $($service.Status)" -ForegroundColor White
}

Write-Host ""

# Try to start the first PostgreSQL service
$serviceToStart = $services[0]

if ($serviceToStart.Status -eq 'Running') {
    Write-Host "[OK] PostgreSQL is already running: $($serviceToStart.DisplayName)" -ForegroundColor Green
    exit 0
}

Write-Host "Attempting to start: $($serviceToStart.DisplayName)..." -ForegroundColor Yellow

try {
    Start-Service -Name $serviceToStart.Name
    Start-Sleep -Seconds 2
    
    $service = Get-Service -Name $serviceToStart.Name
    if ($service.Status -eq 'Running') {
        Write-Host "[OK] PostgreSQL started successfully!" -ForegroundColor Green
        Write-Host ""
        Write-Host "Service: $($service.DisplayName)" -ForegroundColor White
        Write-Host "Status: $($service.Status)" -ForegroundColor White
        exit 0
    } else {
        Write-Host "[ERROR] Failed to start PostgreSQL. Status: $($service.Status)" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "[ERROR] Failed to start PostgreSQL: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "Try running as Administrator:" -ForegroundColor Yellow
    Write-Host "  net start $($serviceToStart.Name)" -ForegroundColor White
    exit 1
}
