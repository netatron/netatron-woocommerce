# RYZYKA I OGRANICZENIA

## Ryzyka techniczne

### 1. Heterogeniczność sklepów WooCommerce

**Ryzyko:**
- Różne wersje WooCommerce (v2, v3, przyszłe v4)
- Różne wtyczki wpływające na API
- Różne konfiguracje serwerów (limity, timeouty)
- Różne metody autoryzacji

**Mitigacja w ETAP 1:**
- Store Discovery wykrywa wersję API i capabilities
- Normalizacja produktów do wewnętrznego formatu
- Nie zakładamy uniwersalności - testujemy każdy sklep

**Pozostaje na ETAP 2:**
- Obsługa starszych wersji WooCommerce (v2)
- Obsługa niestandardowych wtyczek
- Automatyczne wykrywanie zmian w API sklepu

---

### 2. Nieprzewidywalność odpowiedzi LLM

**Ryzyko:**
- LLM może zwrócić nieprawidłowy format JSON
- LLM może zinterpretować intencję błędnie
- LLM może zwrócić akcję, która nie jest obsługiwana

**Mitigacja w ETAP 1:**
- Ścisła walidacja ActionRequest po stronie backendu
- LLM nie wykonuje akcji - tylko interpretuje
- Błędy walidacji są zwracane użytkownikowi

**Pozostaje na ETAP 2:**
- Lepsze prompty z przykładami
- Retry logic dla błędów LLM
- Fallback do użytkownika przy niejednoznaczności

---

### 3. Rate limiting WooCommerce API

**Ryzyko:**
- Sklepy mogą mieć limity requestów na sekundę
- Store Discovery wykonuje wiele requestów
- Możliwość zablokowania przez rate limit

**Mitigacja w ETAP 1:**
- Wykrywanie rate limit podczas Store Discovery
- Zapisanie informacji o rate limit w StoreCapabilities
- Podstawowa obsługa błędów 429 (Too Many Requests)

**Pozostaje na ETAP 2:**
- Implementacja retry logic z exponential backoff
- Kolejkowanie requestów
- Monitoring rate limitów

---

### 4. Bezpieczeństwo danych

**Ryzyko:**
- Przechowywanie API keys (consumer_key, consumer_secret)
- Przechowywanie danych produktów
- Audit logs mogą zawierać wrażliwe dane

**Mitigacja w ETAP 1:**
- Szyfrowanie API keys w bazie danych
- Podstawowa autoryzacja przez API key/token
- Audit logs tylko dla działań systemowych

**Pozostaje na ETAP 2:**
- Pełne szyfrowanie danych w spoczynku
- Role-based access control (RBAC)
- Compliance (GDPR, CCPA)
- Rotacja credentials

---

### 5. Skalowalność bazy danych

**Ryzyko:**
- Wzrost liczby sklepów → wzrost danych
- Audit logs mogą rosnąć szybko
- Brak archiwizacji starych danych

**Mitigacja w ETAP 1:**
- Prosta struktura bazy danych (PostgreSQL)
- Indeksy na kluczowych polach (store_id, executed_at)
- Brak optymalizacji (ETAP 1 jest prosty)

**Pozostaje na ETAP 2:**
- Archiwizacja starych audit logs
- Partycjonowanie tabel
- Read replicas dla odczytów
- Caching (Redis)

---

## Ryzyka produktowe

### 1. Ograniczony zakres akcji w ETAP 1

**Ryzyko:**
- Tylko 3 akcje (list, create, delete)
- Brak aktualizacji produktów
- Brak obsługi wariantów, kategorii, tagów

**Mitigacja w ETAP 1:**
- Jasne określenie zakresu ETAPU 1
- Dokumentacja tego, co jest poza zakresem
- Planowanie ETAPU 2 z rozszerzeniem akcji

**Pozostaje na ETAP 2:**
- Implementacja update_product
- Obsługa wariantów produktów
- Obsługa kategorii i tagów
- Bulk operations

---

### 2. Jakość interpretacji języka naturalnego

**Ryzyko:**
- LLM może błędnie zinterpretować intencję
- Niejednoznaczne polecenia
- Brak kontekstu z poprzednich akcji

**Mitigacja w ETAP 1:**
- Ścisłe kontrakty ActionRequest
- Walidacja po stronie backendu
- Zwracanie błędów walidacji użytkownikowi

**Pozostaje na ETAP 2:**
- Kontekst z poprzednich akcji
- Potwierdzenie przed wykonaniem akcji destrukcyjnych
- Uczenie się z feedbacku użytkownika

---

### 3. Brak UI w ETAP 1

**Ryzyko:**
- Użytkownik musi używać API bezpośrednio
- Brak wizualizacji wyników
- Trudność w debugowaniu

**Mitigacja w ETAP 1:**
- Dokumentacja API
- Szczegółowe komunikaty błędów
- Audit logs dla debugowania

**Pozostaje na ETAP 2:**
- Implementacja UI (web app)
- Wizualizacja produktów
- Dashboard z historią akcji

---

## Ryzyka kosztowe

### 1. Koszty LLM API

**Ryzyko:**
- Każde polecenie NL → wywołanie LLM API
- Koszty mogą rosnąć liniowo z użyciem
- Brak kontroli nad kosztami

**Mitigacja w ETAP 1:**
- Ograniczenie użycia LLM tylko do interpretacji NL
- Brak długotrwałych tasków
- Podstawowy monitoring kosztów (logowanie)

**Pozostaje na ETAP 2:**
- Implementacja rate limiting per użytkownik
- Caching odpowiedzi LLM dla podobnych poleceń
- Budget alerts
- Alternatywne modele LLM (tańsze)

