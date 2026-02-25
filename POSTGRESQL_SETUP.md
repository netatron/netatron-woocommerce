# PostgreSQL Setup - Instrukcje

## Problem
PostgreSQL nie jest uruchomiony. Musisz go uruchomić przed testami.

## Rozwiązanie 1: Docker Desktop (ZALECANE)

### Krok 1: Uruchom Docker Desktop
1. Otwórz Docker Desktop z menu Start
2. Poczekaj aż Docker się uruchomi (ikona w system tray)
3. Sprawdź czy działa: `docker ps`

### Krok 2: Uruchom PostgreSQL w Docker
```powershell
# W katalogu projektu
cd "c:\Users\13527\Desktop\PROJEKTy osobiste\Netatron Bot"

# Uruchom setup
.\scripts\setup_with_docker.ps1
```

Lub ręcznie:
```powershell
docker run --name netatron-postgres `
    -e POSTGRES_USER=postgres `
    -e POSTGRES_PASSWORD=postgres `
    -e POSTGRES_DB=netatron `
    -p 5432:5432 `
    -d postgres:15
```

### Krok 3: Zaktualizuj .env
Upewnij się, że w `.env` masz:
```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/netatron
```

## Rozwiązanie 2: Zainstaluj PostgreSQL lokalnie

1. **Pobierz PostgreSQL:**
   - https://www.postgresql.org/download/windows/
   - Wybierz instalator Windows x86-64

2. **Zainstaluj:**
   - Port: 5432 (domyślny)
   - Hasło: ustaw swoje hasło dla użytkownika `postgres`
   - Lokalizacja: domyślna

3. **Uruchom serwis:**
   ```powershell
   # Jako Administrator
   net start postgresql-x64-15
   # (dostosuj wersję do swojej instalacji)
   ```

4. **Zaktualizuj .env:**
   ```
   DATABASE_URL=postgresql://postgres:twoje_haslo@localhost:5432/netatron
   ```

## Rozwiązanie 3: Użyj istniejącego PostgreSQL

Jeśli masz już PostgreSQL zainstalowany:

1. **Znajdź serwis:**
   ```powershell
   Get-Service | Where-Object {$_.DisplayName -like "*PostgreSQL*"}
   ```

2. **Uruchom serwis (jako Administrator):**
   ```powershell
   net start postgresql-x64-15
   ```

3. **Sprawdź połączenie:**
   ```powershell
   python scripts/00_check_prerequisites.py
   ```

## Po uruchomieniu PostgreSQL

1. **Uruchom setup bazy:**
   ```bash
   python scripts/01_setup_db.py
   ```

2. **Uruchom testy:**
   ```bash
   python scripts/run_all_tests.py
   ```

## Sprawdzenie statusu

```powershell
# Sprawdź czy PostgreSQL działa
Test-NetConnection -ComputerName localhost -Port 5432

# Sprawdź wszystkie wymagania
python scripts/00_check_prerequisites.py
```

## Troubleshooting

### Docker Desktop nie startuje
- Upewnij się, że masz włączoną wirtualizację w BIOS
- Sprawdź czy Hyper-V jest włączony (Windows Pro)
- Zrestartuj komputer

### Port 5432 zajęty
- Sprawdź co używa portu: `netstat -ano | findstr :5432`
- Zatrzymaj inne instancje PostgreSQL
- Lub użyj innego portu w Docker: `-p 5433:5432`

### Błąd połączenia
- Sprawdź czy PostgreSQL nasłuchuje na wszystkich interfejsach
- Sprawdź firewall - port 5432 musi być otwarty
- Sprawdź czy hasło w `.env` jest poprawne
