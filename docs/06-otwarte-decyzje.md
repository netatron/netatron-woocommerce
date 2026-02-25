# OTWARTE DECYZJE

## Wprowadzenie

Dokument opisuje **decyzje architektoniczne i produktowe**, które zostały **celowo odłożone na ETAP 2** lub wymagają **weryfikacji** podczas implementacji ETAPU 1.

---

## Decyzje odłożone na ETAP 2

### 1. Aktualizacja produktów (update_product)

**Status:** Poza zakresem ETAPU 1

**Uzasadnienie:**
- ETAP 1 skupia się na podstawowych operacjach CRUD
- Update wymaga dodatkowej logiki (merge, partial update, konflikty)
- Wystarczające dla ETAPU 1: create + delete

**Decyzje do podjęcia w ETAP 2:**
- Czy update jest pełny (replace) czy częściowy (patch)?
- Jak obsługiwać konflikty (optimistic locking)?
- Czy update przez NL ("zmień cenę produktu X na Y") czy tylko JSON?

---

### 2. Obsługa wariantów produktów

**Status:** Poza zakresem ETAPU 1

**Uzasadnienie:**
- Warianty wymagają dodatkowej logiki (parent-child relationship)
- Normalizacja wariantów jest bardziej złożona
- Wystarczające dla ETAPU 1: podstawowe produkty

**Decyzje do podjęcia w ETAP 2:**
- Jak reprezentować warianty w NormalizedProduct?
- Czy warianty są osobnymi produktami czy częścią produktu?
- Jak obsługiwać warianty w języku naturalnym?

---

### 3. Bulk operations

**Status:** Poza zakresem ETAPU 1

**Uzasadnienie:**
- Bulk operations wymagają kolejkowania i retry logic
- Wymagają background jobs (poza zakresem ETAP 1)
- Wystarczające dla ETAPU 1: operacje pojedyncze

**Decyzje do podjęcia w ETAP 2:**
- Jakie operacje bulk są potrzebne? (create, update, delete)
- Jak obsługiwać częściowe sukcesy? (niektóre produkty się udały, niektóre nie)
- Jak raportować postęp? (progress tracking)

---

### 4. Obsługa kategorii i tagów

**Status:** Poza zakresem ETAPU 1 (tylko podstawowe pola)

**Uzasadnienie:**
- W ETAP 1 kategorie/tagi są tylko polami tekstowymi
- Brak operacji CRUD na kategoriach/tagach
- Wystarczające dla ETAPU 1: przypisanie do istniejących kategorii/tagów

**Decyzje do podjęcia w ETAP 2:**
- Czy tworzyć kategorie/tagi automatycznie jeśli nie istnieją?
- Jak obsługiwać hierarchię kategorii?
- Jak mapować kategorie/tagi między sklepami?

---

### 5. Obsługa obrazów produktów

**Status:** Poza zakresem ETAPU 1 (tylko URL)

**Uzasadnienie:**
- Upload obrazów wymaga dodatkowej logiki (storage, CDN)
- W ETAP 1 obrazy są tylko URL-ami
- Wystarczające dla ETAPU 1: przypisanie istniejących obrazów

**Decyzje do podjęcia w ETAP 2:**
- Gdzie przechowywać obrazy? (S3, Cloudinary, lokalnie)
- Czy generować obrazy przez AI? (DALL-E, Midjourney)
- Jak obsługiwać optymalizację obrazów?

---

### 6. Embeddings i Vector DB

**Status:** Poza zakresem ETAPU 1

**Uzasadnienie:**
- Embeddings wymagają dodatkowej infrastruktury (Vector DB)
- Wymagają dodatkowych kosztów (embedding API)
- Wystarczające dla ETAPU 1: wyszukiwanie tekstowe przez WooCommerce API

**Decyzje do podjęcia w ETAP 2:**
- Który model embeddings? (OpenAI, Cohere, lokalny)
- Która Vector DB? (Pinecone, Weaviate, pgvector)
- Jak często aktualizować embeddings? (real-time, batch)

---

### 7. RAG (Retrieval-Augmented Generation)

**Status:** Poza zakresem ETAPU 1

**Uzasadnienie:**
- RAG wymaga embeddings i Vector DB
- Wymaga dodatkowej logiki (retrieval, context injection)
- Wystarczające dla ETAPU 1: LLM z kontekstem StoreCapabilities

**Decyzje do podjęcia w ETAP 2:**
- Jakie dokumenty indeksować? (produkty, kategorie, zamówienia?)
- Jak często aktualizować indeks?
- Jak mierzyć jakość retrieval?

---

### 8. UI (Web Application)

**Status:** Poza zakresem ETAPU 1

