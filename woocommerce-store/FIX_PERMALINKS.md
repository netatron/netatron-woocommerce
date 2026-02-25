# Naprawa Permalinków WordPress

## Problem
WordPress REST API zwraca 404, ponieważ permalinks nie są skonfigurowane.

## Rozwiązanie (2 minuty)

### Krok 1: Zaloguj się do WordPress
Otwórz: http://localhost:8080/wp-admin

### Krok 2: Przejdź do ustawień permalinków
1. W menu po lewej: **Settings** → **Permalinks**
2. Wybierz dowolną opcję **INNĄ niż "Plain"**
   - Zalecane: **"Post name"** (`/%postname%/`)
3. Kliknij **"Save Changes"**

### Krok 3: Sprawdź czy działa
Otwórz w przeglądarce: http://localhost:8080/wp-json

Powinieneś zobaczyć JSON z informacjami o WordPress.

### Krok 4: Uruchom discovery ponownie
```bash
python scripts/02_discover_store.py
```

## Dlaczego to jest potrzebne?

WordPress REST API wymaga, aby permalinks były włączone (nie "Plain"). 
Bez tego Apache nie wie jak obsłużyć ścieżki `/wp-json/*`.

## Alternatywa (jeśli masz dostęp do kontenera)

```bash
docker exec netatron-wp wp option update permalink_structure '/%postname%/' --allow-root
docker exec netatron-wp wp rewrite flush --allow-root
```

Ale to wymaga zainstalowanego WP-CLI w kontenerze.
