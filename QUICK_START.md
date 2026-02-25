# Quick Start Guide

## Problem: PostgreSQL nie jest uruchomiony

Jeśli widzisz błąd:
```
ERROR: Could not connect to PostgreSQL: connection to server at "localhost" (::1), port 5432 failed: Connection refused
```

## Rozwiązanie 1: Uruchom PostgreSQL (jeśli zainstalowany)

### Windows PowerShell (jako Administrator):
```powershell
# Sprawdź dostępne serwisy PostgreSQL
Get-Service | Where-Object {$_.DisplayName -like "*PostgreSQL*"}

# Uruchom skrypt pomocniczy
.\scripts\start_postgresql.ps1

# Lub ręcznie (dostosuj nazwę serwisu):
net start postgresql-x64-15
```

## Rozwiązanie 2: Użyj Docker (ZALECANE - najszybsze)

Jeśli masz Docker Desktop:

```powershell
# Uruchom setup z Docker
.\scripts\setup_with_docker.ps1
```

To automatycznie:
- Utworzy kontener PostgreSQL
- Skonfiguruje bazę danych `netatron`
- Uruchomi na porcie 5432

Następnie zaktualizuj `.env`:
```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/netatron
```

## Rozwiązanie 3: Zainstaluj PostgreSQL

1. Pobierz z: https://www.postgresql.org/download/windows/
2. Zainstaluj (domyślnie port 5432)
3. Ustaw hasło dla użytkownika `postgres`
4. Zaktualizuj `.env`:
   ```
   DATABASE_URL=postgresql://postgres:twoje_haslo@localhost:5432/netatron
   ```

## Po uruchomieniu PostgreSQL

1. **Uruchom backend** (jeśli nie działa):
   ```bash
   python run.py
   ```

2. **Uruchom testy**:
   ```bash
   python scripts/run_all_tests.py
   ```

## Sprawdzenie czy PostgreSQL działa

```powershell
# Test połączenia
Test-NetConnection -ComputerName localhost -Port 5432

# Lub użyj skryptu sprawdzającego
python scripts/00_check_prerequisites.py
```

## Docker - Przydatne komendy

```powershell
# Zatrzymaj kontener
docker stop netatron-postgres

# Uruchom kontener
docker start netatron-postgres

# Zobacz logi
docker logs netatron-postgres

# Usuń kontener (usuwa dane!)
docker rm -f netatron-postgres
```
