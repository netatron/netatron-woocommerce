#!/bin/bash

# Script to create WooCommerce API key via WP-CLI
# Run this after WordPress and WooCommerce are installed

echo "Creating WooCommerce API key..."

docker-compose exec wordpress wp wc customer create \
  --user=admin \
  --description="Netatron API Key" \
  --permissions=read_write \
  --format=json

echo ""
echo "Or create manually:"
echo "1. Go to: WooCommerce → Settings → Advanced → REST API"
echo "2. Click 'Add key'"
echo "3. Set permissions to 'Read/Write'"
echo "4. Generate and save the keys"
