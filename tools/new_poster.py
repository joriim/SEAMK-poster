#!/usr/bin/env python3
"""Luo uuden SEAMK-posterin posterskill-pohjasta.

    python3 tools/new_poster.py <slug> [--size A0P] [--title "..."] [--badge "..."] [--url https://...]

Tuottaa posters/<slug>/index.html. Pohja luetaan submodulesta upstream/posterskill
(ei kopioida repoon: upstreamilla ei ole lisenssiä), ja siihen tehdään SEAMK-muutokset:
  - CDN-kirjastot -> paikallinen vendor/ (toimii ilman verkkoa, file://)
  - Nunito/Google Fonts pois, SEAMK-teema ja Acumin Pro sisään
  - posterin koko (oletus A0 pysty)
  - localStorage-avain posterikohtaiseksi (muuten posterit sotkevat toistensa asettelut)
  - logopaikat: { slot: true, alt: '[SEAMK-tunnus]' } piirtää merkityn tyhjän paikan
  - posterskill-QR pois; projektin QR vain jos --url annetaan
  - suomenkieliset aloituskortit (Tausta, Aineisto ja menetelmät, Tulokset, Johtopäätökset, Kirjallisuus)
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "upstream/posterskill/.claude/skills/make-poster/template.html"

SIZES = {  # leveys, korkeus mm
    "A0P": (841, 1189), "A0L": (1189, 841),
    "A1P": (594, 841), "A1L": (841, 594),
    "B1P": (707, 1000),
}

STARTER = r"""const CARD_REGISTRY = {
  tausta: {
    title: 'Tausta',
    color: null,
    grow: false,
    body: (
      <>
        <div className="hl"><p>TÄYTÄ: Yhden virkkeen ydinviesti.</p></div>
        <ul>
          <li>TÄYTÄ: Miksi aihe on tärkeä</li>
          <li>TÄYTÄ: Tavoite</li>
        </ul>
      </>
    ),
  },
  menetelmat: {
    title: 'Aineisto ja menetelmät',
    color: 'teal',
    grow: true,
    body: (
      <>
        <div className="fig"><div className="fig-wrap"><div className="img-slot">[KUVA: menetelmä / koeasetelma]</div></div></div>
        <ul>
          <li>TÄYTÄ: Aineisto</li>
          <li>TÄYTÄ: Menetelmä</li>
        </ul>
      </>
    ),
  },
  tulokset: {
    title: 'Tulokset',
    color: 'purple',
    grow: true,
    body: (
      <div className="fig"><div className="fig-wrap"><div className="img-slot">[KUVA: tulokset]</div></div>
      <div className="cap"><b>Kuva 1.</b> TÄYTÄ: kuvateksti.</div></div>
    ),
  },
  johtopaatokset: {
    title: 'Johtopäätökset',
    color: 'orange',
    grow: false,
    body: (
      <ul>
        <li>TÄYTÄ: Johtopäätös 1</li>
        <li>TÄYTÄ: Johtopäätös 2</li>
      </ul>
    ),
  },
  kirjallisuus: {
    title: 'Kirjallisuus ja yhteystiedot',
    color: 'red',
    grow: false,
    body: (
      <>
        <ol><li>TÄYTÄ: Viite</li></ol>
        <div className="links"><div className="ll"><b>Yhteystiedot:</b> etunimi.sukunimi@seamk.fi</div></div>
      </>
    ),
  },
};

const DEFAULT_LAYOUT = {
  columns: [
    { id: 'col1', widthMm: null, cards: ['tausta', 'menetelmat'] },
    { id: 'col2', widthMm: null, cards: ['tulokset', 'johtopaatokset', 'kirjallisuus'] },
  ],
};
const DEFAULT_CARD_HEIGHTS = {};
const DEFAULT_FONT_SCALE = __FONT_SCALE__;

/* Headerin logot: oletuksena tyhjä — SEAMK-tunnus ja rahoittajat ovat sarjan alareunassa. */
const DEFAULT_LOGOS = [];

