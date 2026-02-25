# ARCHITEKTURA LOGICZNA

## Przegląd systemu

System składa się z **5 głównych modułów** działających w warstwie backendowej:

```
┌─────────────────────────────────────────────────────────┐
│                    API Layer (FastAPI)                   │
└───────────────────────┬─────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
┌───────▼──────┐ ┌──────▼──────┐ ┌─────▼──────┐
│   Store      │ │   Product   │ │   Action   │
│  Discovery   │ │  Normalizer │ │  Executor  │
└───────┬──────┘ └──────┬──────┘ └─────┬──────┘
        │               │               │
        └───────────────┼───────────────┘
                        │
        ┌───────────────▼───────────────┐
        │      LLM Interface            │
        │   (NL → ActionRequest)        │
        └───────────────┬───────────────┘
                        │
        ┌───────────────▼───────────────┐
        │      Data Layer               │
        │   (PostgreSQL + Store)        │
        └───────────────────────────────┘
```

## Moduły systemu

### 1. API Layer (FastAPI)

**Odpowiedzialność:**
- Obsługa żądań HTTP
- Autoryzacja (API key / token)
- Routing do odpowiednich modułów
- Obsługa błędów i walidacja wejściowa

**Endpointy ETAPU 1:**
- `POST /stores/discover` - odkrywanie sklepu
- `POST /actions/execute` - wykonanie akcji (NL lub JSON)
- `GET /stores/{store_id}/capabilities` - pobranie możliwości sklepu
- `GET /stores/{store_id}/products` - lista produktów (przez Action Executor)

**Zależności:**
- Store Discovery Module
- Action Executor Module
- LLM Interface

**Dane wejściowe:**
- HTTP requests z API key
- JSON payloads

**Dane wyjściowe:**
- HTTP responses
- JSON responses

---

### 2. Store Discovery Module

**Odpowiedzialność:**
- Wykrywanie dostępności WooCommerce REST API
- Analiza endpointów i ich możliwości
- Tworzenie profilu sklepu (StoreProfile)
- Mapowanie możliwości (StoreCapabilities)

**Proces działania:**
1. Sprawdzenie dostępności `/wp-json`
2. Sprawdzenie dostępności `/wc/v3`
3. Pobranie informacji o API (version, endpoints)
4. Testowanie dostępnych operacji (GET, POST, DELETE)
5. Zapisanie profilu do bazy danych

**Zależności:**
- HTTP Client (httpx)
- Data Layer (zapis StoreProfile)
- WooCommerce REST API (zewnętrzne)

**Dane wejściowe:**
- Base URL sklepu
- WooCommerce API keys (consumer_key, consumer_secret)

**Dane wyjściowe:**
- StoreProfile (zapisany w bazie)
- StoreCapabilities (zapisane w bazie)

**Kluczowe decyzje:**
- Nie zgadujemy możliwości - tylko to, co wykryjemy
- Nie zakładamy, że sklep ma wszystkie funkcje
- Zapisujemy zarówno pozytywne, jak i negatywne informacje

---

### 3. Product Normalizer Module

**Odpowiedzialność:**
- Pobranie przykładowego produktu z WooCommerce
- Analiza struktury JSON produktu
- Normalizacja do wewnętrznego schematu (NormalizedProduct)
- Mapowanie pól WooCommerce → wewnętrzny format

**Proces działania:**
1. Pobranie przykładowego produktu przez WooCommerce API
2. Analiza struktury (wszystkie dostępne pola)
3. Mapowanie do NormalizedProduct
4. Zapisanie mapowania dla danego sklepu

**Zależności:**
- HTTP Client (httpx)
- WooCommerce REST API
- Data Layer (zapis mapowania)

**Dane wejściowe:**
- StoreProfile (z API credentials)
- Przykładowy produkt z WooCommerce

**Dane wyjściowe:**
- NormalizedProduct schema
- Mapowanie pól (field mapping)

**Kluczowe decyzje:**
- Jeden schemat normalizacji na sklep
- Obsługa różnych wersji WooCommerce
- Obsługa różnych wtyczek (jeśli wykryte)

---

### 4. Action Executor Module

**Odpowiedzialność:**
- Wykonanie akcji na sklepie WooCommerce
- Walidacja ActionRequest przed wykonaniem
- Transformacja NormalizedProduct ↔ WooCommerce format
- Obsługa błędów i retry logic

**Dostępne akcje ETAPU 1:**
- `list_products` - pobranie listy produktów
- `create_product` - utworzenie produktu
- `delete_product` - usunięcie produktu

**Proces działania:**
1. Otrzymanie ActionRequest (z LLM lub bezpośrednio)
2. Walidacja ActionRequest (schemat, wymagane pola)
3. Sprawdzenie StoreCapabilities (czy akcja jest możliwa)
4. Transformacja danych (jeśli potrzeba)
5. Wywołanie WooCommerce API
6. Transformacja odpowiedzi
7. Zwrócenie ActionResponse

**Zależności:**
- Store Discovery Module (capabilities)
- Product Normalizer Module (transformacje)
- HTTP Client (httpx)
- WooCommerce REST API
- Data Layer (audit log)

