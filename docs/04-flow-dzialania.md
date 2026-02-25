# FLOW DZIAŁANIA

## Przegląd

Dokument opisuje **krok po kroku** jak system działa w trzech głównych scenariuszach:
1. Onboarding sklepu (Store Discovery)
2. Wykonanie polecenia w języku naturalnym
3. Wykonanie akcji przez JSON

---

## Scenariusz 1: Onboarding sklepu (Store Discovery)

### Krok 1: Przyjęcie żądania

**Input:**
- `base_url` - URL sklepu (np. "https://example.com")
- `consumer_key` - WooCommerce API consumer key
- `consumer_secret` - WooCommerce API consumer secret

**Akcja:**
- API Layer przyjmuje żądanie `POST /stores/discover`
- Walidacja podstawowa (URL format, obecność credentials)

### Krok 2: Sprawdzenie dostępności WordPress JSON API

**Akcja:**
- Store Discovery Module wykonuje `GET {base_url}/wp-json`
- Sprawdza status code:
  - `200` → `is_wp_json_available = true`
  - Inne → `is_wp_json_available = false`

**Zapis:**
- Wynik do StoreProfile (tymczasowy)

### Krok 3: Sprawdzenie dostępności WooCommerce API

**Akcja:**
- Store Discovery Module wykonuje `GET {base_url}/wp-json/wc/v3` (z autoryzacją)
- Sprawdza status code:
  - `200` → `is_wc_api_available = true`, `api_version = "v3"`
  - `404` → próba `GET {base_url}/wp-json/wc/v2`
    - `200` → `is_wc_api_available = true`, `api_version = "v2"`
    - Inne → `is_wc_api_available = false`

**Zapis:**
- Wynik do StoreProfile (tymczasowy)

### Krok 4: Wykrywanie endpointów

**Akcja:**
- Store Discovery Module wykonuje `GET {base_url}/wp-json` (jeśli dostępne)
- Parsuje odpowiedź JSON, szuka endpointów WooCommerce
- Zapisuje listę dostępnych endpointów do `api_endpoints`

**Przykład wykrytych endpointów:**
- `/wc/v3/products`
- `/wc/v3/products/categories`
- `/wc/v3/products/tags`

### Krok 5: Testowanie możliwości (Capabilities)

**Akcja dla każdej możliwości:**

**5.1. can_list_products:**
- `GET {base_url}/wp-json/wc/v3/products?per_page=1`
- Status `200` → `can_list_products = true`
- Inne → `can_list_products = false`

**5.2. can_get_product:**
- Jeśli `can_list_products = true`:
  - Pobierz pierwszy produkt z listy
  - `GET {base_url}/wp-json/wc/v3/products/{id}`
  - Status `200` → `can_get_product = true`
- Inne → `can_get_product = false`

**5.3. can_create_product:**
- `POST {base_url}/wp-json/wc/v3/products` (minimalny produkt testowy)
- Status `201` → `can_create_product = true`, zapisz ID produktu testowego
- Status `403` lub `401` → `can_create_product = false` (brak uprawnień)
- Inne → `can_create_product = false`

**5.4. can_delete_product:**
- Jeśli utworzono produkt testowy:
  - `DELETE {base_url}/wp-json/wc/v3/products/{id}?force=true`
  - Status `200` → `can_delete_product = true`
- Inne → `can_delete_product = false`

**5.5. Wykrywanie wymaganych pól:**
- Analiza odpowiedzi błędu przy próbie utworzenia produktu bez pól
- Zapis do `required_product_fields`

**5.6. Wykrywanie opcjonalnych pól:**
- Analiza struktury produktu z `can_get_product`
- Porównanie z minimalnym produktem
- Zapis do `optional_product_fields`

**5.7. Wykrywanie funkcji:**
- Sprawdzenie czy produkt ma pole `images` → `supports_product_images`
- Sprawdzenie czy produkt ma pole `categories` → `supports_product_categories`
- Sprawdzenie czy produkt ma pole `tags` → `supports_product_tags`
- Sprawdzenie czy produkt ma pole `variations` → `supports_product_variations`

**Zapis:**
- Wszystkie wyniki do StoreCapabilities

### Krok 6: Pobranie przykładowego produktu

**Akcja:**
- Jeśli `can_get_product = true`:
  - Pobierz pełny produkt przez `GET {base_url}/wp-json/wc/v3/products/{id}`
  - Przekaż do Product Normalizer Module

### Krok 7: Normalizacja produktu

**Akcja:**
- Product Normalizer Module analizuje strukturę produktu WooCommerce
- Tworzy mapowanie pól WooCommerce → NormalizedProduct
- Zapisuje mapowanie do `field_mappings` w bazie danych

**Przykład mapowania:**
- `name` → `name` (direct)
- `regular_price` → `price` (direct)
- `sale_price` → `sale_price` (direct)
- `stock_status` → `stock_status` (direct)
- `categories[].name` → `categories` (nested array)

