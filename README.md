# Vuorovahti – kotisiivouksen työnjohtodemo

Miten siivousvuoro järjestetään, jos työntekijä jää pois? Vuorovahti-demossa toimit esihenkilönä. Näet poissaolon, vertaat sijaisten vuoroja ja viikkotunteja sekä kirjaat ratkaisun päivän suunnitelmaan.

Testaaja saa demolinkin ja demotunnukset erikseen. Kaikki henkilöt, kohteet ja yhteystiedot ovat kuvitteellisia.

## Kokeile ensin Saran poissaoloa

1. Valitse etusivulta **Käsittele Saran poissaolo**. Työnjohdon näkymä avautuu. Paina **Käsittele ilmoitus**.
2. Aino ja Tomi ovat jo ilmoittautuneet vuoroon. Molemmat ovat vapaita. Tomille kertyisi vuoron jälkeen 41 tuntia eli tunti yli 40 sopimustunnin. Voit vahvistaa kumman tahansa.
3. Valitse sijainen ja vahvista valinta. Tarkista vuorokortista, kuka tulee töihin. Päätös näkyy myös **Tapahtumat**-listassa.

## Kokeile poikkeustilannetta

Valitse **Tilanteet → Käsittele Tomin poissaolo → Käsittele ilmoitus**. Ainolla ja Saralla on päällekkäiset vuorot. Näet vapaiden siivoojien sekä asiakkaan kuvitteelliset yhteystiedot. Yhteydenotto sovitaan demossa kuvitteellisesti.

| Jos sovit sijaisesta | Jos sovit siirrosta asiakkaan kanssa |
| --- | --- |
| Paina **Merkitse selvitetyksi**, valitse **Sijainen löydetty** ja valitse vapaa työntekijä. Paina **Tallenna ratkaisu**. Vuoro jää huomisen suunnitelmaan valitulle sijaiselle. | Paina **Merkitse selvitetyksi**, valitse **Vuoro siirretty toiselle päivälle** ja paina **Tallenna ratkaisu**. Vuoro poistuu huomisen listalta ja siirto näkyy tapahtumissa. |

Voit kokeilla toista ratkaisua aloittamalla Tomin tilanteen uudelleen. **Jokainen tilannevalinta aloittaa uuden kierroksen kaikille saman demon käyttäjille.** Palvelimen uudelleenkäynnistys palauttaa esimerkkitiedot.

## Paikallinen käynnistys

### Docker Composella

Aja projektin juurihakemistossa:

```sh
docker compose up --build -d
```

[Avaa paikallinen demo](http://localhost:8080/). Paikallinen versio avautuu omalla koneella ilman tunnuksia. Sulje se komennolla `docker compose down`.

Jos Docker ilmoittaa `port is already allocated`, portti 8080 on varattu. Voit käyttää macOS:ssä tai Linuxissa esimerkiksi porttia 8081:

```sh
VUOROVAHTI_PORT=8081 docker compose up --build -d
```

[Avaa demo portissa 8081](http://localhost:8081/).

### Ilman Dockeria

Tarvitset Python 3.13:n, Node.js 24 LTS:n ja pnpm 11.25.0:n. Jos pnpm puuttuu, asenna se komennolla `npm install --global pnpm@11.25.0`. Avaa kaksi terminaalia projektin juurihakemistossa.

**1. Käynnistä Flask ensimmäisessä terminaalissa.** Windowsissa (PowerShell):

```powershell
cd backend
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m flask --app run:app run --host 127.0.0.1 --port 5000
```

macOS:ssä ja Linuxissa:

```sh
cd backend
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m flask --app run:app run --host 127.0.0.1 --port 5000
```

**2. Käynnistä käyttöliittymä toisessa terminaalissa.** Komennot ovat samat kaikissa käyttöjärjestelmissä.

```sh
cd frontend
pnpm install --frozen-lockfile
pnpm exec vite --host 127.0.0.1 --port 5173 --strictPort
```

[Avaa demo selaimessa](http://127.0.0.1:5173/). Tunnuksia ei tarvita. Molemmat palvelimet pysähtyvät painamalla kummassakin terminaalissa `Ctrl+C`.

## Toteutus ja testit

- **Käyttöliittymä** on rakennettu Reactilla ja Vitellä. Flask-API tarkistaa sijaisen saatavuuden myös vahvistushetkellä, jotta samanaikaiset valinnat eivät vahvista vuoroa kahdesti. [Käyttöliittymä](frontend/src/) · [Vuorojen käsittely](backend/app/services.py)
- **Renderissä** yksi Docker-image palvelee sekä käyttöliittymää että API:a. Tunnukset tulevat käynnistyksessä ympäristömuuttujista `DEMO_USER` ja `DEMO_PASSWORD`. Julkinen terveystarkistus on `/api/health`. **Paikallisessa Composessa** käyttöliittymä ja backend toimivat omissa konteissaan. [Render-Dockerfile](Dockerfile) · [Compose](compose.yaml)
- **Testaus** kattaa muun muassa päällekkäiset vuorot, sopimustuntien ylityksen, sijaisen vahvistuksen, vuoron siirron, virheelliset pyynnöt ja Render-version tunnistuksen. GitHub Actions ajaa backend-testit `test`-haaran muutoksille ja siihen kohdistuville pull requesteille. [Backend-testit](backend/tests/) · [GitHub Actions](.github/workflows/backend-tests.yml)

Backend-testit voi ajaa paikallisesti:

```sh
docker compose run --rm --build --no-deps backend python -m pytest -q
```
