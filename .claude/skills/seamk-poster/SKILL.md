---
name: seamk-poster
description: Tee SEAMK-brändin mukainen tieteellinen posteri (esim. Maaperätieteiden päivät) abstraktista tai paperista. Käytä, kun pyydetään posteria, posteriluonnosta tai posterin taittoa SEAMKin nimissä.
argument-hint: <abstrakti tai sen polku, koko, kieli>
user-invocable: true
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, WebFetch
---

# SEAMK-posteri

Rakentaa posterin `posters/<slug>/index.html`, joka on samalla selaineditori (posterskill). Käyttäjän ohjeet: $ARGUMENTS

## Ennen aloitusta

1. Jos `vendor/` tai `upstream/posterskill/` puuttuu: `bash tools/setup.sh`.
2. Lue editorin mekaniikka (CARD_REGISTRY, DEFAULT_LAYOUT, posterAPI, hukkatilan minimointi):
   `upstream/posterskill/.claude/skills/make-poster/SKILL.md`. Noudata sitä, paitsi kohdissa, jotka tämä tiedosto korvaa.
3. Jos `seamk-brandi`-skill on saatavilla, lataa se. Tässä tiedostossa on posterin kannalta olennaiset säännöt.

## Mitä tämä korvaa upstreamista

| Upstream | SEAMK |
|---|---|
| Overleaf-paperi + projektisivu pakollisia | Lähde voi olla abstrakti (teksti, .docx, .pdf) |
| Kysy koko aina | Oletus A0 pysty; kysy vain, jos konferenssin ohje puuttuu eikä käyttäjä ole sanonut |
| Logot ladataan nettisivulta ja värjätään valkoisiksi CSS:llä | **Ei koskaan.** SEAMK-tunnus vain originaalina Kuvapankista; ennen sitä `{ slot: true }` |
| posterskill-QR headerissa | Ei. Projektin QR vain, jos osoite on annettu (`--url`) |
| Nunito, sininen gradientti | Acumin Pro, lila header + keltainen raita (`brand/seamk-poster.css`) |
| CDN-kirjastot | Paikallinen `vendor/` (toimii ilman verkkoa) |

## Työnkulku

1. **Sisältö abstraktista.** Pura: otsikko, kirjoittajat ja organisaatiot (yläindeksit), ydinviesti (1 virke), tausta/tavoite, aineisto ja menetelmät, tulokset (tai "mittaukset käynnissä" — älä keksi tuloksia), johtopäätökset, kirjallisuus, yhteystiedot.
   - Posteri ≠ abstrakti: lyhennä luetteloiksi, enintään ~300–400 sanaa A0:lla. 2 minuutissa ymmärrettävä.
   - Älä keksi lukuja, tuloksia tai kirjoittajia. Puuttuvat → `TÄYTÄ:` tai `[KUVA: …]`.
2. **Luo pohja:** `python3 tools/new_poster.py <slug> --index <1–5> --title '...' [--size A0P] [--url ...] [--badge ...]`
   - Posterit kuuluvat sarjaan, jonka yhteinen alareuna luetaan `brand/series.js`:stä. Päivitä aihe ja hanke sinne, älä posteriin. Posterikohtaiset `FUNDERS`, `RAHOITUS_TEKSTI` ja `YHTEYS` täytetään `index.html`:ssä (rahoitusteksti abstraktin rahoituskappaleesta).
   - Otsikko ISOIN KIRJAIMIN; yksi korostettava sana voi olla keltainen: `<span className="m">SANA</span>`.
3. **Täytä** `CARD_REGISTRY`, `DEFAULT_LAYOUT`, header (kirjoittajat, organisaatiot), `DEFAULT_LOGOS`.
   - Kortin `color`: `null` (lila reuna), `'orange'` (keltainen), `'teal'` (vihreä), `'purple'` (vaalea lila), `'red'` (pinkki). Otsikkoteksti pysyy aina lilana.
   - Erikoiskortit: lisää `className`-tyyli `nosto` (keltainen pinta) tai `lila` (lila pinta) — enintään yksi kumpaakin per posteri.
   - Kuvat kopioidaan posterin kansioon; puuttuvat kuvat `<div className="img-slot">[KUVA: kuvaus]</div>`.
   - A0 pysty: 2 saraketta (tai 3, jos paljon pieniä kuvia). Leveät kuvat leveimpään sarakkeeseen.
4. **Tarkista:** `python3 tools/render.py <slug> --optimize` → lue `posters/<slug>/_check/screenshot.png`. Korjaa ylivuodot, tyhjät alueet ja liian pienen tekstin (A0: leipäteksti ≥ ~24 pt painettuna ≈ font-scale 2,0–2,4). Toista.
5. **PDF:** `python3 tools/render.py <slug> --pdf`.
6. **Kerro käyttäjälle:** mitä jäi täytettäväksi (TÄYTÄ, kuvapaikat, logot) ja missä poikettiin brändistä (esim. Condensed-leikkaus puuttuu).

## Tarkistuslista ennen luovutusta

- [ ] vain SEAMK-värit (`brand/seamk-colors.css`); lisävärit vain tukielementeissä
- [ ] ei valkoista tekstiä keltaisella eikä lisävärien päällä
- [ ] SEAMK-tunnus originaalina tai merkitty paikka — ei piirretty, ei tekstinä tunnuksen paikalla
- [ ] rahoittajan logo ja tunnusteksti mukana hankeposterissa (esim. EU: "Funded by the European Union" + avustussopimuksen numero, jos rahoittaja vaatii)
- [ ] nimi kirjoitettu **SEAMK** (SEAMKin, SEAMKissa)
- [ ] kuvissa kuvateksti; merkitys ei ole pelkän värin varassa
- [ ] kaikki kirjoittajat ja organisaatiot abstraktin mukaisesti

## Asetteluiden palautus

Kun käyttäjä liittää editorin **Copy Config** -JSONin, päivitä `DEFAULT_LAYOUT`, `DEFAULT_CARD_HEIGHTS`, `DEFAULT_FONT_SCALE` ja `DEFAULT_LOGOS` ja tallenna sama `posters/<slug>/poster-config.json`. LocalStorage-avain on posterikohtainen (`seamkPoster:<slug>`), joten Reset lataa uudet oletukset.
