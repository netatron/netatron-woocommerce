# WIZJA ETAPU 1

## Cel systemu

ETAP 1 buduje **rdzeń backendu** aplikacji SaaS, która w przyszłości umożliwi zarządzanie sklepami WooCommerce za pomocą języka naturalnego. W tym etapie system:

- **Odkrywa** strukturę i możliwości sklepu WooCommerce
- **Normalizuje** dane produktowe do wewnętrznego formatu
- **Wykonuje** podstawowe operacje CRUD na produktach
- **Tłumaczy** język naturalny na strukturalne akcje

## Co system robi

### 1. Store Discovery
System automatycznie wykrywa:
- Dostępność WooCommerce REST API
- Wersję API (np. `/wc/v3`)
- Dostępne endpointy i ich możliwości
- Ograniczenia i limity sklepu

### 2. Capability Mapping
System tworzy formalny profil sklepu opisujący:
- Co sklep **potrafi** (obsługiwane operacje)
- Czego sklep **nie potrafi** (brakujące funkcje)
- Ograniczenia techniczne (limity API, wersje)

### 3. Normalizacja danych
System przekształca:
- Różnorodne struktury produktów WooCommerce → jednolity wewnętrzny format
- Umożliwia to spójną obsługę różnych wersji WooCommerce i wtyczek

### 4. Podstawowe operacje
System wykonuje trzy akcje:
- **list_products** - pobieranie listy produktów
- **create_product** - tworzenie nowego produktu
- **delete_product** - usuwanie produktu

### 5. Interpretacja języka naturalnego
System tłumaczy:
- Polecenia w języku naturalnym → strukturalne `ActionRequest` (JSON)
- **Bez wykonywania akcji** - tylko interpretacja i walidacja

## Czego system NIE robi

### Poza zakresem ETAPU 1

- **Aktualizacja produktów** - tylko create/delete
- **Warianty produktów** - tylko podstawowe produkty
- **Bulk operacje** - tylko operacje pojedyncze
- **Feedy hurtowni** - brak integracji zewnętrznych
- **Embeddings / Vector DB** - brak wyszukiwania semantycznego
- **RAG** - brak retrieval-augmented generation
- **UI** - brak interfejsu użytkownika
- **Telegram / WhatsApp** - brak integracji komunikatorów
- **Długotrwałe taski** - tylko operacje synchroniczne
- **Billing** - brak rozliczeń
- **User management** - brak zarządzania użytkownikami
- **Webhooki** - brak subskrypcji zdarzeń
- **Schedulery** - brak zadań cyklicznych

## Problemy, które rozwiązuje ETAP 1

### Problem 1: Heterogeniczność sklepów WooCommerce
**Rozwiązanie:** Store Discovery + Capability Mapping
- Każdy sklep może mieć inną konfigurację
- System wykrywa różnice i adaptuje się

### Problem 2: Różnorodność struktur danych
**Rozwiązanie:** Normalizacja do wewnętrznego schematu
- Różne wersje WooCommerce, różne wtyczki
- Jeden spójny format wewnętrzny

### Problem 3: Interpretacja intencji użytkownika
**Rozwiązanie:** Warstwa LLM z ścisłymi kontraktami
- Język naturalny → strukturalne dane
- Walidacja po stronie backendu (nie LLM)

### Problem 4: Bezpieczeństwo i determinizm
**Rozwiązanie:** Zero autonomii LLM
- Każda akcja jest jawna i walidowana
- LLM nie wykonuje akcji, tylko interpretuje

## Założenia ETAPU 1

1. **Jeden sklep na instancję** - brak multi-tenant w ETAP 1 (logiczna separacja w bazie)
2. **Synchroniczne operacje** - wszystkie akcje są synchroniczne
3. **API key authentication** - prosta autoryzacja przez token
4. **OpenAI API** - wymienialne, ale domyślnie OpenAI
5. **PostgreSQL** - baza danych z logiczną separacją multi-tenant

## Granice ETAPU 1

ETAP 1 kończy się w momencie, gdy:
- System może odkryć sklep WooCommerce
- System może zmapować jego możliwości
- System może znormalizować produkt
- System może wykonać 3 podstawowe akcje
- System może zinterpretować polecenie NL → ActionRequest

**Wszystko poza tym jest ETAPEM 2 lub późniejszym.**
