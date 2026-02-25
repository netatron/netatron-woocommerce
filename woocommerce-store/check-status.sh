#!/bin/bash

echo "=========================================="
echo "WooCommerce Store Status"
echo "=========================================="
echo ""

echo "Container Status:"
docker-compose ps

echo ""
echo "WordPress URL: http://localhost:8080"
echo "Admin URL: http://localhost:8080/wp-admin"
echo "REST API: http://localhost:8080/wp-json/wc/v3"

echo ""
echo "To check logs:"
echo "  docker-compose logs wordpress"
echo "  docker-compose logs db"
