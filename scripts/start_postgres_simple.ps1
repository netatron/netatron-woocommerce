# Simple script to start PostgreSQL

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "PostgreSQL Startup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Option 1: Try Docker
Write-Host "[1/3] Checking Docker..." -ForegroundColor Yellow
try {
    docker ps 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] Docker is running" -ForegroundColor Green
        
        # Check if container exists
        $container = docker ps -a --filter "name=netatron-postgres" --format "{{.Names}}" 2>&1
        if ($container -eq "netatron-postgres") {
            $running = docker ps --filter "name=netatron-postgres" --format "{{.Names}}" 2>&1
            if ($running -eq "netatron-postgres") {
                Write-Host "[OK] PostgreSQL container is already running!" -ForegroundColor Green
                Write-Host ""
                Write-Host "You can now run: python scripts/01_setup_db.py" -ForegroundColor White
                exit 0
            } else {
                Write-Host "Starting existing container..." -ForegroundColor Yellow
                docker start netatron-postgres 2>&1 | Out-Null
                Start-Sleep -Seconds 5
                Write-Host "[OK] Container started!" -ForegroundColor Green
                Write-Host ""
                Write-Host "You can now run: python scripts/01_setup_db.py" -ForegroundColor White
                exit 0
            }
        } else {
            Write-Host "Creating new PostgreSQL container..." -ForegroundColor Yellow
            docker run --name netatron-postgres `
                -e POSTGRES_USER=postgres `
                -e POSTGRES_PASSWORD=postgres `
                -e POSTGRES_DB=netatron `
                -p 5432:5432 `
                -d postgres:15 2>&1 | Out-Null
            
            if ($LASTEXITCODE -eq 0) {
                Write-Host "[OK] Container created! Waiting for PostgreSQL to start..." -ForegroundColor Green
                Start-Sleep -Seconds 8
                Write-Host "[OK] PostgreSQL should be ready!" -ForegroundColor Green
                Write-Host ""
                Write-Host "You can now run: python scripts/01_setup_db.py" -ForegroundColor White
                exit 0
            }
        }
    }
} catch {
    # Docker not available, continue to next option
}

Write-Host "[WARN] Docker is not running or not available" -ForegroundColor Yellow
Write-Host ""

# Option 2: Try local PostgreSQL service
Write-Host "[2/3] Checking local PostgreSQL service..." -ForegroundColor Yellow
$services = Get-Service | Where-Object {$_.DisplayName -like "*PostgreSQL*"}

if ($services.Count -gt 0) {
    $service = $services[0]
    Write-Host "Found: $($service.DisplayName)" -ForegroundColor White
    
    if ($service.Status -eq 'Running') {
        Write-Host "[OK] PostgreSQL service is running!" -ForegroundColor Green
        Write-Host ""
        Write-Host "You can now run: python scripts/01_setup_db.py" -ForegroundColor White
        exit 0
    } else {
        Write-Host "Service is stopped. Attempting to start..." -ForegroundColor Yellow
        try {
            Start-Service -Name $service.Name -ErrorAction Stop
            Start-Sleep -Seconds 3
            Write-Host "[OK] PostgreSQL service started!" -ForegroundColor Green
            Write-Host ""
            Write-Host "You can now run: python scripts/01_setup_db.py" -ForegroundColor White
            exit 0
        } catch {
            Write-Host "[ERROR] Could not start service. Try running as Administrator:" -ForegroundColor Red
            Write-Host "  net start $($service.Name)" -ForegroundColor White
        }
    }
} else {
    Write-Host "[INFO] No local PostgreSQL service found" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "[3/3] Summary" -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "PostgreSQL is not running. Choose an option:" -ForegroundColor Yellow
Write-Host ""
Write-Host "Option 1: Start Docker Desktop" -ForegroundColor White
Write-Host "  1. Open Docker Desktop from Start menu" -ForegroundColor Gray
Write-Host "  2. Wait for it to start (check system tray)" -ForegroundColor Gray
Write-Host "  3. Run this script again: .\scripts\start_postgres_simple.ps1" -ForegroundColor Gray
Write-Host ""
Write-Host "Option 2: Install PostgreSQL locally" -ForegroundColor White
Write-Host "  1. Download from: https://www.postgresql.org/download/windows/" -ForegroundColor Gray
Write-Host "  2. Install with default settings" -ForegroundColor Gray
Write-Host "  3. Run this script again" -ForegroundColor Gray
Write-Host ""
Write-Host "Option 3: Use existing PostgreSQL" -ForegroundColor White
Write-Host "  If you have PostgreSQL installed, start it manually:" -ForegroundColor Gray
Write-Host "  net start postgresql-x64-15  (as Administrator)" -ForegroundColor Gray
Write-Host ""
