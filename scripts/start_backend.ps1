# Start backend in background

$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptPath

Write-Host "Starting backend..." -ForegroundColor Yellow

# Change to project directory
Set-Location $projectRoot

# Start backend
$process = Start-Process python -ArgumentList "run.py" -PassThru -WindowStyle Minimized

Write-Host "Backend process started (PID: $($process.Id))" -ForegroundColor Green
Write-Host "Waiting for backend to be ready..." -ForegroundColor Yellow

# Wait for backend to be ready
$maxWait = 30
$waited = 0
$ready = $false

while ($waited -lt $maxWait -and -not $ready) {
    Start-Sleep -Seconds 1
    $waited++
    
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -TimeoutSec 2 -ErrorAction Stop
        if ($response.StatusCode -eq 200) {
            $ready = $true
            Write-Host "[OK] Backend is ready!" -ForegroundColor Green
            Write-Host "API available at: http://localhost:8000" -ForegroundColor White
        }
    } catch {
        # Continue waiting
        if ($waited % 5 -eq 0) {
            Write-Host "  Still waiting... ($waited/$maxWait seconds)" -ForegroundColor Gray
        }
    }
}

if (-not $ready) {
    Write-Host "[WARN] Backend may not be ready yet" -ForegroundColor Yellow
    Write-Host "Check if there are any errors in the backend window" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "To stop backend, run:" -ForegroundColor Yellow
Write-Host "  Get-Process python | Where-Object {`$_.Path -like '*Python313*'} | Stop-Process" -ForegroundColor White