### Krok 8: Zapis do bazy danych

**Akcja:**
- Utworzenie rekordu w tabeli `stores`:
  - `id` - UUID
  - `base_url` - z żądania
  - `consumer_key` - zaszyfrowane
  - `consumer_secret` - zaszyfrowane
  - `store_profile` - JSONB (StoreProfile)
  - `capabilities` - JSONB (StoreCapabilities)
  - `discovered_at` - aktualny timestamp

- Utworzenie rekordów w tabeli `field_mappings`:
  - Dla każdego zmapowanego pola

### Krok 9: Zwrócenie odpowiedzi

**Output:**
```json
{
  "store_id": "uuid",
  "store_profile": { /* StoreProfile */ },
  "capabilities": { /* StoreCapabilities */ },
  "discovered_at": "2024-01-01T00:00:00Z"
}
```

---

## Scenariusz 2: Wykonanie polecenia w języku naturalnym

### Krok 1: Przyjęcie żądania

**Input:**
- `store_id` - ID sklepu
- `command` - Tekst w języku naturalnym (np. "Pokaż mi wszystkie produkty z kategorii Elektronika")

**Akcja:**
- API Layer przyjmuje żądanie `POST /actions/execute`
- Walidacja podstawowa (store_id istnieje, command nie jest pusty)

### Krok 2: Pobranie kontekstu sklepu

**Akcja:**
- API Layer pobiera z bazy danych:
  - StoreProfile (dla informacji o sklepie)
  - StoreCapabilities (dla dostępnych akcji)

### Krok 3: Przygotowanie promptu dla LLM

**Akcja:**
- LLM Interface Module tworzy prompt zawierający:
  - Listę dostępnych akcji (z StoreCapabilities)
  - Schemat ActionRequest (JSON Schema)
  - Przykłady mapowania NL → ActionRequest
  - Tekst polecenia użytkownika

**Przykład promptu:**
```
Dostępne akcje:
- list_products: Pobierz listę produktów
- create_product: Utworz nowy produkt
- delete_product: Usuń produkt

Schemat ActionRequest:
{
  "action": "list_products" | "create_product" | "delete_product",
  "store_id": "uuid",
  "filters": { ... },  // dla list_products
  "product": { ... },  // dla create_product
  "product_id": "...", // dla delete_product
}

Polecenie użytkownika: "Pokaż mi wszystkie produkty z kategorii Elektronika"

Zwróć TYLKO JSON ActionRequest, bez dodatkowych komentarzy.
```

### Krok 4: Wywołanie LLM

**Akcja:**
- LLM Interface Module wywołuje OpenAI API (lub inny provider)
- Przekazuje prompt
- Otrzymuje odpowiedź (tekst)

### Krok 5: Parsowanie odpowiedzi LLM

**Akcja:**
- LLM Interface Module próbuje sparsować odpowiedź jako JSON
- Jeśli parsowanie się nie powiedzie → błąd walidacji
- Jeśli parsowanie się powiedzie → otrzymujemy obiekt ActionRequest (niezwalidowany)

**Przykład odpowiedzi LLM:**
```json
{
  "action": "list_products",
  "store_id": "uuid",
  "filters": {
    "category": "Elektronika"
  }
}
```

### Krok 6: Walidacja ActionRequest

**Akcja:**
- Action Executor Module waliduje ActionRequest:
  1. **Schemat** - czy wszystkie wymagane pola są obecne
  2. **Typy** - czy typy danych są poprawne
  3. **Zakresy** - czy wartości są w dozwolonych zakresach
  4. **Capabilities** - czy akcja jest możliwa dla danego sklepu
  5. **Wymagane pola produktu** - czy produkt ma wszystkie wymagane pola (dla create_product)

**Jeśli walidacja nie powiedzie się:**
- Zwróć błąd walidacji
- Zakończ proces

**Jeśli walidacja się powiedzie:**
- Przejdź do wykonania akcji

### Krok 7: Wykonanie akcji

**Akcja:** (zobacz Scenariusz 3, Krok 3+)

---

## Scenariusz 3: Wykonanie akcji przez JSON

### Krok 1: Przyjęcie żądania

**Input:**
- `store_id` - ID sklepu
- `action` - Typ akcji ("list_products", "create_product", "delete_product")
- Parametry specyficzne dla akcji

**Akcja:**
- API Layer przyjmuje żądanie `POST /actions/execute`
- Walidacja podstawowa (store_id istnieje, action jest poprawny)

### Krok 2: Walidacja ActionRequest

**Akcja:**
- Action Executor Module waliduje ActionRequest (jak w Scenariuszu 2, Krok 6)

### Krok 3: Sprawdzenie StoreCapabilities

**Akcja:**
- Action Executor Module sprawdza czy akcja jest możliwa:
  - `list_products` → `can_list_products = true`
  - `create_product` → `can_create_product = true`
  - `delete_product` → `can_delete_product = true`

