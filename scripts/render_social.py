"""Render the static Open Graph layouts in Chromium. Playwright is optional for the site."""
from html import escape
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "social"
SIZE = {"width": 1200, "height": 630}

# Short headlines are intentional. The HTML metadata supplies the fuller title.
# Each tuple gives the first line, italic line and subject in English and Italian.
COPY = {
    "index": (("Turning data", "into decisions.", "Operations & analytics · Milan"),
              ("Dai dati", "alle decisioni.", "Processi e dati · Milano")),
    "projects": (("Selected", "projects", "Data · Software · Research"),
                 ("Progetti", "scelti", "Dati · Software · Ricerca")),
    "cv": (("Experience", "& education", "CV · Operations & analytics"),
           ("Esperienza", "e formazione", "CV · Pianificazione e dati")),
    "lab": (("Interactive", "Lab", "Four live experiments"),
            ("Laboratorio", "interattivo", "Quattro esperimenti")),
    "notes": (("Behind the", "numbers", "Field notes · Data & operations"),
              ("Dietro i", "numeri", "Appunti · Dati e processi")),
    "teaching": (("Mathematics", "resources", "Teaching · Notes & exercises"),
                 ("Materiali di", "matematica", "Didattica · Appunti ed esercizi")),
    "contact": (("Let’s start a", "conversation.", "Contact · Milan, Italy"),
                ("Restiamo in", "contatto.", "Contatti · Milano, Italia")),
    "project-the-first": (("Store planning", "with Power BI", "01 · The First · Gruppo Galli"),
                          ("Il retail", "in Power BI", "01 · The First · Gruppo Galli")),
    "project-parquet-info": (("Parquet", "inspector", "02 · Data tooling · Python"),
                             ("Esplorare", "file Parquet", "02 · Strumenti per i dati · Python")),
    "project-epidemic-lab": (("Epidemic", "Lab", "03 · Mathematical modelling"),
                             ("Epidemic", "Lab", "03 · Modelli matematici")),
    "project-myshelfie": (("MyShelfie", "in Java", "04 · Distributed systems"),
                          ("MyShelfie", "in Java", "04 · Sistemi distribuiti")),
    "project-bending-spoons-equity-research": (
        ("Bending", "Spoons", "05 · Equity research · Valuation"),
        ("Bending", "Spoons", "05 · Ricerca azionaria · Valutazione")),
    "project-portfolio-optimizer": (("Portfolio", "Optimizer", "06 · Python · Risk analysis"),
                                    ("Portfolio", "Optimizer", "06 · Python · Analisi del rischio")),
    "project-frog-and-toad": (("Frog and Toad", "in Italian", "07 · Translation · AI"),
                              ("Rana e Rospo", "in italiano", "07 · Traduzione · IA")),
}

STYLE = """
* { animation: none !important; transition: none !important; }
body { display: grid; width: 1200px; height: 630px; padding: 46px 64px 42px;
  grid-template: auto 1fr auto / 626px 1fr; gap: 0 22px; background: var(--paper); }
header, footer { grid-column: 1 / -1; display: flex; align-items: center; gap: 20px; }
header { padding-bottom: 22px; border-bottom: 2px solid; font: 690 32px var(--display); }
header .logo { width: 61px; height: 32px; }
header small { margin-left: auto; font: 550 22px var(--mono); }
main { align-self: center; }
p { margin: 0 0 25px; color: var(--accent); font: 600 21px/1.35 var(--mono); }
h1 { margin: 0; font: 650 104px/1 var(--display); letter-spacing: -.04em; }
h1 span, h1 em { display: block; width: max-content; white-space: nowrap; }
h1 em { margin-top: 6px; padding-inline: 5px 16px; font-size: 1.09em;
  background: linear-gradient(transparent 62%, var(--c3) 62% 89%, transparent 89%); }
figure { margin: 0; display: grid; place-items: center; }
figure .av__svg { width: 345px; height: 406px; max-height: none; }
.av__notes { display: none; }
footer { border-top: 2px solid; padding-top: 20px; font: 500 21px var(--mono); }
footer i { height: 18px; width: 18px; background: var(--c3); border: 2px solid; border-radius: 50%; }
footer b { color: var(--accent); font-size: 32px; line-height: 1; margin-left: auto; }
"""


def fragment(home, name):
    return re.search(fr'<svg class="{name}".*?</svg>', home, re.S)[0]


def render():
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as temp, sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport=SIZE, reduced_motion="reduce", color_scheme="light")
        template = Path(temp) / "card.html"
        for i, lang in enumerate(("en", "it")):
            home = (ROOT / ("it.html" if i else "index.html")).read_text(encoding="utf-8")
            logo, portrait = fragment(home, "logo"), fragment(home, "av__svg")
            for key, texts in COPY.items():
                stem = "it" if i and key == "index" else ("it-" if i else "") + key
                line, accent, topic = map(escape, texts[i])
                template.write_text(f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8">
<base href="{ROOT.as_uri()}/">
<link rel="stylesheet" href="main.css"><link rel="stylesheet" href="home.css">
<style>{STYLE}</style></head>
<body>
  <header>{logo} Luca Pedersoli <small>{lang.upper()}</small></header>
  <main><p>{topic}</p><h1><span>{line}</span><em>{accent}</em></h1></main>
  <figure>{portrait}</figure>
  <footer><i></i> kessal001.github.io/website <b>↗</b></footer>
</body></html>""", encoding="utf-8")
                page.goto(template.as_uri())
                ok = page.evaluate("""async () => {
                  await document.fonts.ready;
                  const title = document.querySelector("h1");
                  while (title.scrollWidth > title.clientWidth && parseFloat(getComputedStyle(title).fontSize) > 76) {
                    title.style.fontSize = (parseFloat(getComputedStyle(title).fontSize) - 1) + 'px';
                  }
                  return title.scrollWidth <= title.clientWidth
                    && document.body.scrollHeight === 630 && document.body.scrollWidth === 1200
                    && [...document.fonts].every(font => font.status !== "error");
                }""")
                if not ok:
                    raise RuntimeError(f"Check type and layout for {stem}")
                page.screenshot(path=OUT / f"{stem}.png", animations="disabled")
        browser.close()
    print(f"Rendered {len(COPY) * 2} social cards.")


if __name__ == "__main__":
    render()
