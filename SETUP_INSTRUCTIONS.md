# Instrukcje Uruchomienia i Testowania

## Krok 1: Uruchom PostgreSQL

PostgreSQL musi być uruchomiony przed rozpoczęciem testów.

**Windows:**
```powershell
# Sprawdź czy PostgreSQL jest zainstalowany
Get-Service -Name postgresql*

# Jeśli nie działa, uruchom:
net start postgresql-x64-XX  # XX to wersja, np. 15
```

**Alternatywnie:**
- Użyj pgAdmin lub innego narzędzia do zarządzania PostgreSQL
- Upewnij się, że serwer nasłuchuje na porcie 5432

## Krok 2: Skonfiguruj bazę danych

Edytuj `.env` i ustaw prawidłowy `DATABASE_URL`:
```
DATABASE_URL=postgresql://postgres:twoje_haslo@localhost:5432/netatron
```

## Krok 3: Uruchom backend

W jednym terminalu:
```bash
python run.py
```

Backend będzie dostępny pod adresem: http://localhost:8000

## Krok 4: Uruchom testy

W drugim terminalu:

### Sprawdź wymagania:
```bash
python scripts/00_check_prerequisites.py
```

### Uruchom wszystkie testy:
```bash
python scripts/run_all_tests.py
```

### Lub uruchom testy pojedynczo:

1. **Setup bazy danych:**
```bash
python scripts/01_setup_db.py
```

2. **Odkryj sklep:**
```bash
python scripts/02_discover_store.py
```

3. **Test tworzenia produktów (NL):**
```bash
python scripts/03_test_create_product_nl.py
```

4. **Test listowania produktów (NL):**
```bash
python scripts/04_test_list_products_nl.py
```

## Rozwiązywanie problemów

### PostgreSQL nie działa
- Sprawdź czy PostgreSQL jest zainstalowany
- Sprawdź czy serwis jest uruchomiony
- Sprawdź port (domyślnie 5432)

### Backend nie startuje
- Sprawdź czy port 8000 jest wolny
- Sprawdź czy wszystkie zależności są zainstalowane: `pip install -r requirements.txt`
- Sprawdź logi błędów

### Błędy połączenia z API
- Upewnij się, że backend jest uruchomiony
- Sprawdź czy API odpowiada: `curl http://localhost:8000/health`

### Błędy LLM
- Sprawdź czy `OPENAI_API_KEY` jest ustawiony w `.env`
- Sprawdź czy masz środki na koncie OpenAI

## Struktura testów

```
scripts/
├── 00_check_prerequisites.py  # Sprawdza wymagania
├── 01_setup_db.py             # Tworzy bazę i migracje
├── 02_discover_store.py        # Odkrywa sklep WooCommerce
├── 03_test_create_product_nl.py  # Testuje tworzenie produktów przez NL
├── 04_test_list_products_nl.py   # Testuje listowanie produktów przez NL
└── run_all_tests.py            # Uruchamia wszystkie testy
```

## Przykładowe komendy NL testowane

- "Add a product called Wooden Table for 499 PLN with description 'Beautiful handcrafted wooden table'"
- "Create a product named Office Chair priced at 299.99 PLN, status publish, with category Furniture"
- "Show me all products"
- "List all published products"
- "Find products with 'Table' in the name"