**Uzasadnienie:**
- UI wymaga dodatkowej warstwy (frontend)
- Wymaga dodatkowych decyzji (framework, design)
- Wystarczające dla ETAPU 1: API tylko

**Decyzje do podjęcia w ETAP 2:**
- Który framework? (React, Vue, Svelte)
- Czy SPA czy SSR?
- Jak obsługiwać real-time updates? (WebSockets, SSE)

---

### 9. Integracje komunikatorów (Telegram, WhatsApp)

**Status:** Poza zakresem ETAPU 1

**Uzasadnienie:**
- Integracje wymagają dodatkowych API (Telegram Bot API, WhatsApp Business API)
- Wymagają dodatkowej logiki (webhooki, routing)
- Wystarczające dla ETAPU 1: API tylko

**Decyzje do podjęcia w ETAP 2:**
- Które komunikatory są priorytetowe?
- Jak obsługiwać sesje użytkowników?
- Jak obsługiwać multi-tenant w komunikatorach?

---

### 10. Billing i rozliczenia

**Status:** Poza zakresem ETAPU 1

**Uzasadnienie:**
- Billing wymaga dodatkowej logiki (subscriptions, invoices)
- Wymaga integracji z payment providers (Stripe, PayPal)
- Wystarczające dla ETAPU 1: brak rozliczeń

**Decyzje do podjęcia w ETAP 2:**
- Który payment provider? (Stripe, PayPal, inne)
- Jaki model cenowy? (per store, per request, per product)
- Jak obsługiwać trial periods?

---

### 11. User Management

**Status:** Poza zakresem ETAPU 1

**Uzasadnienie:**
- User management wymaga dodatkowej logiki (authentication, authorization)
- Wymaga dodatkowych tabel (users, roles, permissions)
- Wystarczające dla ETAPU 1: API key authentication

**Decyzje do podjęcia w ETAP 2:**
- Który authentication provider? (OAuth, JWT, session-based)
- Jak obsługiwać role? (admin, user, viewer)
- Jak obsługiwać multi-user per store?

---

### 12. Webhooki

**Status:** Poza zakresem ETAPU 1

**Uzasadnienie:**
- Webhooki wymagają dodatkowej logiki (subscriptions, delivery, retry)
- Wymagają dodatkowej infrastruktury (queue, workers)
- Wystarczające dla ETAPU 1: brak subskrypcji zdarzeń

**Decyzje do podjęcia w ETAP 2:**
- Jakie zdarzenia są priorytetowe? (product created, updated, deleted)
- Jak obsługiwać retry failed webhooks?
- Jak obsługiwać security (signatures, validation)?

---

### 13. Schedulery i zadania cykliczne

**Status:** Poza zakresem ETAPU 1

**Uzasadnienie:**
- Schedulery wymagają dodatkowej infrastruktury (Celery, cron)
- Wymagają dodatkowej logiki (job management, monitoring)
- Wystarczające dla ETAPU 1: brak zadań cyklicznych

**Decyzje do podjęcia w ETAP 2:**
- Które zadania są priorytetowe? (sync products, update prices, generate reports)
- Jak obsługiwać timezone per store?
- Jak obsługiwać failed jobs?

---

## Założenia do weryfikacji

### 1. Jakość interpretacji LLM

**Założenie:** LLM wystarczająco dobrze interpretuje polecenia NL → ActionRequest

**Weryfikacja podczas ETAPU 1:**
- Testy z różnymi poleceniami NL
- Pomiar wskaźnika błędów walidacji
- Feedback od użytkowników (jeśli dostępny)

**Jeśli założenie się nie sprawdzi:**
- Lepsze prompty z przykładami
- Fine-tuning modelu (jeśli możliwe)
- Fallback do użytkownika przy niejednoznaczności

---

### 2. Wystarczalność Store Discovery

**Założenie:** Store Discovery wykrywa wszystkie potrzebne capabilities

**Weryfikacja podczas ETAPU 1:**
- Testy z różnymi sklepami WooCommerce
- Porównanie wykrytych capabilities z rzeczywistymi
- Feedback od użytkowników (jeśli dostępny)

**Jeśli założenie się nie sprawdzi:**
- Rozszerzenie testów capabilities
- Wykrywanie dodatkowych funkcji (wtyczki, custom fields)
- Manual override capabilities (jeśli potrzebne)

---

### 3. Wystarczalność normalizacji produktów

**Założenie:** NormalizedProduct wystarcza do obsługi różnych sklepów WooCommerce

**Weryfikacja podczas ETAPU 1:**
- Testy z różnymi strukturami produktów
- Testy z różnymi wersjami WooCommerce
- Testy z różnymi wtyczkami

**Jeśli założenie się nie sprawdzi:**
- Rozszerzenie NormalizedProduct o dodatkowe pola
- Obsługa custom fields
- Obsługa niestandardowych struktur

