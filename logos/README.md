# Logot

Logotiedostoja ei piirretä eikä muokata. Hae originaalit:

- **SEAMK-tunnus:** SEAMKin Kuvapankki (SharePoint: SeAMK-Staff → Kuvapankki). Posterin lilaan headeriin tarvitaan **valkoinen** versio (PNG tai SVG). Värillinen versio käy vain valkoiselle pohjalle.
- **Rahoittajat ja kumppanit** (EU / Horizon Europe, Helsingin yliopisto, INAR, Biomitta …): kunkin organisaation omasta brändiohjeesta. EU-tunnuksen tekstiin ja kokoon on omat sääntönsä.

Kopioi tiedosto posterin kansioon `posters/<slug>/logos/` ja vaihda `DEFAULT_LOGOS` (`index.html`):

```js
const DEFAULT_LOGOS = [
  { src: 'logos/seamk-valkoinen.png', alt: 'SEAMK', heightMm: 30 },
];
```

Värilliset rahoittajalogot sijoitetaan valkoiseen korttiin, ei lilaan headeriin. Suoja-alue on logon E-kirjaimen korkeus joka suuntaan.

Kirjasto-/organisaatiologot voi tallentaa myös tähän kansioon yhteiskäyttöön, jos niiden lisenssi sallii julkisen jakamisen.
