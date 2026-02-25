# Script to fix port conflicts and start PostgreSQL

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Port Conflict Resolution" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check what's using port 5432
Write-Host "Checking port 5432..." -ForegroundColor Yellow
$portUsers = netstat -ano | findstr :5432

if ($portUsers) {
    Write-Host "[WARN] Port 5432 is in use:" -ForegroundColor Yellow
    Write-Host $portUsers -ForegroundColor White
    
    # Extract PIDs
    $pids = $portUsers | ForEach-Object {
        if ($_ -match '\s+(\d+)$') {
            $matches[1]
        }
    } | Select-Object -Unique
    
    Write-Host ""
    Write-Host "Processes using port 5432:" -ForegroundColor Yellow
    foreach ($pid in $pids) {
        try {
            $proc = Get-Process -Id $pid -ErrorAction SilentlyContinue
            if ($proc) {
                Write-Host "  PID $pid : $($proc.ProcessName) - $($proc.Path)" -ForegroundColor White
            }
        } catch {
            Write-Host "  PID $pid : (process not found)" -ForegroundColor Gray
        }
    }
    
    Write-Host ""
    Write-Host "Options:" -ForegroundColor Yellow
    Write-Host "1. Kill processes using port 5432 (WARNING: may stop other PostgreSQL instances)" -ForegroundColor White
    Write-Host "2. Use different port for Docker PostgreSQL" -ForegroundColor White
    Write-Host "3. Stop existing PostgreSQL service" -ForegroundColor White
    Write-Host ""
    
    $choice = Read-Host "Choose option (1/2/3) or press Enter to skip"
    
    if ($choice -eq "1") {
        Write-Host "Killing processes..." -ForegroundColor Yellow
        foreach ($pid in $pids) {
            try {
                Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
                Write-Host "  Stopped PID $pid" -ForegroundColor Green
            } catch {
                Write-Host "  Could not stop PID $pid" -ForegroundColor Red
            }
        }
        Start-Sleep -Seconds 2
    } elseif ($choice -eq "2") {
        $newPort = Read-Host "Enter new port (default: 5433)"
        if ([string]::IsNullOrWhiteSpace($newPort)) {
            $newPort = "5433"
        }
        Write-Host "Will use port $newPort for Docker PostgreSQL" -ForegroundColor Yellow
        Write-Host "Update DATABASE_URL in .env to: postgresql://postgres:postgres@localhost:$newPort/netatron" -ForegroundColor Yellow
    } elseif ($choice -eq "3") {
        Write-Host "Stopping PostgreSQL services..." -ForegroundColor Yellow
        $services = Get-Service | Where-Object {$_.DisplayName -like "*PostgreSQL*"}
        foreach ($service in $services) {
            try {
                Stop-Service -Name $service.Name -Force
                Write-Host "  Stopped: $($service.DisplayName)" -ForegroundColor Green
            } catch {
                Write-Host "  Could not stop: $($service.DisplayName)" -ForegroundColor Red
            }
        }
        Start-Sleep -Seconds 2
    }
} else {
    Write-Host "[OK] Port 5432 is free" -ForegroundColor Green
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Checking Docker..." -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# Check if Docker is running
try {
    docker ps | Out-Null
    Write-Host "[OK] Docker is running" -ForegroundColor Green
    
    # Check for existing PostgreSQL container
    $container = docker ps -a --filter "name=netatron-postgres" --format "{{.Names}}"
    
    if ($container -eq "netatron-postgres") {
        $running = docker ps --filter "name=netatron-postgres" --format "{{.Names}}"
        if ($running -eq "netatron-postgres") {
            Write-Host "[OK] PostgreSQL container is running" -ForegroundColor Green
        } else {
            Write-Host "[INFO] Starting existing container..." -ForegroundColor Yellow
            docker start netatron-postgres
            Start-Sleep -Seconds 3
            Write-Host "[OK] Container started" -ForegroundColor Green
        }
    } else {
        Write-Host "[INFO] Creating new PostgreSQL container..." -ForegroundColor Yellow
        docker run --name netatron-postgres `
            -e POSTGRES_USER=postgres `
            -e POSTGRES_PASSWORD=postgres `
            -e POSTGRES_DB=netatron `
            -p 5432:5432 `
            -d postgres:15
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "[OK] Container created" -ForegroundColor Green
            Write-Host "Waiting for PostgreSQL to start..." -ForegroundColor Yellow
            Start-Sleep -Seconds 5
        }
    }
} catch {
    Write-Host "[ERROR] Docker is not running or not accessible" -ForegroundColor Red
    Write-Host "Please start Docker Desktop" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Testing PostgreSQL connection..." -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# Test connection
$maxRetries = 5
$retryCount = 0
$connected = $false

while ($retryCount -lt $maxRetries -and -not $connected) {
    try {
        $test = Test-NetConnection -ComputerName localhost -Port 5432 -InformationLevel Quiet -WarningAction SilentlyContinue
        if ($test) {
            $connected = $true
            Write-Host "[OK] PostgreSQL is accessible on port 5432" -ForegroundColor Green
        }
    } catch {
        # Continue
    }
    
    if (-not $connected) {
        $retryCount++
        Write-Host "  Retrying... ($retryCount/$maxRetries)" -ForegroundColor Gray
        Start-Sleep -Seconds 2
    }
}

if (-not $connected) {
    Write-Host "[WARN] Could not connect to PostgreSQL on port 5432" -ForegroundColor Yellow
    Write-Host "You may need to:" -ForegroundColor Yellow
    Write-Host "  1. Start Docker Desktop" -ForegroundColor White
    Write-Host "  2. Start local PostgreSQL service" -ForegroundColor White
    Write-Host "  3. Check firewall settings" -ForegroundColor White
} else {
    Write-Host ""
    Write-Host "[SUCCESS] PostgreSQL is ready!" -ForegroundColor Green
    Write-Host "You can now run: python scripts/01_setup_db.py" -ForegroundColor White
}
