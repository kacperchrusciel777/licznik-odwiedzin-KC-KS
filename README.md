# Licznik odwiedzin KC i KS

## Cel projektu

Zbudowaliśmy aplikację internetową, która zlicza wejścia na stronę i wyświetla aktualny wynik. Flask obsługuje stronę, a Redis przechowuje licznik. Obie usługi uruchamiamy w GitHub Codespaces za pomocą Docker Compose.

Sprawdziliśmy trwałość danych. Redis zwrócił tę samą wartość licznika przed usunięciem kontenerów i po ich ponownym utworzeniu z zachowaniem woluminu.

## Skład zespołu i podział pracy

- **KC** — aplikacja we Flasku i plik `Dockerfile`.
- **KS** — konfiguracja Docker Compose i Redisa oraz sprawdzenie trwałości danych.
- **Wspólnie** — publikacja obrazu, dokumentacja, kosztorys i pokaz działania.

## Architektura

```mermaid
flowchart TD
    U["Przeglądarka"] -->|HTTP| A
    subgraph C["GitHub Codespace"]
        A["Kontener aplikacji Flask"] -->|Zwiększenie i odczyt licznika| R["Kontener Redis"]
        R --> W[("Wolumin danych Redis")]
    end
```

## Jak uruchomić

### Uruchomienie z kodu w GitHub Codespaces

Otwórz repozytorium w GitHub Codespaces. W terminalu, w katalogu repozytorium, uruchom:

```bash
docker compose up -d --build
```

Polecenie buduje obraz aplikacji z plików repozytorium i uruchamia Flaska oraz Redisa. W zakładce **Ports** przy porcie `8000` kliknij **Open in Browser**. Odświeżenie strony zwiększa licznik o jeden.

### Uruchomienie z publicznego obrazu GHCR

Na komputerze z Dockerem możesz uruchomić gotową wersję `1.0.0` bez pobierania repozytorium. Do działania potrzebne są kontenery aplikacji i Redisa.

1. Utwórz sieć i uruchom Redisa z woluminem na dane:

   ```bash
   docker network create licznik-demo
   docker run -d --name licznik-demo-redis --network licznik-demo \
     -v licznik-demo-dane:/data \
     redis:7.4-alpine redis-server --appendonly yes
   ```

2. Sprawdź gotowość Redisa. Polecenie powinno zwrócić `PONG`:

   ```bash
   docker exec licznik-demo-redis redis-cli ping
   ```

3. Uruchom aplikację. Docker pobierze obraz z publicznego rejestru GHCR, jeśli jeszcze go nie ma na komputerze:

   ```bash
   docker run -d --name licznik-demo-app --network licznik-demo \
     -p 8081:8000 \
     -e REDIS_URL=redis://licznik-demo-redis:6379/0 \
     ghcr.io/kacperchrusciel777/licznik-odwiedzin-kc-ks:1.0.0
   ```

4. Otwórz `http://localhost:8081`. W GitHub Codespaces otwórz port `8081` w zakładce **Ports**. Ta kopia aplikacji ma własny licznik zapisany w woluminie `licznik-demo-dane`.

## Odpowiedniki u dostawców i kosztorys

| Element projektu | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Kontener aplikacji Flask | Amazon ECS na AWS Fargate | Azure Container Apps | Cloud Run |
| Baza Redis | Amazon ElastiCache | Azure Managed Redis | Memorystore for Redis |
| Rejestr obrazów | Amazon ECR | Azure Container Registry | Artifact Registry |

### Koszt uruchomienia w Google Cloud

Wybrany region to Warszawa (`europe-central2`). Przyjęto 10 000 żądań dziennie, czyli 300 000 żądań w ciągu 30 dni.

| Usługa | Założenia | Szacowany koszt za 30 dni |
|---|---|---:|
| Cloud Run | Rozliczanie za żądania, 1 vCPU, 512 MiB RAM, 100 ms na żądanie, 1 równoczesne żądanie na instancję, 0 minimalnych instancji | 1,06 USD |
| Memorystore for Redis | Standard, 1 GiB, 720 godzin pracy | 64,80 USD |
| **Razem** | **Cloud Run i Redis** | **65,86 USD** |

Kalkulator pokazał 0,88 USD dla dostępnego wariantu 250 000 żądań miesięcznie. Dla ruchu z zadania oszacowano koszt Cloud Run proporcjonalnie: `0,88 × (300 000 / 250 000) ≈ 1,06 USD`. Kwotę za Redis odczytano bezpośrednio z kalkulatora.

Szacunek obejmuje obsługę żądań przez Cloud Run i pracę Redisa. Transfer do internetu ustawiono w kalkulatorze na 0 B.

Źródło — [wycena w Google Cloud Pricing Calculator](https://cloud.google.com/products/calculator?dl=CjhDaVE1TVdFMlkySXhNeTB3TkRnd0xUUTBOamt0T0dReFl5MDNPV05tT1dZM01qSXlNRE1RQVE9PRAhGiQ2ODg2RTA3Qi0zQzZELTRDRDctQkU4OC1GNDYzRTY0MEJFMEM).

## Bezpieczeństwo

Aplikacja pobiera adres Redisa ze zmiennej środowiskowej `REDIS_URL`. Redis jest dostępny dla aplikacji w wewnętrznej sieci Dockera. W Codespaces ustaw widoczność przekierowanego portu aplikacji na **Private**. Workflow publikujący obraz korzysta z tokenu udostępnianego przez GitHub Actions na czas uruchomienia.

## Sprzątanie zasobów

### Po uruchomieniu przez Docker Compose

Aby usunąć kontenery i zachować wynik licznika w woluminie:

```bash
docker compose down
```

Aby usunąć także wolumin i wyzerować licznik przy następnym uruchomieniu:

```bash
docker compose down -v
```

### Po uruchomieniu publicznego obrazu przez `docker run`

Aby zatrzymać i usunąć kontenery oraz sieć:

```bash
docker stop licznik-demo-app licznik-demo-redis
docker rm licznik-demo-app licznik-demo-redis
docker network rm licznik-demo
```

Wynik pozostanie w woluminie `licznik-demo-dane`. Aby usunąć dane tej kopii, wykonaj `docker volume rm licznik-demo-dane`.

Jeśli pracujesz w GitHub Codespaces, na koniec wybierz **Stop codespace**.