/* Posterisarjan yhteinen alareuna. Muutos tähän päivittyy kaikkiin sarjan postereihin.
   Rivi 1 (lila): kolme tunnussanaa — kuka, missä, missä tilaisuudessa.
   Rivi 2 (valkoinen): posterikohtaiset logot, rahoitusteksti ja yhteystiedot (propsit posterista). */
window.SEAMK_SERIES = {
  // Tunnussanat vasemmalta oikealle. { teksti, korostus } — korostus näkyy keltaisena.
  sanat: [
    { teksti: 'SEAMK', korostus: true },
    { teksti: 'Etelä-Pohjanmaa' },
    { teksti: 'Maaperätieteiden päivät', lisa: '2027' },
  ],
  // Sarjan posterit (dokumentaatiota varten; ei näy alareunassa)
  posterit: [
    { slug: 'vesivarma', aihe: 'Pellon vesitalous oppimisympäristönä', hanke: 'VESIVARMA' },
    { slug: 'datakasvukunto', aihe: 'Kasvu- ja satovaihtelu datasta', hanke: 'Datakasvukunto' },
    { slug: 'nitroscope', aihe: 'N₂O-päästöjen mittaus pellolla', hanke: 'NitroScope' },
    { slug: 'peltomappi', aihe: 'Peltomappi-sovellus maan terveyden arviointiin', hanke: 'EIP Peltomappi' },
    { slug: 'tukeva', aihe: 'Turvemaiden kestävä viljely', hanke: 'TUKEVA' },
  ],
};

/* Alareunan komponentti ilman JSX:ää, jotta se toimii kaikissa postereissa samana.
   Käyttö posterissa: <SeriesFooter logo={SEAMK_LOGO} funders={FUNDERS} rahoitus={RAHOITUS_TEKSTI} yhteys={YHTEYS} /> */
window.SeriesFooter = function SeriesFooter(props) {
  const h = React.createElement, S = window.SEAMK_SERIES;
  const logo = (l, k) => l.slot
    ? h('div', { key: k, className: 'logo-slot' }, l.alt)
    : h('img', { key: k, src: l.src, alt: l.alt });
  const sanat = [];
  S.sanat.forEach((s, i) => {
    if (i > 0) sanat.push(h('span', { key: 'v' + i, className: 'id-sep', 'aria-hidden': 'true' }));
    sanat.push(h('span', { key: 's' + i, className: 'id-word' + (s.korostus ? ' korostus' : '') },
      s.teksti, s.lisa ? h('span', { className: 'id-lisa' }, ' ' + s.lisa) : null));
  });
  const funders = props.funders || [];
  return h('footer', null,
    h('div', { className: 'identity' }, sanat),
    h('div', { className: 'footer-base' },
      h('div', { className: 'seamk-logo' }, props.logo ? logo(props.logo, 'seamk') : null),
      funders.length ? h('div', { className: 'funders' }, funders.map(logo)) : null,
      h('div', { className: 'rahoitus' }, props.rahoitus || ''),
      props.yhteys ? h('div', { className: 'yhteys' }, props.yhteys) : null));
};
