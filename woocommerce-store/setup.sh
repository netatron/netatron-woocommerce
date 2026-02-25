#!/bin/bash

echo "=========================================="
echo "WooCommerce Store Setup"
echo "=========================================="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running"
    echo "Please start Docker Desktop and try again"
    exit 1
fi

echo "[1/3] Starting containers..."
docker-compose up -d

echo ""
echo "[2/3] Waiting for services to be ready..."
sleep 10

echo ""
echo "[3/3] Checking services..."
if docker-compose ps | grep -q "Up"; then
    echo "✅ Services are running!"
    echo ""
    echo "Next steps:"
    echo "1. Open http://localhost:8080 in your browser"
    echo "2. Complete WordPress installation"
    echo "3. Install WooCommerce plugin"
    echo "4. Generate REST API keys"
    echo ""
    echo "See README.md for detailed instructions"
else
    echo "❌ Some services failed to start"
    echo "Check logs with: docker-compose logs"
fi
