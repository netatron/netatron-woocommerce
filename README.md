# Netatron Bot - ETAP 1 Backend

Production-ready FastAPI backend for WooCommerce AI agent.

## Features (ETAP 1)

- ✅ Store Discovery - Automatic WooCommerce API detection
- ✅ Capability Mapping - Formal store capabilities
- ✅ Product Normalization - WooCommerce ↔ Internal format
- ✅ Basic Actions - list_products, create_product, delete_product
- ✅ Natural Language Interface - NL → ActionRequest via OpenAI
- ✅ Audit Logging - All actions logged
- ✅ Deterministic Backend - LLM has zero autonomy

## Requirements

- Python 3.11+
- PostgreSQL 12+
- OpenAI API key

## Setup

1. **Clone and install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env with your values
```

Required environment variables:
- `OPENAI_API_KEY` - OpenAI API key
- `OPENAI_MODEL` - Model name (default: gpt-4o-mini)
- `DATABASE_URL` - PostgreSQL connection string
- `ENCRYPTION_KEY` - Fernet key for encrypting credentials (generate with: `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`)

3. **Set up database:**
```bash
psql -U postgres -d netatron -f app/db/schema.sql
```

Or create database manually:
```sql
CREATE DATABASE netatron;
\c netatron
\i app/db/schema.sql
```

4. **Run the application:**
```bash
python run.py
```

Or with uvicorn directly:
```bash
uvicorn app.main:app --reload
```

## API Endpoints

### Discover Store
```bash
POST /stores/discover
{
  "base_url": "https://example.com",
  "consumer_key": "ck_...",
  "consumer_secret": "cs_..."
}
```

### Get Store Capabilities
```bash
GET /stores/{store_id}/capabilities
```

### Execute Action (Natural Language)
```bash
POST /actions/execute
{
  "store_id": "uuid",
  "command": "Add a product called Wooden Table for 499 PLN"
}
```

### Execute Action (JSON)
```bash
POST /actions/execute
{
  "store_id": "uuid",
  "action": "list_products",
  "filters": {
    "category": "Furniture",
    "per_page": 10
  }
}
```

## Architecture

```
app/
 ├── main.py              # FastAPI application
 ├── api/                 # API endpoints
 ├── discovery/           # Store discovery service
 ├── normalizer/          # Product normalization
 ├── actions/             # Action executor
 ├── llm/                 # LLM interface (OpenAI)
 ├── models/              # Pydantic models
 ├── db/                  # Database layer
 ├── security/            # Encryption & auth
 └── utils/               # Utilities
```

## Key Principles

- **Deterministic** - Every action is explicit and validated
- **LLM has zero autonomy** - Only translates NL → JSON
- **No agent frameworks** - Pure FastAPI + OpenAI API
- **Audit everything** - All actions logged
- **Fail loudly** - No silent failures

## Development

Run with auto-reload:
```bash
uvicorn app.main:app --reload
```

Check health:
```bash
curl http://localhost:8000/health
```

## Testing

Example workflow:

1. **Discover a store:**
```bash
curl -X POST http://localhost:8000/stores/discover \
  -H "Content-Type: application/json" \
  -d '{
    "base_url": "https://your-store.com",
    "consumer_key": "ck_...",
    "consumer_secret": "cs_..."
  }'
```

2. **Execute action via NL:**
```bash
curl -X POST http://localhost:8000/actions/execute \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store-id",
    "command": "Show me all products from category Furniture"
  }'
```

3. **Create product via NL:**
```bash
curl -X POST http://localhost:8000/actions/execute \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store-id",
    "command": "Add a product called Wooden Table for 499 PLN"
  }'
```

## License

Proprietary - All rights reserved
