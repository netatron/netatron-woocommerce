# Fix WordPress permalinks to enable REST API

Write-Host "Fixing WordPress permalinks..." -ForegroundColor Yellow

# Check if WP-CLI is available in container
$hasWpCli = docker exec netatron-wp which wp 2>&1

if ($LASTEXITCODE -eq 0) {
    Write-Host "Using WP-CLI..." -ForegroundColor Green
    docker exec netatron-wp wp rewrite flush --allow-root 2>&1
    docker exec netatron-wp wp option update permalink_structure '/%postname%/' --allow-root 2>&1
    docker exec netatron-wp wp rewrite flush --allow-root 2>&1
    Write-Host "[OK] Permalinks updated via WP-CLI" -ForegroundColor Green
} else {
    Write-Host "[INFO] WP-CLI not available. Fix permalinks manually:" -ForegroundColor Yellow
    Write-Host "1. Go to: http://localhost:8080/wp-admin" -ForegroundColor White
    Write-Host "2. Settings -> Permalinks" -ForegroundColor White
    Write-Host "3. Select 'Post name' or any option other than 'Plain'" -ForegroundColor White
    Write-Host "4. Click 'Save Changes'" -ForegroundColor White
    Write-Host "5. This will enable REST API endpoints" -ForegroundColor White
}

Write-Host ""
Write-Host "After fixing permalinks, REST API should work at:" -ForegroundColor Cyan
Write-Host "  http://localhost:8080/wp-json" -ForegroundColor White
Write-Host "  http://localhost:8080/wp-json/wc/v3" -ForegroundColor White
