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

## Jak uruchomić

Otwórz repozytorium w GitHub Codespaces. W terminalu, w katalogu repozytorium, uruchom:

```bash
docker compose up -d --build
```

Polecenie buduje obraz aplikacji z plików repozytorium i uruchamia Flaska oraz Redisa. W zakładce **Ports** przy porcie `8000` kliknij **Open in Browser**. Odświeżenie strony zwiększa licznik o jeden.

Gotowy obraz aplikacji w wersji `1.0.0` można pobrać z publicznego rejestru GHCR:

```bash
docker pull ghcr.io/kacperchrusciel777/licznik-odwiedzin-kc-ks:1.0.0
```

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

Źródło — [Google Cloud Pricing Calculator](https://cloud.google.com/products/calculator?dl=CjhDaVE1TVdFMlkySXhNeTB3TkRnd0xUUTBOamt0T0dReFl5MDNPV05tT1dZM01qSXlNRE1RQVE9PRAhGiQ2ODg2RTA3Qi0zQzZELTRDRDctQkU4OC1GNDYzRTY0MEJFMEM).

### Koszt uruchomienia w Google Cloud

Przyjęto region Iowa (`us-central1`), 30 dni pracy i 10 000 żądań dziennie, czyli 300 000 żądań miesięcznie.

- **Cloud Run** — rozliczanie za żądania, 1 vCPU, 512 MiB RAM, 0 minimalnych instancji i założony czas obsługi 100 ms na żądanie. Przy obsłudze jednego żądania naraz daje to około 30 000 vCPU-s i 15 000 GiB-s. Przy dostępnym bezpłatnym limicie szacowany koszt obliczeń i żądań wynosi **0 USD**.
- **Memorystore for Redis** — instancja Standard Tier z 1 GiB pamięci, działająca całodobowo. Koszt to `1 GiB × 720 h × 0,064 USD/(GiB·h) = 46,08 USD`.

**Łączny szacunek za Cloud Run i Redis wynosi 46,08 USD za 30 dni.** Transfer danych, przechowywanie obrazu i ewentualne podatki są rozliczane osobno.

Źródła — [cennik Cloud Run](https://cloud.google.com/run/pricing), [cennik Memorystore](https://cloud.google.com/memorystore/docs/redis/pricing).

## Bezpieczeństwo

Aplikacja pobiera adres Redisa ze zmiennej środowiskowej `REDIS_URL`. Redis jest dostępny dla aplikacji w wewnętrznej sieci Docker Compose. Port `8000` w Codespace ma widoczność **Private**. Workflow publikujący obraz korzysta z tokenu udostępnianego przez GitHub Actions na czas uruchomienia.

## Sprzątanie zasobów

Aby usunąć kontenery i zachować wynik licznika w woluminie:

```bash
docker compose down
```

Aby usunąć także wolumin i wyzerować licznik przy następnym uruchomieniu:

```bash
docker compose down -v
```

Po zakończeniu pracy zatrzymaj Codespace przez **Stop codespace**.