/* ================================================================
   SARJAN ALAREUNA (yhteinen kaikille sarjan postereille)
   Sarjan aiheet: brand/series.js. Tässä vain posterikohtaiset tiedot.
   ================================================================ */
const POSTER_INDEX = __INDEX__;   /* tämän posterin kohta sarjassa (1–5) */
const SEAMK_LOGO = { slot: true, alt: '[SEAMK-tunnus, värillinen]' };
  /* originaali Kuvapankista: { src: 'logos/seamk-varillinen.png', alt: 'SEAMK' } */
const FUNDERS = [
  /* { src: 'logos/eu-osarahoittama.png', alt: 'Euroopan unionin osarahoittama' } tai { slot: true, alt: '[EU-tunnus]' } */
];
const RAHOITUS_TEKSTI = '';      /* esim. 'Hanke on Euroopan unionin osarahoittama.' */
const YHTEYS = '';               /* esim. 'etunimi.sukunimi@seamk.fi' */

function Logo({ l }) {
  return l.slot ? <div className="logo-slot">{l.alt}</div> : <img src={l.src} alt={l.alt} />;
}
function SeriesFooter() {
  const S = window.SEAMK_SERIES;
  if (!S) return null;
  return (
    <footer>
      <div className="series">
        <div className="series-label">{S.otsikko}<small>{S.posterit.length} posteria · {S.tapahtuma}</small></div>
        {S.posterit.map((p, i) => (
          <div key={i} className={'series-item' + (i + 1 === POSTER_INDEX ? ' current' : '')}>
            <div className="nro">{i + 1}</div>
            <div className="txt"><div className="aihe">{p.aihe}</div><div className="hanke">{p.hanke}</div></div>
          </div>
        ))}
        {S.url && <div className="series-qr"><img src="../../brand/series-qr.png" alt="QR: kaikki posterit" /><span>Kaikki posterit</span></div>}
      </div>
      <div className="footer-base">
        <div className="seamk-logo"><Logo l={SEAMK_LOGO} /></div>
        {FUNDERS.length > 0 && <div className="funders">{FUNDERS.map((f, i) => <Logo key={i} l={f} />)}</div>}
        <div className="rahoitus">{RAHOITUS_TEKSTI}</div>
        {YHTEYS && <div className="yhteys">{YHTEYS}</div>}
      </div>
    </footer>
  );
}