---

### 4. Wydajność synchronicznych operacji

**Założenie:** Synchroniczne operacje są wystarczająco szybkie dla ETAPU 1

**Weryfikacja podczas ETAPU 1:**
- Pomiar czasów wykonania akcji
- Testy z różnymi rozmiarami danych
- Testy z różnymi szybkościami WooCommerce API

**Jeśli założenie się nie sprawdzi:**
- Implementacja background jobs (ETAP 2)
- Implementacja caching (ETAP 2)
- Optymalizacja requestów (ETAP 2)

---

### 5. Bezpieczeństwo logicznej separacji multi-tenant

**Założenie:** Logiczna separacja (store_id) jest wystarczająca dla ETAPU 1

**Weryfikacja podczas ETAPU 1:**
- Code review wszystkich zapytań do bazy
- Testy bezpieczeństwa (czy możliwy cross-store access)
- Audyty dostępu do danych

**Jeśli założenie się nie sprawdzi:**
- Implementacja fizycznej separacji (ETAP 2)
- Row-level security w PostgreSQL (ETAP 2)
- Compliance i audyty (ETAP 2)

---

## Decyzje techniczne do podjęcia podczas implementacji

### 1. Struktura projektu Python

**Do podjęcia:**
- Struktura folderów (modularna vs monolit)
- Organizacja testów (unit, integration, e2e)
- Dependency management (poetry, pipenv, requirements.txt)

**Rekomendacja:**
- Modularna struktura (jeden moduł = jeden folder)
- Testy w osobnych folderach (tests/)
- Poetry dla dependency management

---

### 2. Konfiguracja i environment variables

**Do podjęcia:**
- Jak zarządzać konfiguracją? (env files, config files, secrets manager)
- Jak zarządzać secrets? (API keys, DB credentials)
- Jak obsługiwać różne środowiska? (dev, staging, prod)

**Rekomendacja:**
- Environment variables dla konfiguracji
- Secrets manager dla production (AWS Secrets Manager, HashiCorp Vault)
- .env files dla development

---

### 3. Logging i monitoring

**Do podjęcia:**
- Który logging framework? (structlog, loguru, standard logging)
- Jak strukturyzować logi? (JSON, text)
- Jak monitorować system? (Prometheus, Datadog, CloudWatch)

**Rekomendacja:**
- structlog dla strukturyzowanych logów (JSON)
- Podstawowe logi w ETAP 1 (file, stdout)
- Monitoring w ETAP 2 (Prometheus + Grafana)

---

### 4. Error handling

**Do podjęcia:**
- Jak strukturyzować błędy? (custom exceptions, error codes)
- Jak obsługiwać błędy? (try-catch, error handlers)
- Jak raportować błędy? (Sentry, Rollbar, custom)

**Rekomendacja:**
- Custom exceptions dla każdego typu błędu
- Error handlers w FastAPI
- Podstawowe logowanie błędów w ETAP 1, Sentry w ETAP 2

---

### 5. Database migrations

**Do podjęcia:**
- Który migration tool? (Alembic, Django migrations, raw SQL)
- Jak zarządzać migracjami? (version control, rollback)
- Jak obsługiwać migracje w production?

**Rekomendacja:**
- Alembic dla migrations (standard w FastAPI)
- Migracje w version control
- Rollback strategy dla production

---

## Priorytetyzacja ETAPU 2

### Wysoki priorytet

1. **Update produktów** - podstawowa funkcjonalność CRUD
2. **UI (Web Application)** - konieczne dla użytkowników
3. **User Management** - konieczne dla multi-user
4. **Billing** - konieczne dla komercyjnego SaaS

### Średni priorytet

5. **Warianty produktów** - ważne dla wielu sklepów
6. **Bulk operations** - ważne dla dużych sklepów
7. **Webhooki** - ważne dla integracji
8. **Schedulery** - ważne dla automatyzacji

### Niski priorytet

9. **Embeddings i Vector DB** - nice to have
10. **RAG** - nice to have
11. **Integracje komunikatorów** - nice to have
12. **Obsługa obrazów** - nice to have (jeśli nie krytyczne)

---

## Podsumowanie

**ETAP 1** jest **celowo ograniczony** - skupiamy się na rdzeniu backendu. Wszystkie decyzje poza zakresem ETAPU 1 są **udokumentowane i odłożone** na ETAP 2.

**Kluczowa zasada:** Jeśli decyzja nie jest potrzebna w ETAP 1 → nie podejmujemy jej teraz. Skupiamy się na implementacji ETAPU 1, nie na planowaniu ETAPU 2.

**Po zakończeniu ETAPU 1:** Weryfikujemy założenia, zbieramy feedback, i planujemy ETAP 2 na podstawie rzeczywistych potrzeb.
