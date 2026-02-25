# MODELE I KONTRAKTY

## Wprowadzenie

Wszystkie modele danych są definiowane za pomocą **Pydantic** w Pythonie. Poniższe opisy są konceptualne - szczegóły implementacji w kodzie.

---

## StoreProfile

**Cel:** Profil sklepu WooCommerce po procesie discovery.

### Pola

**Podstawowe informacje:**
- `base_url` (string, required) - URL sklepu (np. "https://example.com")
- `api_version` (string, nullable) - Wykryta wersja API (np. "v3", "v2")
- `api_base_path` (string, nullable) - Ścieżka bazowa API (np. "/wc/v3")
- `discovered_at` (datetime, required) - Data i czas discovery

**Informacje o API:**
- `is_wp_json_available` (boolean, required) - Czy `/wp-json` jest dostępne
- `is_wc_api_available` (boolean, required) - Czy WooCommerce API jest dostępne
- `api_endpoints` (array of strings, nullable) - Lista wykrytych endpointów
- `authentication_method` (string, required) - Metoda autoryzacji ("oauth1", "basic_auth")

**Ograniczenia:**
- `rate_limit` (integer, nullable) - Limit requestów na sekundę (jeśli wykryty)
- `max_items_per_page` (integer, nullable) - Maksymalna liczba elementów na stronę
- `supports_pagination` (boolean, required) - Czy API obsługuje paginację

**Metadane:**
- `woocommerce_version` (string, nullable) - Wersja WooCommerce (jeśli wykryta)
- `wordpress_version` (string, nullable) - Wersja WordPress (jeśli wykryta)
- `detected_plugins` (array of strings, nullable) - Wykryte wtyczki wpływające na API

**Uwagi:**
- Wszystkie pola nullable oznaczają "nie wykryto" lub "nieznane"
- Nie zgadujemy wartości - tylko to, co faktycznie wykryjemy
- Profil jest zapisywany w bazie jako JSONB

---

## StoreCapabilities

**Cel:** Formalny opis możliwości sklepu - co potrafi, czego nie potrafi.

### Struktura

**Akcje produktowe:**
- `can_list_products` (boolean, required) - Czy można pobrać listę produktów
- `can_get_product` (boolean, required) - Czy można pobrać pojedynczy produkt
- `can_create_product` (boolean, required) - Czy można utworzyć produkt
- `can_update_product` (boolean, required) - Czy można zaktualizować produkt (ETAP 1: zawsze false)
- `can_delete_product` (boolean, required) - Czy można usunąć produkt

**Ograniczenia akcji:**
- `max_product_name_length` (integer, nullable) - Maksymalna długość nazwy produktu
- `required_product_fields` (array of strings, required) - Wymagane pola przy tworzeniu
- `optional_product_fields` (array of strings, required) - Opcjonalne pola produktu
- `readonly_product_fields` (array of strings, required) - Pola tylko do odczytu

**Funkcje produktowe:**
- `supports_product_images` (boolean, required) - Czy obsługuje obrazy produktów
- `supports_product_categories` (boolean, required) - Czy obsługuje kategorie
- `supports_product_tags` (boolean, required) - Czy obsługuje tagi
- `supports_product_variations` (boolean, required) - Czy obsługuje warianty (ETAP 1: nie używamy)
- `supports_product_attributes` (boolean, required) - Czy obsługuje atrybuty

**Ograniczenia techniczne:**
- `supports_bulk_operations` (boolean, required) - Czy obsługuje operacje bulk (ETAP 1: zawsze false)
- `max_batch_size` (integer, nullable) - Maksymalny rozmiar batcha (jeśli bulk dostępne)

**Uwagi:**
- Każde pole jest **deterministyczne** - wynik testów API, nie zgadywania
- Jeśli nie możemy przetestować - ustawiamy na `false` lub `null`
- Capabilities są zapisywane raz podczas discovery, aktualizowane tylko przy ponownym discovery

---

## NormalizedProduct

**Cel:** Wewnętrzny, znormalizowany format produktu niezależny od wersji WooCommerce.

### Pola podstawowe

**Identyfikacja:**
- `id` (string, nullable) - ID produktu (z WooCommerce lub null dla nowych)
- `sku` (string, nullable) - SKU produktu
- `name` (string, required) - Nazwa produktu
- `slug` (string, nullable) - Slug URL produktu