"""


def sub1(pattern, repl, text, flags=0):
    new, n = re.subn(pattern, repl, text, count=1, flags=flags)
    if n != 1:
        sys.exit(f"Pohjan muutos epäonnistui (upstream muuttunut?): {pattern}")
    return new


def build(slug, size, title, badge, url, index):
    w, h = SIZES[size]
    t = TEMPLATE.read_text(encoding="utf-8")

    # Kirjastot paikallisiksi
    t = t.replace("https://unpkg.com/react@18/umd/", "../../vendor/")
    t = t.replace("https://unpkg.com/react-dom@18/umd/", "../../vendor/")
    t = t.replace("https://unpkg.com/@babel/standalone/", "../../vendor/")
    t = t.replace("https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/", "../../vendor/")
    t = t.replace("https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/", "../../vendor/")
    t = t.replace("<script crossorigin src=", "<script src=")  # crossorigin estää file://-latauksen
    t = re.sub(r'\s*<link href="https://fonts.googleapis.com[^>]*>', "", t)

    # Koko
    t = sub1(r"@page \{ size: \d+mm \d+mm;", f"@page {{ size: {w}mm {h}mm;", t)
    t = sub1(r"body \{ width: \d+mm; height: \d+mm;", f"body {{ width: {w}mm; height: {h}mm;", t)
    t = sub1(r"const POSTER_W_MM = \d+;", f"const POSTER_W_MM = {w};", t)
    t = sub1(r"const POSTER_H_MM = \d+;", f"const POSTER_H_MM = {h};", t)

    # SEAMK-tyylit pohjan <style>-lohkon jälkeen
    links = ('<link rel="stylesheet" href="../../brand/seamk-colors.css">\n'
             '<link rel="stylesheet" href="../../brand/fonts.css">\n'
             '<link rel="stylesheet" href="../../brand/seamk-poster.css">\n'
             '<script src="../../brand/series.js"></script>\n</head>')
    t = sub1(r"</head>", links, t)
    t = t.replace("<html lang=\"en\">", "<html lang=\"fi\">")

    # Sarjan alareuna posterin jälkeen
    t = sub1(r"(\n\s*\}\)\}\n\s*</div>\n)(\s*</>)", r"\1      <SeriesFooter />\n\2", t)

    # Aloituskortit
    font_scale = round(1.3 * 1.2 * (w * h / (841 * 594)) ** 0.5, 1)  # A0 ≈ 2.2
    t = sub1(r"const CARD_REGISTRY = \{.*?(?=/\* =+\s*\n\s*FRAMEWORK CODE)",
             STARTER.replace("__FONT_SCALE__", str(font_scale)).replace("__INDEX__", str(index)), t, flags=re.S)

    # Posterikohtainen localStorage
    t = sub1(r"const LS_KEY = 'posterConfig';", f"const LS_KEY = 'seamkPoster:{slug}';", t)

    # Logopaikka
    t = sub1(r"\{logos\.map\(\(logo, i\) => \(<img [^\n]*\)\)\}",
             "{logos.map((logo, i) => logo.slot\n"
             "              ? (<div key={i} className=\"logo-slot\" style={{height:(logo.heightMm||28)+'mm'}}>{logo.alt}</div>)\n"
             "              : (<img key={i} src={logo.src} alt={logo.alt} style={{height:(logo.heightMm||28)+'mm'}} />))}", t)

    # Header
    t = sub1(r'<h1><span className="m">METHOD_NAME:</span> PAPER_TITLE</h1>',
             f'<h1>{title}</h1>', t)
    t = sub1(r"FILL_IN_AUTHORS", "Etunimi Sukunimi<sup>1</sup>, Etunimi Sukunimi<sup>2</sup>", t)
    t = sub1(r"FILL_IN_AFFILIATIONS",
             "<sup>1</sup>Seinäjoen ammattikorkeakoulu SEAMK &nbsp; <sup>2</sup>Organisaatio", t)
    t = sub1(r'<div className="badge">CONF 2026</div>', f'<div className="badge">{badge}</div>', t)
    t = sub1(r'\s*<div className="qr"><img src="qr-posterskill.png"[^\n]*', "", t)
    if url:
        t = sub1(r'<div className="ql">Project page</div>', '<div className="ql">Lisätietoa</div>', t)
    else:
        t = sub1(r'\s*<div className="qr"><img src="qr.png"[^\n]*', "", t)

    out = ROOT / "posters" / slug
    (out / "logos").mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(t, encoding="utf-8")
    if url:
        subprocess.run(["node", str(ROOT / "tools/qr.mjs"), url, str(out / "qr.png")], check=True)
    print(f"Luotu {out / 'index.html'}  ({size} {w}×{h} mm, font-scale {font_scale})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--size", default="A0P", choices=SIZES)
    ap.add_argument("--title", default="POSTERIN OTSIKKO")
    ap.add_argument("--badge", default="Maaperätieteiden päivät 2027")
    ap.add_argument("--url", default=None, help="QR-koodin osoite (valinnainen)")
    ap.add_argument("--index", type=int, default=1, help="posterin kohta sarjassa (brand/series.js), 1–5")
    ap.add_argument("--force", action="store_true", help="korvaa olemassa olevan index.html")
    a = ap.parse_args()
    if not TEMPLATE.exists():
        sys.exit("Pohjaa ei löydy. Aja ensin: bash tools/setup.sh")
    if (ROOT / "posters" / a.slug / "index.html").exists() and not a.force:
        sys.exit(f"posters/{a.slug}/index.html on jo olemassa (käytä --force)")
    build(a.slug, a.size, a.title, a.badge, a.url, a.index)
