# PowerShell script for complete test workflow

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "NETATRON BOT - COMPLETE TEST WORKFLOW" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Setup database
Write-Host "STEP 1: Setting up database..." -ForegroundColor Yellow
python scripts/setup_db.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Database setup failed" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Step 2: Start backend in background
Write-Host "STEP 2: Starting backend server..." -ForegroundColor Yellow
$backendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    python scripts/start_backend.py
}
Write-Host "Backend started (Job ID: $($backendJob.Id))" -ForegroundColor Green
Write-Host "Waiting for server to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 5
Write-Host ""

# Step 3: Run tests
Write-Host "STEP 3: Running product addition tests..." -ForegroundColor Yellow
python scripts/test_add_product.py
$testResult = $LASTEXITCODE
Write-Host ""

# Step 4: Stop backend
Write-Host "STEP 4: Stopping backend server..." -ForegroundColor Yellow
Stop-Job -Job $backendJob
Remove-Job -Job $backendJob
Write-Host "Backend stopped" -ForegroundColor Green
Write-Host ""

if ($testResult -eq 0) {
    Write-Host "✓ All tests completed successfully!" -ForegroundColor Green
    exit 0
} else {
    Write-Host "✗ Tests failed" -ForegroundColor Red
    exit 1
}
