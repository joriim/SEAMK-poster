#!/usr/bin/env python3
"""Paketoi posterin yhdeksi itsenäiseksi HTML-tiedostoksi (kirjastot, tyylit, kuvat ja fontit sisällä).

    python3 tools/bundle.py <slug> [--no-fonts] [-o polku.html]

Tulos: posters/<slug>/<slug>.html — avautuu sellaisenaan selaimessa, myös sähköpostin liitteenä.
Fontit upotetaan base64:nä vain, jos ne löytyvät kansiosta fonts/. Älä julkaise fontit sisältävää
tiedostoa avoimesti (Adobe Fonts -lisenssi); --no-fonts jättää ne pois (Arial-varafontti).
"""
import argparse
import base64
import mimetypes
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    if path.suffix == ".otf":
        mime = "font/otf"
    elif path.suffix == ".woff2":
        mime = "font/woff2"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def inline_css_urls(css: str, base: Path, fonts: bool) -> str:
    def rep(m):
        ref = m.group(2)
        if ref.startswith(("data:", "http:", "https:")):
            return m.group(0)
        p = (base / ref).resolve()
        if not p.exists() or (not fonts and p.suffix in (".otf", ".ttf", ".woff", ".woff2") and "fonts" in p.parts[-2:]):
            return "url()"
        return f'url("{data_uri(p)}")'
    return re.sub(r'url\((["\']?)([^)"\']+)\1\)', rep, css)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--no-fonts", action="store_true")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()

    d = ROOT / "posters" / a.slug
    html = (d / "index.html").read_text(encoding="utf-8")
    fonts = not a.no_fonts

    def css_link(m):
        p = (d / m.group(1)).resolve()
        if p.name == "fonts.css" and not fonts:
            return ""
        css = inline_css_urls(p.read_text(encoding="utf-8"), p.parent, fonts)
        return f"<style>/* {p.name} */\n{css}\n</style>"
    html = re.sub(r'<link rel="stylesheet" href="([^"]+)">', css_link, html)

    def js_src(m):
        p = (d / m.group(2)).resolve()
        js = p.read_text(encoding="utf-8").replace("</script", "<\\/script")
        return f"<script{m.group(1)}>/* {p.name} */\n{js}\n</script>"
    html = re.sub(r'<script([^>]*?) src="([^"]+)"></script>', js_src, html)

    # Kuvat (img src="..."), myös JSX:n sisällä
    def img(m):
        ref = m.group(2)
        if ref.startswith(("data:", "http")):
            return m.group(0)
        p = (d / ref).resolve()
        return f'{m.group(1)}"{data_uri(p)}"' if p.exists() else m.group(0)
    html = re.sub(r'(src=)"([^"]+\.(?:png|jpe?g|svg|webp|gif))"', img, html)

    out = Path(a.out) if a.out else d / f"{a.slug}.html"
    out.write_text(html, encoding="utf-8")
    print(f"{out}  ({out.stat().st_size / 1e6:.1f} MB, fontit {'mukana' if fonts else 'pois'})")


if __name__ == "__main__":
    main()
