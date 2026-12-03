# Licznik odwiedzin KC i KS

## Cel projektu

Zbudujemy aplikację internetową, która zlicza wejścia na stronę i wyświetla aktualny wynik. Flask obsłuży stronę, a Redis przechowa licznik. Obie usługi uruchomimy w GitHub Codespaces za pomocą Docker Compose. Sprawdzimy, czy wynik pozostaje zapisany po usunięciu i ponownym utworzeniu kontenerów z zachowaniem woluminu.

## Skład zespołu i podział pracy

- **KC** — aplikacja we Flasku i plik `Dockerfile`.
- **KS** — konfiguracja Docker Compose i Redisa oraz sprawdzenie trwałości danych.
- **Wspólnie** — publikacja obrazu, dokumentacja, kosztorys i pokaz działania.

## Architektura

```mermaid
flowchart TD
    U["Przeglądarka"] -->|HTTP| A
    subgraph C["GitHub Codespace"]
        A["Kontener aplikacji Flask"] -->|Odczyt i zwiększenie licznika| R["Kontener Redis"]
        R --> W[("Wolumin danych Redis")]
    end
```