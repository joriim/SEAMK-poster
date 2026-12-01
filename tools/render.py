#!/usr/bin/env python3
"""Renderöi posterin tarkistusta varten: kuvakaappaus, PDF ja hukkatila.

    python3 tools/render.py <slug> [--pdf] [--optimize]

  posters/<slug>/_check/screenshot.png   esikatselu (ei muokkaus-UI:ta)
  posters/<slug>/poster.pdf              painovalmis PDF (--pdf)
  --optimize                             hakee sarakeleveydet, joilla kuvien hukkatila on pienin
"""
import argparse
import os
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent


def poster_size(html):
    w = int(re.search(r"const POSTER_W_MM = (\d+);", html).group(1))
    h = int(re.search(r"const POSTER_H_MM = (\d+);", html).group(1))
    return w, h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--optimize", action="store_true")
    a = ap.parse_args()

    d = ROOT / "posters" / a.slug
    idx = d / "index.html"
    if not idx.exists():
        sys.exit(f"Ei löydy: {idx}")
    w, h = poster_size(idx.read_text(encoding="utf-8"))
    (d / "_check").mkdir(exist_ok=True)

    with sync_playwright() as p:
        b = p.chromium.launch()
        vw = 1800
        page = b.new_page(viewport={"width": vw, "height": int(vw * h / w)})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: m.type == "error" and errors.append(m.text))
        page.goto("file://" + os.path.abspath(idx))
        page.evaluate("localStorage.clear()")
        page.reload()
        page.wait_for_function("window.posterAPI !== undefined", timeout=20000)
        page.wait_for_timeout(1500)

        if a.optimize:
            cols = [c["id"] for c in page.evaluate("posterAPI.getConfig()")["columns"]]
            best = (page.evaluate("posterAPI.getWaste().total"), None)
            if len(cols) >= 2:
                c0 = cols[0]
                for mm in range(int(w * 0.25), int(w * 0.65), 10):
                    page.evaluate(f"posterAPI.setColumnWidth('{c0}', {mm})")
                    page.wait_for_timeout(40)
                    waste = page.evaluate("posterAPI.getWaste().total")
                    if waste < best[0]:
                        best = (waste, mm)
                if best[1]:
                    page.evaluate(f"posterAPI.setColumnWidth('{c0}', {best[1]})")
                    print(f"Paras {c0}-leveys: {best[1]} mm (hukka {best[0]} px)")

        waste = page.evaluate("posterAPI.getWaste()")
        print(f"Hukkatila yhteensä: {waste['total']} px")
        for x in waste.get("details", []):
            print(f"  {x['card']}: {x['pct']} %")

        page.evaluate("document.body.classList.add('preview'); const tb=document.querySelector('.toolbar'); if(tb) tb.style.display='none';")
        page.wait_for_timeout(300)
        page.screenshot(path=str(d / "_check/screenshot.png"))

        if a.pdf:
            page.emulate_media(media="print")
            page.pdf(path=str(d / "poster.pdf"), width=f"{w}mm", height=f"{h}mm",
                     margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
                     print_background=True)
            print(f"PDF: {d / 'poster.pdf'}")
        if errors:
            print("Selainvirheet:", *errors[:5], sep="\n  ")
        print(f"Kuva: {d / '_check/screenshot.png'}")
        b.close()


if __name__ == "__main__":
    main()
