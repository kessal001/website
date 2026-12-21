# Luca Pedersoli — personal website

A minimal, editorial portfolio built for GitHub Pages.

## Structure

- `index.html` — profile and current practice
- `projects.html` — concise index of selected work
- `project-*.html` — detailed, evidence-based project case studies
- `cv.html` — experience, education and CV downloads in PDF and DOCX
- `teaching.html` — teaching archive and course materials
- `contact.html` — contact details and professional profiles
- `lab.html`, `lab.css`, `lab.js` — four browser experiments also embedded in the related case studies and teaching archive
- `notes.html` — short worked examples on reporting, KPI definitions and automation
- `it.html`, `it-*.html` — Italian versions of the homepage and all other indexable pages
- `main.css`, `home.css`, `theme.js` — visual system, responsive layout, light and dark palettes
- `nav.js`, `home.js`, `avatar.js`, `contact.js` — mobile menu, language links, optional motion, portrait and email copy controls
- `assets/` — project images, local WOFF2 fonts and their licences
- `CV/` — Italian and English CVs in recruiter-ready PDF and editable DOCX formats, plus the current portrait
- `scripts/check_site.py` — checks for links, anchors, case numbering, navigation, linked PDF and DOCX structure, SEO and HTML

The portfolio uses semantic HTML, MathML and modern CSS. Pages, language links and downloads work without JavaScript. The Lab provides a worked example when scripts are disabled. The site needs no build or package installation. Demonstrations use fictional data and run locally in the browser. The store counts in the professional experience describe the company’s growth, as reported in the CV.

Edit both static language variants together, keeping the same fragment identifiers. The language switch links directly to the other version and preserves the fragment with JavaScript. An explicit theme selection is saved in browser storage when available. Otherwise the site follows the device preference.

## Local preview

Run the preview from the repository root with Python 3.10 or later.

```powershell
python scripts/preview.py
```

Open [the local portfolio](http://127.0.0.1:4173/website/). The preview mirrors the GitHub Pages prefix and 404 page on loopback. Use `--port 4174` if 4173 is occupied. Press Ctrl+C to stop the server.

Check the site before publishing.

```powershell
python scripts/check_site.py
```

GitHub Actions runs the same check on pushes and pull requests. The document checks catch empty files, damaged Word archives and malformed PDF headers or trailers. Open the downloads to check their content and layout. The third hyperbola exercise file is empty and deliberately unlinked until the original is available.

### Optional browser checks and social images

The following maintenance commands use Python Playwright and its Chromium binary. The tests start their own loopback server and close it afterwards.

```powershell
python -m pip install playwright
python -m playwright install chromium
python -B scripts/test_lab.py
python -B scripts/render_social.py
```

The Lab tests exercise the four calculations, keyboard controls, reset actions, language switching, theme selection and static fallbacks. Edit the short sharing headlines in `scripts/render_social.py` before rendering new cards. Commit the 1200 × 630 PNGs under `assets/social/` with the corresponding pages. The renderer uses the original homepage portrait, logo and local fonts.

## Deployment

GitHub Pages can publish the repository directly from the `master` branch. The public URL referenced in page metadata is:

`https://kessal001.github.io/website/`

## SEO maintenance

After adding a page or changing its title, description, canonical URL or images:

```powershell
python scripts/update_seo.py
python scripts/check_site.py
```

The refresh script derives social metadata, hreflang links, page and breadcrumb JSON-LD and an XML
sitemap with page images from the HTML. Authored Person and project facts remain
in their existing JSON-LD blocks. All generated metadata is static HTML, available
without JavaScript. The 404 page stays noindex and outside the sitemap. Dates are
intentionally omitted rather than presenting metadata regeneration as a content
update. Keep titles and descriptions specific to the actual content of each page.

### Google Search Console

1. Publish the changes to GitHub Pages.
2. Add or select the URL-prefix property `https://kessal001.github.io/website/`.
3. Verify using the HTML tag already present in the homepage head.
4. Submit `https://kessal001.github.io/website/sitemap.xml` in **Sitemaps**.
5. Inspect the homepage URL, run the live test and request indexing. Monitor
   indexing, search queries, clicks and Core Web Vitals as Google collects data.

GitHub project Pages hosts this site in a subdirectory. Crawlers use
`https://kessal001.github.io/robots.txt`, not `/website/robots.txt`. The repository's
robots file is retained for deployments at a domain root; it does not control the
current host. If managing the root site separately, add the sitemap declaration
there without overwriting any existing rules. Direct submission in Search Console
works independently of that file. A custom domain is optional and requires updating
all canonical/OG URLs and the `BASE` constants before republishing.

References: [Google's SEO developer guide](https://developers.google.com/search/docs/fundamentals/get-started-developers),
[sitemap guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap),
[robots.txt location](https://developers.google.com/search/docs/crawling-indexing/robots/create-robots-txt).

Local structural checks do not prove Google indexing, rich-result eligibility or
live performance scores. Search Console submission requires the owner's signed-in
account; no indexing or ranking guarantee is implied.