**Opis:**
- `description` (string, nullable) - Pełny opis produktu (HTML)
- `short_description` (string, nullable) - Krótki opis produktu (tekst)

**Cena i dostępność:**
- `price` (decimal, nullable) - Cena regularna
- `sale_price` (decimal, nullable) - Cena promocyjna
- `stock_status` (string, nullable) - Status magazynu ("in_stock", "out_of_stock", "on_backorder")
- `stock_quantity` (integer, nullable) - Ilość w magazynie
- `manage_stock` (boolean, nullable) - Czy zarządzać stanem magazynu

**Kategorie i tagi:**
- `categories` (array of strings, required) - Lista nazw kategorii
- `category_ids` (array of integers, nullable) - Lista ID kategorii (jeśli dostępne)
- `tags` (array of strings, required) - Lista tagów

**Obrazy:**
- `images` (array of Image objects, required) - Lista obrazów produktu
  - `url` (string, required) - URL obrazu
  - `alt_text` (string, nullable) - Tekst alternatywny
  - `position` (integer, nullable) - Pozycja w galerii

**Status:**
- `status` (string, required) - Status produktu ("draft", "publish", "pending", "private")
- `featured` (boolean, required) - Czy produkt jest wyróżniony

**Metadane:**
- `created_at` (datetime, nullable) - Data utworzenia
- `updated_at` (datetime, nullable) - Data aktualizacji
- `raw_data` (object, nullable) - Oryginalne dane z WooCommerce (dla debugowania)

**Uwagi:**
- NormalizedProduct jest **agnostyczny** względem wersji WooCommerce
- Mapowanie WooCommerce → NormalizedProduct jest zapisywane w `field_mappings`
- Przy tworzeniu produktu - tylko pola wymagane przez StoreCapabilities

---

## ActionRequest

**Cel:** Strukturalne żądanie akcji - wynik interpretacji NL przez LLM lub bezpośrednie żądanie JSON.

### Struktura

**Nagłówek:**
- `action` (string, required) - Typ akcji: "list_products", "create_product", "delete_product"
- `store_id` (string, required) - ID sklepu (UUID)

**Parametry akcji:**

**Dla `list_products`:**
- `filters` (object, optional) - Filtry wyszukiwania
  - `search` (string, optional) - Wyszukiwanie tekstowe
  - `category` (string, optional) - Filtrowanie po kategorii
  - `status` (string, optional) - Filtrowanie po statusie
  - `per_page` (integer, optional) - Liczba wyników na stronę
  - `page` (integer, optional) - Numer strony

**Dla `create_product`:**
- `product` (NormalizedProduct, required) - Dane produktu do utworzenia

**Dla `delete_product`:**
- `product_id` (string, required) - ID produktu do usunięcia
- `force` (boolean, optional, default: false) - Czy wymusić usunięcie (permanentne)

**Metadane:**
- `request_id` (string, optional) - ID żądania (dla śledzenia)
- `source` (string, optional) - Źródło żądania ("nl", "json", "api")

**Uwagi:**
- ActionRequest jest **walidowany** przed wykonaniem
- Walidacja sprawdza: schemat, wymagane pola, zgodność z StoreCapabilities
- LLM zwraca ActionRequest - backend waliduje i wykonuje

---

## ActionResponse

**Cel:** Odpowiedź po wykonaniu akcji.

### Struktura

**Nagłówek:**
- `success` (boolean, required) - Czy akcja zakończyła się sukcesem
- `action` (string, required) - Typ wykonanej akcji
- `request_id` (string, optional) - ID żądania (z ActionRequest)

**Dane odpowiedzi:**

**Dla `list_products`:**
- `products` (array of NormalizedProduct, required) - Lista produktów
- `pagination` (object, optional) - Informacje o paginacji
  - `total` (integer) - Całkowita liczba produktów
  - `per_page` (integer) - Liczba na stronę
  - `page` (integer) - Aktualna strona
  - `total_pages` (integer) - Całkowita liczba stron

**Dla `create_product`:**
- `product` (NormalizedProduct, required) - Utworzony produkt (z ID)
- `product_id` (string, required) - ID utworzonego produktu

**Dla `delete_product`:**
- `product_id` (string, required) - ID usuniętego produktu
- `deleted` (boolean, required) - Czy produkt został usunięty