**Dane wejściowe:**
- ActionRequest (JSON)
- Store ID

**Dane wyjściowe:**
- ActionResponse (JSON)
- Audit log (zapisany w bazie)

**Kluczowe decyzje:**
- Każda akcja jest audytowalna
- Walidacja przed wykonaniem (nie po)
- Deterministyczne zachowanie

---

### 5. LLM Interface Module

**Odpowiedzialność:**
- Interpretacja języka naturalnego
- Mapowanie intencji → ActionRequest
- Generowanie tekstów (np. opisy produktów)
- **NIE wykonuje akcji**

**Ograniczenia (NIE DO NEGOCJACJI):**
- LLM nie ma autonomii
- LLM nie odkrywa API
- LLM nie planuje w tle
- LLM tylko tłumaczy NL → JSON

**Proces działania:**
1. Otrzymanie tekstu w języku naturalnym
2. Wywołanie LLM z promptem zawierającym:
   - Dostępne akcje (z StoreCapabilities)
   - Schemat ActionRequest
   - Przykłady mapowania
3. Parsowanie odpowiedzi LLM → ActionRequest
4. Walidacja ActionRequest (po stronie backendu)
5. Zwrócenie ActionRequest (lub błąd walidacji)

**Zależności:**
- OpenAI API (lub inny LLM provider)
- StoreCapabilities (dla kontekstu)
- Action Executor (tylko do walidacji schematu)

**Dane wejściowe:**
- Tekst w języku naturalnym
- Store ID (dla kontekstu capabilities)

**Dane wyjściowe:**
- ActionRequest (JSON)
- Błędy walidacji (jeśli LLM zwrócił nieprawidłowy format)

**Kluczowe decyzje:**
- Ścisłe kontrakty (ActionRequest schema)
- Walidacja po stronie backendu (nie LLM)
- Zero autonomii - tylko tłumaczenie

---

## Data Layer (PostgreSQL)

### Tabele ETAPU 1

**stores**
- `id` (UUID, PK)
- `base_url` (VARCHAR)
- `consumer_key` (VARCHAR, encrypted)
- `consumer_secret` (VARCHAR, encrypted)
- `discovered_at` (TIMESTAMP)
- `store_profile` (JSONB) - StoreProfile
- `capabilities` (JSONB) - StoreCapabilities

**field_mappings**
- `id` (UUID, PK)
- `store_id` (UUID, FK)
- `woocommerce_field` (VARCHAR)
- `normalized_field` (VARCHAR)
- `field_type` (VARCHAR)
- `mapping_rules` (JSONB)

**audit_logs**
- `id` (UUID, PK)
- `store_id` (UUID, FK)
- `action_type` (VARCHAR)
- `action_request` (JSONB)
- `action_response` (JSONB)
- `executed_at` (TIMESTAMP)
- `status` (VARCHAR) - success/error
- `error_message` (TEXT, nullable)

**Uwaga:** Multi-tenant logiczny - wszystkie tabele mają `store_id`, ale w ETAP 1 nie ma fizycznej separacji.

---

## Przepływ danych

### Scenariusz 1: Onboarding sklepu

```
User → API Layer
  → Store Discovery Module
    → HTTP Client → WooCommerce API
    → Data Layer (zapis StoreProfile)
  → Product Normalizer Module
    → HTTP Client → WooCommerce API (przykładowy produkt)
    → Data Layer (zapis field_mappings)
  → API Layer → User (StoreProfile + Capabilities)
```

### Scenariusz 2: Wykonanie akcji przez NL

```
User (NL) → API Layer
  → LLM Interface Module
    → OpenAI API
    → Parsowanie → ActionRequest
  → Action Executor Module
    → Walidacja ActionRequest
    → Sprawdzenie StoreCapabilities
    → Product Normalizer (transformacja)
    → HTTP Client → WooCommerce API
    → Product Normalizer (transformacja odpowiedzi)
    → Data Layer (audit log)
  → API Layer → User (ActionResponse)
```

### Scenariusz 3: Wykonanie akcji przez JSON

```
User (JSON) → API Layer
  → Action Executor Module
    → Walidacja ActionRequest
    → Sprawdzenie StoreCapabilities
    → Product Normalizer (transformacja)
    → HTTP Client → WooCommerce API
    → Product Normalizer (transformacja odpowiedzi)
    → Data Layer (audit log)
  → API Layer → User (ActionResponse)
```

---

## Zależności między modułami

```
API Layer
  ├── Store Discovery Module (niezależny)
  ├── Product Normalizer Module (zależy od Store Discovery)
  ├── Action Executor Module (zależy od Store Discovery + Product Normalizer)
  └── LLM Interface Module (zależy od Store Discovery dla capabilities)

Data Layer
  └── Używany przez wszystkie moduły (zapis/odczyt)
```

---

## Izolacja i separacja

- **Moduły są niezależne** - każdy moduł ma jasno określoną odpowiedzialność
- **Komunikacja przez interfejsy** - nie bezpośrednie zależności
- **Data Layer jako warstwa abstrakcji** - wszystkie moduły używają tej samej warstwy danych
- **Zero side effects** - każdy moduł zwraca przewidywalne wyniki
