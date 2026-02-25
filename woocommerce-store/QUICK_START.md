# Quick Start Guide

## Szybki start (5 minut)

### 1. Uruchom sklep

**Windows:**
```powershell
cd woocommerce-store
.\setup.ps1
```

**Linux/Mac:**
```bash
cd woocommerce-store
chmod +x setup.sh
./setup.sh
```

**Lub ręcznie:**
```bash
docker-compose up -d
```

### 2. Zainstaluj WordPress

1. Otwórz: http://localhost:8080
2. Wybierz język → Continue
3. Wypełnij:
   - **Title:** Netatron Test Store
   - **Username:** admin
   - **Password:** admin123
   - **Email:** admin@example.com
4. Kliknij "Install WordPress"

### 3. Zainstaluj WooCommerce

1. Zaloguj się: http://localhost:8080/wp-admin
2. Plugins → Add New
3. Wyszukaj "WooCommerce" → Install → Activate
4. Przejdź przez wizard (możesz pominąć płatności)

### 4. Utwórz API Key

1. WooCommerce → Settings → Advanced → REST API
2. Add key:
   - Description: `Netatron API`
   - User: `admin`
   - Permissions: `Read/Write`
3. Generate API key
4. **Zapisz Consumer Key i Consumer Secret**

### 5. Zaktualizuj backend

W `.env` backendu:
```
WOO_BASE_URL=http://localhost:8080
WOO_CONSUMER_KEY=ck_...
WOO_CONSUMER_SECRET=cs_...
```

### 6. Odkryj sklep w backendzie

```bash
python scripts/02_discover_store.py
```

Lub przez API:
```bash
curl -X POST http://localhost:8000/stores/discover \
  -H "Content-Type: application/json" \
  -d '{
    "base_url": "http://localhost:8080",
    "consumer_key": "ck_...",
    "consumer_secret": "cs_..."
  }'
```

## Gotowe!

Teraz możesz używać frontendu do zarządzania sklepem.

## Zatrzymanie

```bash
docker-compose down
```

## Reset (usuwa wszystkie dane)

```bash
docker-compose down -v
docker-compose up -d
```
