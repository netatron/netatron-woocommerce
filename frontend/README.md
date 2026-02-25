# Netatron Frontend

Simple, clean control panel for WooCommerce store management via natural language.

## Setup

```bash
npm install
npm run dev
```

Frontend runs on http://localhost:3000

## Configuration

Edit `src/config.ts` to set:
- `API_BASE_URL` - Backend API URL (default: http://localhost:8000)
- `STORE_ID` - Store UUID (hardcoded for ETAP 1)

## Usage

1. Enter a natural language command in the input field
2. Click "Execute" or press Enter
3. View the result and updated product list

## Examples

- "Add a product called Desk Lamp for 129 PLN"
- "Show me all products"
- "Delete product with ID 97"
