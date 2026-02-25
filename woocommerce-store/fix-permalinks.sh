#!/bin/bash

# Fix WordPress permalinks via WP-CLI
# This enables REST API endpoints

echo "Fixing WordPress permalinks..."

docker-compose exec wordpress wp rewrite flush --allow-root
docker-compose exec wordpress wp option update permalink_structure '/%postname%/' --allow-root
docker-compose exec wordpress wp rewrite flush --allow-root

echo "Permalinks updated. REST API should now work."
