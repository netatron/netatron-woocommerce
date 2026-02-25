# PowerShell script to setup PostgreSQL using Docker

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "PostgreSQL Docker Setup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
try {
    $dockerVersion = docker --version
    Write-Host "[OK] Docker is installed: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Docker is not installed or not in PATH" -ForegroundColor Red
    Write-Host ""
    Write-Host "Install Docker Desktop from: https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    exit 1
}

# Check if container already exists
$containerName = "netatron-postgres"
$existingContainer = docker ps -a --filter "name=$containerName" --format "{{.Names}}"

if ($existingContainer -eq $containerName) {
    Write-Host "Container '$containerName' already exists." -ForegroundColor Yellow
    $running = docker ps --filter "name=$containerName" --format "{{.Names}}"
    
    if ($running -eq $containerName) {
        Write-Host "[OK] Container is already running!" -ForegroundColor Green
    } else {
        Write-Host "Starting existing container..." -ForegroundColor Yellow
        docker start $containerName
        Start-Sleep -Seconds 3
        Write-Host "[OK] Container started!" -ForegroundColor Green
    }
} else {
    Write-Host "Creating new PostgreSQL container..." -ForegroundColor Yellow
    Write-Host ""
    
    docker run --name $containerName `
        -e POSTGRES_USER=postgres `
        -e POSTGRES_PASSWORD=postgres `
        -e POSTGRES_DB=netatron `
        -p 5432:5432 `
        -d postgres:15
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] Container created and started!" -ForegroundColor Green
        Write-Host "Waiting for PostgreSQL to be ready..." -ForegroundColor Yellow
        Start-Sleep -Seconds 5
    } else {
        Write-Host "[ERROR] Failed to create container" -ForegroundColor Red
        exit 1
    }
}

# Test connection
Write-Host ""
Write-Host "Testing connection..." -ForegroundColor Yellow

$maxRetries = 10
$retryCount = 0
$connected = $false

while ($retryCount -lt $maxRetries -and -not $connected) {
    try {
        $result = docker exec $containerName pg_isready -U postgres
        if ($LASTEXITCODE -eq 0) {
            $connected = $true
            Write-Host "[OK] PostgreSQL is ready!" -ForegroundColor Green
        }
    } catch {
        # Continue retrying
    }
    
    if (-not $connected) {
        $retryCount++
        Write-Host "  Retrying... ($retryCount/$maxRetries)" -ForegroundColor Gray
        Start-Sleep -Seconds 2
    }
}

if (-not $connected) {
    Write-Host "[WARN] PostgreSQL might not be ready yet. Try again in a moment." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "PostgreSQL Docker Container Info" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Container Name: $containerName" -ForegroundColor White
Write-Host "Port: 5432" -ForegroundColor White
Write-Host "Database: netatron" -ForegroundColor White
Write-Host "User: postgres" -ForegroundColor White
Write-Host "Password: postgres" -ForegroundColor White
Write-Host ""
Write-Host "Update your .env file:" -ForegroundColor Yellow
Write-Host "DATABASE_URL=postgresql://postgres:postgres@localhost:5432/netatron" -ForegroundColor White
Write-Host ""
Write-Host "Useful commands:" -ForegroundColor Yellow
Write-Host "  docker stop $containerName    # Stop container" -ForegroundColor White
Write-Host "  docker start $containerName   # Start container" -ForegroundColor White
Write-Host "  docker logs $containerName    # View logs" -ForegroundColor White
Write-Host "  docker rm -f $containerName   # Remove container" -ForegroundColor White
Write-Host "============================================================" -ForegroundColor Cyan
