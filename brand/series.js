/* Posterisarjan yhteiset tiedot. Kaikkien sarjan posterien alareuna luetaan täältä,
   joten aiheen tai osoitteen muutos päivittyy kaikkiin viiteen kerralla.
   Posteri valitsee oman kohtansa vakiolla POSTER_INDEX (1–5). */
window.SEAMK_SERIES = {
  otsikko: 'SEAMK Maaperätieteiden päivillä',
  tapahtuma: 'Maaperätieteiden päivät 2027',
  // Sivu, jolta löytyvät kaikki sarjan posterit (PDF:t). null = ei QR-koodia.
  url: null,
  posterit: [
    { aihe: 'Pellon vesitalous oppimisympäristönä', hanke: 'VESIVARMA' },
    { aihe: 'Kasvu- ja satovaihtelu datasta', hanke: 'Datakasvukunto' },
    { aihe: 'N₂O-päästöjen mittaus pellolla', hanke: 'NitroScope' },
    { aihe: '[Aihe 4]', hanke: '[Hanke]' },
    { aihe: '[Aihe 5]', hanke: '[Hanke]' },
  ],
};
