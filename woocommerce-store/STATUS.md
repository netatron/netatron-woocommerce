# Status WooCommerce Store

## Sprawdzenie statusu

### 1. Sprawdź czy kontenery działają:
```powershell
cd woocommerce-store
docker-compose ps
```

### 2. Sprawdź logi WordPress:
```powershell
docker-compose logs wordpress
```

### 3. Sprawdź czy WordPress odpowiada:
Otwórz w przeglądarce: http://localhost:8080

### 4. Sprawdź czy WooCommerce jest zainstalowany:
Otwórz: http://localhost:8080/wp-json/wc/v3

Jeśli widzisz błąd 404, WooCommerce nie jest zainstalowany.

## Instalacja WooCommerce

1. Otwórz: http://localhost:8080/wp-admin
2. Zaloguj się (jeśli nie masz konta, musisz najpierw zainstalować WordPress)
3. Przejdź do: Plugins → Add New
4. Wyszukaj "WooCommerce"
5. Kliknij "Install Now" i "Activate"
6. Przejdź przez wizard konfiguracji

## Utworzenie API Key

Po zainstalowaniu WooCommerce:

1. WooCommerce → Settings → Advanced → REST API
2. Kliknij "Add key"
3. Ustaw:
   - Description: `Netatron API`
   - User: administrator
   - Permissions: `Read/Write`
4. Kliknij "Generate API key"
5. Skopiuj Consumer Key i Consumer Secret

## Test API

```powershell
# Test WordPress JSON API
Invoke-WebRequest http://localhost:8080/wp-json

# Test WooCommerce API (wymaga autoryzacji)
Invoke-WebRequest http://localhost:8080/wp-json/wc/v3
```

## Troubleshooting

### WordPress nie odpowiada
- Sprawdź logi: `docker-compose logs wordpress`
- Sprawdź czy port 8080 jest wolny
- Zrestartuj: `docker-compose restart wordpress`

### WooCommerce nie działa
- Sprawdź czy plugin jest aktywowany
- Sprawdź logi: `docker-compose logs wordpress`
- Zrestartuj WordPress: `docker-compose restart wordpress`

### Błąd połączenia z bazą danych
- Sprawdź czy MySQL działa: `docker-compose ps db`
- Sprawdź logi: `docker-compose logs db`
- Zrestartuj: `docker-compose restart db`
