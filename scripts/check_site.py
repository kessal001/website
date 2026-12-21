"""Dependency-free structural checks for the static portfolio."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import BadZipFile, ZipFile
import json
import re
import struct
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
HTML_FILES = sorted(ROOT.glob("*.html"))
errors: list[str] = []
BASE = "https://kessal001.github.io/website/"
canonicals = []
titles = []
descriptions = []
downloads: set[Path] = set()
fragments: list[tuple[str, Path, str]] = []
ids_by_file: dict[Path, set[str]] = {}
case_numbers: dict[str, str] = {}
pagination: dict[str, list[str]] = {}
project_index: list[str] = []
cards: set[Path] = set()


def check_document(path: Path) -> None:
    """Flag broken downloads even when a server would return HTTP 200."""
    try:
        if not path.stat().st_size:
            raise ValueError("empty file")
        if path.suffix.lower() == ".docx":
            with ZipFile(path) as archive:
                damaged = archive.testzip()
                if damaged:
                    raise ValueError(f"bad CRC in {damaged}")
                document = ET.fromstring(archive.read("word/document.xml"))
                body = document.find("{*}body")
                if body is None or not (
                    any((node.text or "").strip() for node in body.iterfind(".//{*}t"))
                    or body.find(".//{*}drawing") is not None
                ):
                    raise ValueError("missing document content")
        elif path.suffix.lower() == ".pdf":
            data = path.read_bytes()
            trailer = re.search(rb"startxref\s+(\d+)\s+%%EOF\s*\Z", data)
            if not data.startswith(b"%PDF-") or not trailer:
                raise ValueError("missing PDF header or trailer")
            offset = int(trailer[1])
            if not re.match(rb"(?:xref\b|\d+\s+\d+\s+obj\b)", data[offset:]):
                raise ValueError("invalid cross-reference offset")
            if not re.search(rb"/Type\s*/(?:Page|ObjStm)\b", data):
                raise ValueError("missing PDF pages or object streams")
    except (OSError, ValueError, BadZipFile, KeyError, ET.ParseError, RuntimeError) as error:
        errors.append(f"{path.relative_to(ROOT)}: invalid download ({error})")


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: list[str] = []
        self.hrefs: list[str] = []
        self.assets: list[str] = []
        self.h1 = 0
        self.lang = False
        self.description = False
        self.canonical = False
        self.in_pagination = False
        self.adjacent: list[str] = []
    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "html" and data.get("lang"): self.lang = True
        if tag == "h1": self.h1 += 1
        if data.get("id"): self.ids.append(data["id"])
        if tag == "nav":
            self.in_pagination = "project-pagination" in data.get("class", "").split()
        if tag == "a" and data.get("href"):
            self.hrefs.append(data["href"])
            if self.in_pagination:
                self.adjacent.append(data["href"])
            if data.get("target") == "_blank" and "noopener" not in data.get("rel", "").split():
                errors.append(f"{current}: target=_blank link lacks rel=noopener: {data['href']}")
        if tag in {"img", "script"} and data.get("src"): self.assets.append(data["src"])
        if tag == "link" and data.get("href") and data.get("rel") in {"stylesheet", "icon", "apple-touch-icon", "manifest", "preload"}: self.assets.append(data["href"])
        if tag == "meta" and data.get("name") == "description" and data.get("content"): self.description = True
        if tag == "link" and data.get("rel") == "canonical" and data.get("href"): self.canonical = True
    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_pagination = False

for page in HTML_FILES:
    current = page.name
    parser = PageParser()
    source = page.read_text(encoding="utf-8")
    parser.feed(source)
    ids_by_file[page] = set(parser.ids)
    if current == "projects.html":
        project_index = [href for href in parser.hrefs if href.startswith("project-")]
        labels = re.findall(r'class="case-number">\s*(\d+)\s*<', source)
        if labels != [f"{i:02}" for i in range(1, len(project_index) + 1)]:
            errors.append("projects.html: case numbers must be consecutive")
    elif current.startswith("project-"):
        number = re.search(r'class="section-index"[^>]*>\s*(\d+)\s*<', source)
        case_numbers[current] = number[1] if number else ""
        pagination[current] = parser.adjacent
    title = re.findall(r"<title>(.*?)</title>", source, re.S)
    if len(title) != 1 or not title[0].strip(): errors.append(f"{current}: expected one nonempty title")
    else: titles.append(title[0])
    descriptions.extend(re.findall(r'<meta name="description" content="([^"]+)"', source))
    if current != "404.html":
        is_it = current == "it.html" or current.startswith("it-")
        lang = "it" if is_it else "en"
        english = "index.html" if current == "it.html" else current.removeprefix("it-")
        italian = "it.html" if english == "index.html" else "it-" + english
        url_en = BASE if english == "index.html" else BASE + english
        alternate = english if is_it else italian
        if f'<html lang="{lang}">' not in source:
            errors.append(f"{current}: incorrect document language")
        peer = "./" if alternate == "index.html" else alternate
        if f'class="language-switch" href="{peer}"' not in source or not (ROOT / alternate).is_file():
            errors.append(f"{current}: missing language switch to {peer}")
        for code, href in (("en", url_en), ("it", BASE + italian), ("x-default", url_en)):
            if source.count(f'rel="alternate" hreflang="{code}" href="{href}"') != 1:
                errors.append(f"{current}: incorrect {code} alternate")
        if 'class="theme-switch"' not in source:
            errors.append(f"{current}: missing theme control")
        if is_it and english.startswith("project"):
            en_parser = PageParser()
            en_parser.feed((ROOT / english).read_text(encoding="utf-8"))
            if english == "projects.html":
                expected_links = ["it-" + href for href in en_parser.hrefs if href.startswith("project-")]
                actual_links = [href for href in parser.hrefs if href.startswith("it-project-")]
            else:
                expected_links = ["it-" + href for href in en_parser.adjacent]
                actual_links = parser.adjacent
            if expected_links != actual_links:
                errors.append(f"{current}: project sequence differs from the English version")
            for label in ("case-number", "section-index"):
                pattern = rf'class="{label}"[^>]*>\s*(\d+)\s*<'
                if re.findall(pattern, source) != re.findall(pattern, (ROOT / english).read_text(encoding="utf-8")):
                    errors.append(f"{current}: inconsistent {label}")
        for href in parser.hrefs:
            local = urlsplit(href).path
            if urlsplit(href).scheme or local in ("", peer) or not (local.endswith(".html") or local == "./"):
                continue
            if is_it != (local == "it.html" or local.startswith("it-")):
                errors.append(f"{current}: unexpected language change at {href}")
        card = Path("assets/social") / (page.stem + ".png")
        image_url = BASE + card.as_posix()
        if (f'property="og:image" content="{image_url}"' not in source
                or f'name="twitter:image" content="{image_url}"' not in source):
            errors.append(f"{current}: incorrect social image")
        try:
            with (ROOT / card).open("rb") as file:
                header = file.read(24)
            if (not header.startswith(b"\x89PNG\r\n\x1a\n") or len(header) != 24
                    or struct.unpack(">II", header[16:]) != (1200, 630)):
                errors.append(f"{card}: expected a 1200 x 630 PNG")
            cards.add(card)
        except OSError as error:
            errors.append(f"{current}: missing social image ({error})")
        demos = re.findall(r'<form [^>]*data-demo="(\w+)"', source)
        required_demos = {
            "lab.html": ["sales", "schema", "risk", "series"],
            "project-the-first.html": ["sales"],
            "project-parquet-info.html": ["schema"],
            "project-portfolio-optimizer.html": ["risk"],
            "teaching.html": ["series"],
        }
        if demos != required_demos.get(english, []):
            errors.append(f"{current}: missing or unexpected experiments")
        if demos and ('src="lab.js?' not in source or source.count('class="demo-fallback"') != len(demos)):
            errors.append(f"{current}: check experiment scripts and static alternatives")
        expected = BASE + ("" if current == "index.html" else current)
        canonical = re.findall(r'<link rel="canonical" href="([^"]+)"', source)
        if canonical != [expected]: errors.append(f"{current}: canonical does not match public URL")
        canonicals.extend(canonical)
        if re.search(r'name="robots"[^>]*content="[^"]*noindex', source): errors.append(f"{current}: unexpected noindex")
        if f'property="og:url" content="{expected}"' not in source: errors.append(f"{current}: og:url mismatch")
        for name in ("twitter:card", "twitter:title", "twitter:description", "twitter:image"):
            if f'name="{name}" content="' not in source: errors.append(f"{current}: missing {name}")
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', source, re.S)
        if not blocks: errors.append(f"{current}: missing structured data")
        for block in blocks:
            try:
                data = json.loads(block)
                if data.get("@context") != "https://schema.org": errors.append(f"{current}: invalid schema context")
            except (ValueError, AttributeError): errors.append(f"{current}: invalid JSON-LD")
    elif 'name="robots" content="noindex"' not in source:
        errors.append("404.html: missing noindex")
    for img in re.findall(r'<img\b[^>]*>', source):
        if not re.search(r'\balt="[^"]*"', img): errors.append(f"{current}: image missing alt")
        if not all(re.search(fr'\b{attr}="\d+"', img) for attr in ("width", "height")):
            errors.append(f"{current}: image missing intrinsic dimensions")
    if not parser.lang: errors.append(f"{current}: missing html lang")
    if parser.h1 != 1: errors.append(f"{current}: expected one h1, found {parser.h1}")
    if not parser.description: errors.append(f"{current}: missing description")
    if current != "404.html" and not parser.canonical: errors.append(f"{current}: missing canonical")
    duplicates = sorted({item for item in parser.ids if parser.ids.count(item) > 1})
    if duplicates: errors.append(f"{current}: duplicate ids: {', '.join(duplicates)}")
    for href in parser.hrefs + parser.assets:
        parts = urlsplit(href)
        if parts.scheme or parts.netloc: continue
        local_path = unquote(parts.path)
        if local_path.startswith("/website/"):
            target = (ROOT / local_path.removeprefix("/website/")).resolve()
        else:
            target = (page.parent / local_path).resolve() if local_path else page.resolve()
        if target.is_dir():
            target = target / "index.html"
        if not target.is_file() or not target.is_relative_to(ROOT):
            errors.append(f"{current}: broken local link: {href}")
            continue
        if parts.fragment and target.suffix == ".html":
            fragments.append((current, target, unquote(parts.fragment)))
        if target.suffix.lower() in {".pdf", ".docx"}:
            downloads.add(target)

for current, target, fragment in fragments:
    if fragment not in ids_by_file.get(target, set()):
        errors.append(f"{current}: missing anchor {target.name}#{fragment}")
for page, ids in ids_by_file.items():
    if page.name == "it.html" or page.name.startswith("it-"):
        peer = "index.html" if page.name == "it.html" else page.name.removeprefix("it-")
        if ids != ids_by_file.get(ROOT / peer):
            errors.append(f"{page.name}: fragment links must survive language changes")
for path in sorted(downloads):
    check_document(path)
if sorted(project_index) != sorted(case_numbers):
    errors.append("projects.html: list each case study exactly once")
else:
    sequence = ["projects.html", *project_index, "projects.html"]
    for i, name in enumerate(project_index, start=1):
        if case_numbers[name] != f"{i:02}":
            errors.append(f"{name}: case number does not match the project index")
        if pagination[name] != [sequence[i - 1], sequence[i + 1]]:
            errors.append(f"{name}: previous/next links do not match the project index")

for values, label in ((titles, "title"), (descriptions, "description")):
    if len(values) != len(set(values)): errors.append(f"Duplicate page {label}")
try:
    sitemap = ET.parse(ROOT / "sitemap.xml")
    locations = [node.text for node in sitemap.findall("{*}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    if sorted(locations) != sorted(canonicals): errors.append("Sitemap must contain each indexable canonical exactly once")
    for node in sitemap.findall("{*}url/{http://www.google.com/schemas/sitemap-image/1.1}image/{*}loc"):
        if not node.text.startswith(BASE) or not (ROOT / unquote(node.text.removeprefix(BASE))).is_file():
            errors.append(f"Sitemap image missing: {node.text}")
except (ET.ParseError, OSError) as error:
    errors.append(f"Invalid sitemap: {error}")
if f"Sitemap: {BASE}sitemap.xml" not in (ROOT / "robots.txt").read_text():
    errors.append("robots.txt: missing sitemap reference")
if 'name="google-site-verification" content="nlcJfvqD6UtqCvkjObzPAK1iuus1svxKhA2I2Dyqnvs"' not in (ROOT / "index.html").read_text():
    errors.append("Homepage: missing Search Console verification")

if errors:
    print("Site checks failed:")
    for error in errors: print(f"- {error}")
    raise SystemExit(1)
print(f"Site checks passed for {len(HTML_FILES)} HTML pages, {len(cards)} social cards and {len(downloads)} linked documents.")
