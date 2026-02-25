# Aktualizacja .env w Backendzie

Po utworzeniu API key w WooCommerce, zaktualizuj plik `.env` w głównym katalogu projektu:

```env
WOO_BASE_URL=http://localhost:8080
WOO_CONSUMER_KEY=ck_...  # Z WooCommerce → Settings → Advanced → REST API
WOO_CONSUMER_SECRET=cs_...  # Z WooCommerce → Settings → Advanced → REST API
```

## Jak uzyskać API keys:

1. Zaloguj się do WordPress: http://localhost:8080/wp-admin
2. Przejdź do: WooCommerce → Settings → Advanced → REST API
3. Kliknij "Add key"
4. Wypełnij:
   - Description: `Netatron API`
   - User: wybierz administratora
   - Permissions: `Read/Write`
5. Kliknij "Generate API key"
6. Skopiuj:
   - Consumer Key (zaczyna się od `ck_`)
   - Consumer Secret (zaczyna się od `cs_`)

## Automatyczna aktualizacja (PowerShell):

```powershell
cd "c:\Users\13527\Desktop\PROJEKTy osobiste\Netatron Bot"
$consumerKey = Read-Host "Enter Consumer Key (ck_...)"
$consumerSecret = Read-Host "Enter Consumer Secret (cs_...)"

(Get-Content .env) -replace 'WOO_CONSUMER_KEY=.*', "WOO_CONSUMER_KEY=$consumerKey" | Set-Content .env
(Get-Content .env) -replace 'WOO_CONSUMER_SECRET=.*', "WOO_CONSUMER_SECRET=$consumerSecret" | Set-Content .env

Write-Host "✅ .env updated!" -ForegroundColor Green
```

## Po aktualizacji:

1. Zrestartuj backend (jeśli działa)
2. Uruchom discovery:
   ```bash
   python scripts/02_discover_store.py
   ```
