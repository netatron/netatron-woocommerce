# WooCommerce Store - Local Development

Przykładowy sklep WooCommerce uruchomiony w Dockerze na localhost.

## Uruchomienie

### 1. Uruchom sklep

```bash
cd woocommerce-store
docker-compose up -d
```

### 2. Zainstaluj WordPress

1. Otwórz przeglądarkę: http://localhost:8080
2. Wybierz język (np. English)
3. Wypełnij formularz:
   - Site Title: `Netatron Test Store`
   - Username: `admin`
   - Password: `admin123` (lub swoje)
   - Email: `admin@example.com`
4. Kliknij "Install WordPress"

### 3. Zainstaluj WooCommerce

1. Po zalogowaniu, przejdź do: Plugins → Add New
2. Wyszukaj "WooCommerce"
3. Kliknij "Install Now" i "Activate"
4. Przejdź przez wizard konfiguracji WooCommerce:
   - Wybierz branżę
   - Dodaj przykładowe produkty (opcjonalnie)
   - Skonfiguruj płatności (możesz pominąć)

### 4. Skonfiguruj REST API

1. Przejdź do: WooCommerce → Settings → Advanced → REST API
2. Kliknij "Add key"
3. Ustaw:
   - Description: `Netatron API Key`
   - User: wybierz administratora
   - Permissions: `Read/Write`
4. Kliknij "Generate API key"
5. **Zapisz:**
   - Consumer Key (starts with `ck_`)
   - Consumer Secret (starts with `cs_`)

### 5. Zaktualizuj konfigurację

Zaktualizuj `frontend/src/config.ts`:

```typescript
export const API_BASE_URL = "http://localhost:8000";
export const STORE_ID = "your-store-id-from-backend";
```

I w backendzie użyj:
- `WOO_BASE_URL=http://localhost:8080`
- `WOO_CONSUMER_KEY=ck_...`
- `WOO_CONSUMER_SECRET=cs_...`

## Dostęp

- **WordPress Admin:** http://localhost:8080/wp-admin
- **Sklep:** http://localhost:8080
- **REST API:** http://localhost:8080/wp-json/wc/v3

## Zatrzymanie

```bash
docker-compose down
```

## Usunięcie danych

```bash
docker-compose down -v
```

## Dodatkowe produkty testowe

Możesz dodać przykładowe produkty przez:
1. WooCommerce → Products → Add New
2. Lub użyć importu przykładowych danych z wizarda

## Troubleshooting

### Port 8080 zajęty
Zmień port w `docker-compose.yml`:
```yaml
ports:
  - "8081:80"  # Zamiast 8080
```

### Błąd połączenia z bazą danych
Poczekaj kilka sekund po uruchomieniu - MySQL potrzebuje czasu na start.

### Nie można zalogować się do WordPress
Sprawdź logi:
```bash
docker-compose logs wordpress
```

### Reset hasła
```bash
docker-compose exec wordpress wp user update admin --user_pass=admin123 --allow-root
```