**Jeśli akcja nie jest możliwa:**
- Zwróć błąd: "Action not supported by this store"
- Zakończ proces

### Krok 4: Transformacja danych (jeśli potrzeba)

**Akcja dla `create_product`:**
- Product Normalizer Module transformuje NormalizedProduct → format WooCommerce
- Używa FieldMapping do mapowania pól
- Sprawdza czy wszystkie wymagane pola są obecne

**Akcja dla `list_products` i `delete_product`:**
- Brak transformacji (używamy bezpośrednio ID lub parametrów)

### Krok 5: Wywołanie WooCommerce API

**Akcja dla `list_products`:**
- `GET {base_url}/wp-json/wc/v3/products?{filters}`
- Przekazanie parametrów z ActionRequest (search, category, status, per_page, page)

**Akcja dla `create_product`:**
- `POST {base_url}/wp-json/wc/v3/products`
- Przekazanie ztransformowanego produktu w body

**Akcja dla `delete_product`:**
- `DELETE {base_url}/wp-json/wc/v3/products/{product_id}?force={force}`

### Krok 6: Obsługa odpowiedzi WooCommerce API

**Jeśli status code = sukces (200, 201):**
- Parsuj odpowiedź JSON
- Przejdź do transformacji odpowiedzi

**Jeśli status code = błąd:**
- Parsuj błąd
- Zwróć ActionResponse z `success = false` i `error`
- Zakończ proces

### Krok 7: Transformacja odpowiedzi

**Akcja dla `list_products`:**
- Product Normalizer Module transformuje każdy produkt z WooCommerce → NormalizedProduct
- Używa FieldMapping do mapowania pól
- Tworzy listę NormalizedProduct

**Akcja dla `create_product`:**
- Product Normalizer Module transformuje utworzony produkt → NormalizedProduct
- Zapisuje `product_id` z odpowiedzi WooCommerce

**Akcja dla `delete_product`:**
- Brak transformacji (tylko potwierdzenie usunięcia)

### Krok 8: Utworzenie ActionResponse

**Akcja:**
- Action Executor Module tworzy ActionResponse:
  - `success = true`
  - `action` - typ wykonanej akcji
  - Dane specyficzne dla akcji (products, product, product_id)
  - `executed_at` - aktualny timestamp
  - `execution_time_ms` - czas wykonania (opcjonalnie)

### Krok 9: Zapis do audit log

**Akcja:**
- Utworzenie rekordu w tabeli `audit_logs`:
  - `store_id` - ID sklepu
  - `action_type` - typ akcji
  - `action_request` - JSONB (ActionRequest)
  - `action_response` - JSONB (ActionResponse)
  - `executed_at` - timestamp
  - `status` - "success" lub "error"
  - `error_message` - komunikat błędu (jeśli błąd)

### Krok 10: Zwrócenie odpowiedzi

**Output:**
- ActionResponse (JSON)

---

## Obsługa błędów

### Błędy walidacji

**Przyczyna:** ActionRequest nie przeszedł walidacji

**Akcja:**
- Zwróć ActionResponse z `success = false` i `error`
- Zapis do audit_log z `status = "error"`

### Błędy capabilities

**Przyczyna:** Akcja nie jest obsługiwana przez sklep

**Akcja:**
- Zwróć ActionResponse z `success = false` i `error.code = "ACTION_NOT_SUPPORTED"`
- Zapis do audit_log z `status = "error"`

### Błędy WooCommerce API

**Przyczyna:** Błąd komunikacji z WooCommerce API

**Akcja:**
- Zwróć ActionResponse z `success = false` i `error`
- Zapis do audit_log z `status = "error"` i `error_message`

### Błędy LLM

**Przyczyna:** LLM zwrócił nieprawidłowy format lub błąd API

**Akcja:**
- Zwróć ActionResponse z `success = false` i `error.code = "LLM_ERROR"`
- Zapis do audit_log z `status = "error"`

---

## Czas wykonania

### Store Discovery
- **Typowy czas:** 5-15 sekund
- **Zależy od:** szybkości odpowiedzi WooCommerce API, liczby testów capabilities

### Wykonanie akcji przez NL
- **Typowy czas:** 2-5 sekund (LLM) + 1-3 sekundy (akcja)
- **Zależy od:** szybkości LLM API, szybkości WooCommerce API

### Wykonanie akcji przez JSON
- **Typowy czas:** 1-3 sekundy
- **Zależy od:** szybkości WooCommerce API, rozmiaru danych

---

## Idempotencja

### Operacje idempotentne
- `list_products` - zawsze zwraca aktualny stan
- `delete_product` - można wywołać wielokrotnie (jeśli produkt już nie istnieje → błąd)

### Operacje nieidempotentne
- `create_product` - każde wywołanie tworzy nowy produkt

**Uwaga:** W ETAP 1 nie implementujemy idempotencji - każda akcja jest wykonywana niezależnie.
