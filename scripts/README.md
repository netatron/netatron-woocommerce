# Test Scripts

Scripts do testowania backendu Netatron Bot ETAP 1.

## Wymagania

- Backend uruchomiony (`python run.py`)
- PostgreSQL skonfigurowany
- Zmienne środowiskowe w `.env` ustawione

## Skrypty

### 01_setup_db.py
Tworzy bazę danych i uruchamia migracje.

```bash
python scripts/01_setup_db.py
```

### 02_discover_store.py
Odkrywa i onboarduje sklep WooCommerce.

```bash
python scripts/02_discover_store.py
```

### 03_test_create_product_nl.py
Testuje tworzenie produktów przez język naturalny.

```bash
python scripts/03_test_create_product_nl.py
```

### 04_test_list_products_nl.py
Testuje listowanie produktów przez język naturalny.

```bash
python scripts/04_test_list_products_nl.py
```

### run_all_tests.py
Uruchamia wszystkie testy w kolejności.

```bash
python scripts/run_all_tests.py
```

## Uruchomienie wszystkich testów

```bash
# W jednym terminalu - uruchom backend
python run.py

# W drugim terminalu - uruchom testy
python scripts/run_all_tests.py
```

## Pliki pomocnicze

- `.store_id` - zapisany ID sklepu po discovery
- `.test_results.json` - wyniki testów