**Błędy:**
- `error` (object, optional) - Informacje o błędzie
  - `code` (string) - Kod błędu
  - `message` (string) - Komunikat błędu
  - `details` (object, optional) - Szczegóły błędu

**Metadane:**
- `executed_at` (datetime, required) - Data i czas wykonania
- `execution_time_ms` (integer, optional) - Czas wykonania w milisekundach

**Uwagi:**
- ActionResponse jest zawsze zwracany - nawet w przypadku błędu
- Błędy są strukturalne - nie tylko komunikaty tekstowe
- Każda odpowiedź jest zapisywana w audit_logs

---

## FieldMapping

**Cel:** Mapowanie pól między WooCommerce a NormalizedProduct.

### Struktura

**Identyfikacja:**
- `woocommerce_field` (string, required) - Nazwa pola w WooCommerce (np. "name", "regular_price")
- `normalized_field` (string, required) - Nazwa pola w NormalizedProduct (np. "name", "price")
- `field_type` (string, required) - Typ pola ("string", "number", "boolean", "array", "object")

**Reguły transformacji:**
- `transformation_rules` (object, optional) - Reguły transformacji
  - `type` (string) - Typ transformacji ("direct", "nested", "computed", "default")
  - `path` (string, optional) - Ścieżka do pola w WooCommerce (dla nested)
  - `default_value` (any, optional) - Wartość domyślna
  - `computation` (string, optional) - Formuła obliczeniowa (jeśli computed)

**Opcjonalność:**
- `is_required` (boolean, required) - Czy pole jest wymagane
- `is_readonly` (boolean, required) - Czy pole jest tylko do odczytu

**Uwagi:**
- FieldMapping jest tworzony podczas normalizacji produktu
- Jeden mapping na sklep (może się różnić między sklepami)
- Mapping jest używany przez Product Normalizer do transformacji

---

## Kontrakty API

### POST /stores/discover

**Request:**
```json
{
  "base_url": "https://example.com",
  "consumer_key": "ck_...",
  "consumer_secret": "cs_..."
}
```

**Response:**
```json
{
  "store_id": "uuid",
  "store_profile": { /* StoreProfile */ },
  "capabilities": { /* StoreCapabilities */ },
  "discovered_at": "2024-01-01T00:00:00Z"
}
```

### POST /actions/execute

**Request (NL):**
```json
{
  "store_id": "uuid",
  "command": "Pokaż mi wszystkie produkty z kategorii Elektronika",
  "source": "nl"
}
```

**Request (JSON):**
```json
{
  "store_id": "uuid",
  "action": "list_products",
  "filters": {
    "category": "Elektronika"
  },
  "source": "json"
}
```

**Response:**
```json
{
  "success": true,
  "action": "list_products",
  "products": [ /* array of NormalizedProduct */ ],
  "pagination": { /* pagination info */ },
  "executed_at": "2024-01-01T00:00:00Z"
}
```

### GET /stores/{store_id}/capabilities

**Response:**
```json
{
  "store_id": "uuid",
  "capabilities": { /* StoreCapabilities */ }
}
```

---

## Walidacja

### Walidacja ActionRequest

1. **Schemat** - czy wszystkie wymagane pola są obecne
2. **Typy** - czy typy danych są poprawne
3. **Zakresy** - czy wartości są w dozwolonych zakresach
4. **Capabilities** - czy akcja jest możliwa dla danego sklepu
5. **Wymagane pola produktu** - czy produkt ma wszystkie wymagane pola (dla create_product)

### Walidacja NormalizedProduct

1. **Wymagane pola** - zgodnie z StoreCapabilities
2. **Długości** - zgodnie z limitami StoreCapabilities
3. **Formaty** - czy wartości są w poprawnym formacie (np. URL, email)
4. **Relacje** - czy kategorie/tagi istnieją (opcjonalnie w ETAP 1)

---

## Zasady projektowania kontraktów

1. **Ścisłość** - każdy kontrakt ma jasno określony schemat
2. **Walidacja po stronie backendu** - nie ufamy LLM, walidujemy wszystko
3. **Determinizm** - te same dane wejściowe → te same wyniki
4. **Audytowalność** - każda akcja jest zapisywana w audit_logs
5. **Rozszerzalność** - kontrakty można rozszerzać w przyszłości (backward compatible)