---

### 2. Koszty infrastruktury

**Ryzyko:**
- PostgreSQL może być kosztowny przy skali
- Brak optymalizacji → wyższe koszty
- Brak auto-scaling

**Mitigacja w ETAP 1:**
- Prosta infrastruktura (single instance)
- Brak optymalizacji (ETAP 1 jest prosty)
- Monitoring podstawowy

**Pozostaje na ETAP 2:**
- Optymalizacja zapytań
- Auto-scaling
- Cloud-native architecture
- Cost optimization

---

## Ryzyka skalowalnościowe

### 1. Skalowalność Store Discovery

**Ryzyko:**
- Store Discovery wykonuje wiele requestów
- Może trwać długo (5-15 sekund)
- Brak równoległości

**Mitigacja w ETAP 1:**
- Synchroniczne wykonanie
- Brak optymalizacji (ETAP 1 jest prosty)
- Timeout na requesty

**Pozostaje na ETAP 2:**
- Równoległe testowanie capabilities
- Caching wyników discovery
- Background jobs dla discovery

---

### 2. Skalowalność operacji na produktach

**Ryzyko:**
- `list_products` może zwracać tysiące produktów
- Brak paginacji po stronie backendu
- Wysokie zużycie pamięci

**Mitigacja w ETAP 1:**
- Paginacja przez WooCommerce API
- Zwracanie tylko jednej strony na raz
- Podstawowe limity (per_page)

**Pozostaje na ETAP 2:**
- Streaming dużych list produktów
- Caching często używanych produktów
- Bulk operations

---

### 3. Skalowalność multi-tenant

**Ryzyko:**
- W ETAP 1 tylko logiczna separacja (store_id)
- Brak fizycznej separacji danych
- Ryzyko wycieku danych między sklepami

**Mitigacja w ETAP 1:**
- Wszystkie zapytania filtrowane po store_id
- Walidacja store_id w każdym request
- Brak cross-store queries

**Pozostaje na ETAP 2:**
- Fizyczna separacja danych (schema per tenant)
- Row-level security w PostgreSQL
- Compliance i audyty

---

## Ograniczenia ETAPU 1

### Funkcjonalne

1. **Brak aktualizacji produktów** - tylko create/delete
2. **Brak obsługi wariantów** - tylko podstawowe produkty
3. **Brak bulk operations** - tylko operacje pojedyncze
4. **Brak obsługi kategorii/tagów** - tylko podstawowe pola
5. **Brak obsługi obrazów** - tylko podstawowe pola (URL)

### Techniczne

1. **Brak retry logic** - jeden request, jeśli fail → błąd
2. **Brak caching** - każdy request idzie do WooCommerce API
3. **Brak background jobs** - wszystko synchroniczne
4. **Brak monitoring** - tylko podstawowe logi
5. **Brak alertów** - brak powiadomień o błędach

### Produktowe

1. **Brak UI** - tylko API
2. **Brak user management** - tylko API key authentication
3. **Brak billing** - brak rozliczeń
4. **Brak webhooków** - brak subskrypcji zdarzeń
5. **Brak schedulerów** - brak zadań cyklicznych

---

## Założenia, które mogą się zmienić

### 1. OpenAI jako domyślny LLM

**Założenie:** Używamy OpenAI API jako domyślnego LLM

**Ryzyko:** Koszty, dostępność, lock-in

**Alternatywy na ETAP 2:**
- Wsparcie dla innych providerów (Anthropic, Google)
- Self-hosted LLM (Ollama, vLLM)
- Model routing (wybór najlepszego modelu)

---

### 2. PostgreSQL jako jedyna baza danych

**Założenie:** Wszystkie dane w PostgreSQL

**Ryzyko:** Skalowalność, koszty

**Alternatywy na ETAP 2:**
- Vector DB dla embeddings (jeśli RAG)
- Redis dla cache
- Time-series DB dla metryk

---

### 3. Synchroniczne operacje

**Założenie:** Wszystkie operacje są synchroniczne

**Ryzyko:** Timeouty, UX

**Alternatywy na ETAP 2:**
- Background jobs dla długotrwałych operacji
- WebSockets dla real-time updates
- Queue system (Celery, RQ)

---

### 4. Jeden sklep na instancję (logiczna separacja)

**Założenie:** Multi-tenant tylko logiczny (store_id)

**Ryzyko:** Bezpieczeństwo, compliance

**Alternatywy na ETAP 2:**
- Fizyczna separacja (schema per tenant)
- Dedicated instances dla dużych klientów
- Compliance i audyty

---

## Planowanie ryzyka

### Monitorowanie w ETAP 1

- **Logi:** Wszystkie akcje w audit_logs
- **Błędy:** Wszystkie błędy w audit_logs z error_message
- **Czasy wykonania:** execution_time_ms w ActionResponse

### Metryki do śledzenia (ETAP 2)

- Liczba requestów LLM API
- Koszty LLM API
- Czas wykonania Store Discovery
- Czas wykonania akcji
- Wskaźnik błędów walidacji LLM
- Wskaźnik błędów WooCommerce API
- Wykorzystanie bazy danych

---

## Podsumowanie

ETAP 1 jest **celowo ograniczony** - skupiamy się na rdzeniu backendu, nie na wszystkich możliwościach. Ryzyka są **znane i zaakceptowane** - dokumentujemy je, ale nie rozwiązujemy wszystkich w ETAP 1.

**Kluczowa zasada:** Jeśli ryzyko nie blokuje ETAPU 1 → zostawiamy na ETAP 2.
