# Mitä backend-testit tarkistavat?

## Sijaisen valinta

- Kun poissaolo kirjataan, vuoro vapautuu ja alkuperäisen työntekijän nimi säilyy vuoron tiedoissa. Testit tarkistavat, että samaan vuoroon voi kirjata poissaolon vain kerran.
- Sijaiseksi voi vahvistaa vuoroon ilmoittautuneen työntekijän, joka on käytettävissä. Testeissä kokeillaan myös hakemuksen puuttumista, työntekijän poissaoloa ja päällekkäistä vuoroa.
- Viikkotuntien laskennassa huomioidaan tehdyt tunnit, muut suunnitellut vuorot ja tarjottu vuoro. Testit tarkistavat täsmälleen 40 tunnin rajan ja yhden minuutin ylityksen. Ylityksen määrä ilmoitetaan, ja sijaisen voi silti vahvistaa.

[Sijaisen valinnan testit](backend/tests/test_services.py)

## Poissaolon käsittely rajapinnan kautta

- **Saran poissaolo.** Testi aloittaa tilanteen ja tarkistaa, että hakijoina ovat Aino ja Tomi. Ainon tunnit mahtuvat sopimukseen, Tomille kertyy tunnin ylitys. Erillinen testi kirjaa poissaolon, valitsee palautetun hakijan ja tarkistaa, että vuorolla on vahvistettu sijainen.
- **Tomin poissaolo.** Ainolla ja Saralla on päällekkäiset vuorot. Testit tarkistavat, että kahdella vapaalla siivoojalla on yhteystiedot ja että Leenan vahvistaminen kirjaa hänen nimensä vuoroon ja tapahtumiin.
- **Vuoron siirto.** Kun vuoro siirretään toiselle päivälle, se poistuu huomisen listalta, vuorojen määrä vähenee ja siirto näkyy tapahtumissa. Sama vuoro voidaan ratkaista vain kerran.
- Testit tarkistavat myös terveystarkistuksen vastauksen, kolmen vuoron alkutilan, tilanteen aloittamisen uudelleen ja demon nollauksen. Kun sijaista ei löydy, asian voi siirtää esihenkilölle yhdessä lyhyen huomion kanssa.
- Virhetilanteissa testit tarkistavat vastauksen virhekoodin. Esimerkkejä ovat vääränmuotoinen JSON, puuttuva sijainen, tuntematon vuoro, yli 240 merkin huomio ja liian suuri pyyntö.

[Rajapinnan testit](backend/tests/test_api.py)

## Julkaisuversion tunnussuoja

- Testit tarkistavat, että puuttuva salasana estää käynnistyksen. Etusivu, staattisen tiedoston osoite ja vuorojen yhteenveto vaativat tunnukset. Terveystarkistus toimii ilman kirjautumista.
- Jokaiselta tilaa muuttavalta POST-reitiltä tarkistetaan kaksi tapausta. Ilman tunnuksia palvelin vastaa koodilla 401. Oikeilla tunnuksilla mutta ilman vaadittua X-Demo-Request-otsaketta vastaus on 403. Nollaus onnistuu, kun molemmat ovat mukana.
- Vieraalta verkkosivustolta tulevan selaimen esitarkistuspyynnön vastauksessa ei anneta lupaa kutsua nollausreittiä.

[Tunnussuojan ja syötteiden testit](backend/tests/test_hosted.py)
