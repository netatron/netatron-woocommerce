# PowerShell script to check WooCommerce store status

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "WooCommerce Store Status" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Container Status:" -ForegroundColor Yellow
docker-compose ps

Write-Host ""
Write-Host "WordPress URL: http://localhost:8080" -ForegroundColor Green
Write-Host "Admin URL: http://localhost:8080/wp-admin" -ForegroundColor Green
Write-Host "REST API: http://localhost:8080/wp-json/wc/v3" -ForegroundColor Green

Write-Host ""
Write-Host "To check logs:" -ForegroundColor Yellow
Write-Host "  docker-compose logs wordpress" -ForegroundColor White
Write-Host "  docker-compose logs db" -ForegroundColor White
