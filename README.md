# SEAMK-poster

SEAMKin brändin mukaiset tieteelliset posterit (esim. Maaperätieteiden päivät 2027) selaimessa muokattavina HTML-tiedostoina, joista tulostetaan painovalmis PDF.

Pohjana on [ethanweber/posterskill](https://github.com/ethanweber/posterskill), Claude Code -skill, jonka posteri on samalla visuaalinen editori: sarakkeita ja kortteja voi vetää, vaihtaa ja skaalata selaimessa, ja asettelun voi viedä takaisin Claudelle JSON-muodossa. Tämä repo lisää sen päälle SEAMK-ilmeen ja suomenkielisen työnkulun.

## Mitä tässä on

| Polku | Sisältö |
|---|---|
| `upstream/posterskill/` | posterskill git-submodulena (pohja ja editori; ei kopioitu, koska upstreamilla ei ole lisenssiä) |
| `brand/seamk-colors.css` | SEAMKin viralliset värit (brändikäsikirja 2025/03) |
| `brand/seamk-poster.css` | SEAMK-teema pohjan päälle: lila header + keltainen raita, Acumin Pro, kontrastisäännöt |
| `brand/fonts.css` | Acumin Pro `@font-face` → `fonts/` |
| `tools/new_poster.py` | luo uuden posterin `posters/<slug>/` |
| `tools/render.py` | kuvakaappaus, hukkatilan mittaus, sarakkeiden optimointi, PDF |
| `tools/qr.mjs` | QR-koodi paikallisesti (lila) |
| `.claude/skills/seamk-poster/` | Claude-skill: abstraktista luonnokseen SEAMK-säännöillä |
| `posters/` | posterit, yksi kansio per posteri |

## Käyttöönotto

```bash
git clone --recursive https://github.com/joriim/SEAMK-poster.git
cd SEAMK-poster
bash tools/setup.sh                  # submodule + React/Babel/KaTeX paikallisesti vendor/-kansioon
pip install playwright && playwright install chromium   # vain renderöintiin / PDF:ään
```

Kopioi lisäksi Acumin Pro -fontit kansioon `fonts/` (ks. [fonts/README.md](fonts/README.md)).

## Uusi posteri

```bash
python3 tools/new_poster.py nitroscope --title 'NITROSCOPE: <span className="m">N₂O</span> VIIKISSÄ JA HALTIALASSA' --url https://...
open posters/nitroscope/index.html   # muokkaa selaimessa
python3 tools/render.py nitroscope --optimize --pdf
```

Oletuskoko on A0 pysty (841 × 1189 mm). Muut: `--size A0L | A1P | A1L | B1P`.

Claude Codessa sama tapahtuu skillillä: `/seamk-poster` + abstrakti.

## Posterisarjan yhteinen alareuna

Kaikissa sarjan postereissa on sama alareuna:

1. **Lila tunnusrivi:** SEAMK —— ETELÄ-POHJANMAA —— MAAPERÄTIETEIDEN PÄIVÄT 2027
2. **Valkoinen logorivi:** SEAMK-tunnus (värillinen originaali), rahoittajien ja kumppanien logot, rahoitusteksti ja yhteystiedot

Tunnussanat ja alareunan komponentti ovat tiedostossa `brand/series.js`, joten muutos päivittyy kaikkiin postereihin. Posterikohtaiset tiedot (`SEAMK_LOGO`, `FUNDERS`, `RAHOITUS_TEKSTI`, `YHTEYS`) kirjoitetaan posterin `content.jsx`:ään.

## Posterin sisältö erillään pohjasta

Jokaisen posterin kansiossa on:

- `content.jsx` – kortit, asettelu ja alareunan tiedot
- `header.json` – otsikko, alaotsikko, kirjoittajat ja organisaatiot

`index.html` generoidaan niistä komennolla `python3 tools/new_poster.py <slug> --index N`. Kun pohjaa tai brändiä muutetaan, kaikki posterit päivittyvät ajamalla generaattorin uudelleen. Itsenäinen jaettava tiedosto syntyy komennolla `python3 tools/bundle.py <slug>`.

## Editori selaimessa

- **Preview**: näyttää posterin tulostusasussa
- **A− / A+**: koko tekstin koko
- **Pystypalkit**: sarakkeiden leveys · **vaakapalkit**: korttien korkeus
- **◆-kahva**: klikkaa kahta korttia → vaihtavat paikkaa; tai kahva + katkoviivainen pudotusalue → siirto
- **Copy Config**: kopioi asettelun JSON:ksi → liitä Claudelle, niin se tallentaa oletukseksi
- Tulostus Chromesta: marginaalit *ei mitään*, taustagrafiikka *päällä* (tai `render.py --pdf`)

## SEAMK-säännöt lyhyesti

- Päävärit lila `#542583` ja keltainen `#FFF023`; lisävärit (vihreä, pinkki, vaaleansininen) vain korttien reunaviivoissa, kaavioissa ja taulukoissa.
- Teksti vain hyväksytyillä pareilla: valkoinen lilalla, lila tai musta valkoisella, musta tai lila keltaisella. **Ei valkoista keltaisella.**
- Kortin erikoistyylit: `nosto` (keltainen pinta, musta teksti) ja `lila` (lila pinta, valkoinen teksti).
- **SEAMK-tunnus vain originaalitiedostona** SEAMKin Kuvapankista, valkoinen versio lilaan headeriin. Logoa ei piirretä eikä värjätä CSS:llä. Kunnes tiedosto on paikallaan, posterissa näkyy merkitty paikka. Ks. [logos/README.md](logos/README.md).
- Hankeposterit: rahoittajan (esim. EU / Horizon Europe) näkyvyysvaatimukset ovat SEAMKin ilmeen lisäksi pakollisia.

## Lisenssit

- Tämän repon oma koodi ja tyylit: MIT.
- posterskill: © Ethan Weber, tuodaan submodulena; ei lisenssitiedostoa, joten pohjaa ei levitetä tässä repossa.
- Acumin Pro: Adobe Fonts -lisenssi, **ei repossa**.
- SEAMK-tunnus ja brändi: SEAMK. Ohjeet: SEAMKin brändikäsikirja 2025/03, markkinointi@seamk.fi.
