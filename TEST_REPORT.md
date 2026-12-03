# Vuorovahdin testiraportti

3.12.2026 paikallisessa Docker Compose -ympäristössä ajettiin **30 backend-testiä. Kaikki läpäisivät.** Flask-sovelluksen ja julkaisuympäristön tunnistuksen yhteinen rivikattavuus oli **97 %** (320 suoritettavaa lausetta, joista 9 jäi kattamatta). Ajoympäristössä oli Python 3.13.18.

## Mitä testaajan kolme työnkulkua varmistavat?

| Tilanne | Tarkistettu tulos |
| --- | --- |
| Sara on poissa. Aino ja Tomi ovat ilmoittautuneet sijaisiksi. | Aino mahtuu sopimustunteihin. Tomille näytetään yhden tunnin ylitys. Vapaa hakija voidaan vahvistaa ja valinta kirjautuu tapahtumiin. |
| Tomi on poissa. Ainolla ja Saralla on päällekkäiset vuorot. | Päällekkäinen vuoro estää valinnan. Kun esihenkilö valitsee vapaan Leena Salon, vuoro näkyy katettuna ja tapahtumassa näkyy sijaisen nimi. |
| Tomin vuoro sovitaan siirrettäväksi. | Vuoro poistuu huomisen listalta. Vuorojen määrä vähenee kolmesta kahteen ja tapahtumiin kirjautuu siirto. |

Työnkulut tarkistettiin palvelulogiikan ja HTTP-rajapinnan kautta. Testit kattavat lisäksi poissaolot, uuden kierroksen aloituksen, virheelliset syötteet ja ristiriitaisten tilamuutosten hylkäämisen.

## Julkaisuimagen tarkistukset

React-käyttöliittymän tuotantobuildi onnistui. Paikallisessa `demo-3`-imagen tarkistuksessa etusivu palautti ilman tunnuksia HTTP 401:n ja oikeilla tunnuksilla HTTP 200:n. Julkinen `/api/health` palautti HTTP 200:n. Backendin testit tarkistavat myös staattisten tiedostojen ja API-reittien tunnistuksen sekä tilaa muuttavien pyyntöjen otsakevaatimuksen.

Nykyisen yläpalkin mobiiliasettelu, näppäimistökäyttö ja työnkulkujen läpikäynti selaimessa jäivät tämän testiajon ulkopuolelle. Julkisen Render-palvelun toimintaa ei testattu.

## Testiajon toistaminen

Aja projektin juurihakemistossa:

```sh
docker compose run --rm --build --no-deps backend python -m pytest -q -p no:cacheprovider --cov=app --cov=hosted --cov-report=term-missing
```

[GitHub Actions](.github/workflows/backend-tests.yml) ajaa backend-testit myös test-haaran muutoksille ja siihen kohdistuville pull requesteille.
