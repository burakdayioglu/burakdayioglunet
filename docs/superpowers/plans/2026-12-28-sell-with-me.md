# Sell with me Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the unlisted `/sellwithdayioglu/` hub and four business pages (VeridiumID, Onlayer TPRM, Archie, Metric Maestro), in English and Turkish, giving sales partners a summary, a copyable cold email, downloadable materials and a sales-kit zip.

**Architecture:** Plain static HTML in folders, matching the homepage's look. English at `/sellwithdayioglu/…`, Turkish at `/sellwithdayioglu/tr/…` with the same slugs. One shared stylesheet (`sell.css`) and script (`sell.js`). Material files are stored once, in the English business folder; Turkish pages link to them. A stdlib-only Python checker (`tools/check_sell.py`) is the test suite. All copy comes from Burak in both languages; until it arrives, pages carry `[[PLACEHOLDER: …]]` markers.

**Tech Stack:** HTML, CSS, vanilla JS, Python 3 standard library (checker only), `zip` CLI.

**Spec:** `docs/superpowers/specs/2026-12-28-sell-with-me-design.md`

**Commits:** Burak has not yet authorised commits. Before the first "Commit" step, ask him once; if declined, skip all commit steps.

---

## File map

| File | Responsibility |
|------|----------------|
| `tools/check_sell.py` | Checker: all ten pages exist; `noindex`, `lang`, `hreflang` alternates and EN/TR switch correct; no broken local links; no placeholders (unless allowed); no English UI text on Turkish pages; unique file names; zips contain listed files; homepage doesn't mention the path |
| `sellwithdayioglu/sell.css` | All styles for the ten pages |
| `sellwithdayioglu/sell.js` | `openMail()` and the Copy button (labels from `data-` attributes) |
| `sellwithdayioglu/index.html` | Hub, English |
| `sellwithdayioglu/tr/index.html` | Hub, Turkish |
| `sellwithdayioglu/<slug>/index.html` | Business page, English (`veridiumid`, `onlayer-tprm`, `archie`, `metric-maestro`) |
| `sellwithdayioglu/tr/<slug>/index.html` | Business page, Turkish |
| `sellwithdayioglu/<slug>/<files>` | Materials and `<Business>-Sales-Kit.zip`, shared by both languages (Task 8) |

## Per-business values (used in Tasks 4, 6 and 8)

| Slug | Name | Role EN | File-name prefix |
|------|------|---------|------------------|
| `veridiumid` | `VeridiumID` | `Head of Growth` | `VeridiumID` |
| `onlayer-tprm` | `Onlayer TPRM` | `Head of Sales` | `Onlayer-TPRM` |
| `archie` | `Archie` | `Co-founder` | `Archie` |
| `metric-maestro` | `Metric Maestro` | `Co-founder` | `Metric-Maestro` |

Turkish roles are placeholders until Burak supplies them.

---

### Task 1: Checker

**Files:**
- Create: `tools/check_sell.py`

- [ ] **Step 1: Write the checker**

```python
#!/usr/bin/env python3
"""Checks the unlisted /sellwithdayioglu/ pages (English and Turkish).

Usage: python3 tools/check_sell.py [--allow-placeholders]
"""
import sys
import zipfile
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SELL = ROOT / "sellwithdayioglu"
BASE = "/sellwithdayioglu/"
SLUGS = ["veridiumid", "onlayer-tprm", "archie", "metric-maestro"]

# Interface strings that must not appear on Turkish pages.
ENGLISH_UI = [
    "All businesses", "Download everything", "Cold email template", "Click to compose",
    "my email address", ">Summary<", ">Materials<", ">Contact<", ">Businesses<",
    ">Copy<", '"Copy"', '"Copied"', '"Press Ctrl', "Subject:", "Sell with me",
]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.downloads = [], []
        self.robots = self.lang = None
        self.alternates, self.switches = {}, {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "meta" and a.get("name") == "robots":
            self.robots = a.get("content")
        if tag == "link" and a.get("rel") == "alternate" and a.get("hreflang"):
            self.alternates[a["hreflang"]] = a.get("href")
        if tag == "a" and a.get("hreflang"):
            self.switches[a["hreflang"]] = a.get("href")
        for key in ("href", "src"):
            if a.get(key):
                self.links.append(a[key])
        if tag == "a" and "download" in a and a.get("href"):
            self.downloads.append(a["href"])


def local_target(page, url):
    if url.startswith(("http://", "https://", "mailto:", "#")):
        return None
    url = url.split("#")[0].split("?")[0]
    base = ROOT if url.startswith("/") else page.parent
    target = (base / url.lstrip("/")).resolve()
    if target.is_dir():
        target = target / "index.html"
    return target


def pages():
    """Yields (file, lang, english_url, turkish_url) for all ten pages."""
    yield SELL / "index.html", "en", BASE, BASE + "tr/"
    yield SELL / "tr" / "index.html", "tr", BASE, BASE + "tr/"
    for s in SLUGS:
        yield SELL / s / "index.html", "en", f"{BASE}{s}/", f"{BASE}tr/{s}/"
        yield SELL / "tr" / s / "index.html", "tr", f"{BASE}{s}/", f"{BASE}tr/{s}/"


def check_page(page, lang, en_url, tr_url, allow_placeholders, errors):
    rel = page.relative_to(ROOT)
    text = page.read_text(encoding="utf-8")
    parser = Page()
    parser.feed(text)

    if parser.robots != "noindex,nofollow":
        errors.append(f"{rel}: robots meta is {parser.robots!r}")
    if parser.lang != lang:
        errors.append(f"{rel}: <html lang> is {parser.lang!r}, expected {lang!r}")
    if parser.alternates != {"en": en_url, "tr": tr_url}:
        errors.append(f"{rel}: hreflang alternates are {parser.alternates}")
    other, other_url = ("tr", tr_url) if lang == "en" else ("en", en_url)
    if parser.switches.get(other) != other_url:
        errors.append(f"{rel}: language switch to {other} is {parser.switches.get(other)!r}, expected {other_url!r}")
    if not allow_placeholders and "PLACEHOLDER" in text:
        errors.append(f"{rel}: contains PLACEHOLDER")
    if lang == "tr":
        for s in ENGLISH_UI:
            if s in text:
                errors.append(f"{rel}: English interface text {s!r}")

    for url in parser.links:
        target = local_target(page, url)
        if target and not target.exists():
            errors.append(f"{rel}: broken link {url}")

    listed = {Path(u).name for u in parser.downloads if not u.endswith(".zip")}
    for url in (u for u in parser.downloads if u.endswith(".zip")):
        target = local_target(page, url)
        if not (target and target.exists()):
            continue  # already reported as a broken link
        try:
            names = {Path(n).name for n in zipfile.ZipFile(target).namelist()}
        except zipfile.BadZipFile:
            errors.append(f"{rel}: {url} is not a valid zip")
            continue
        missing = listed - names
        if missing:
            errors.append(f"{rel}: {url} is missing {sorted(missing)}")


def main():
    allow_placeholders = "--allow-placeholders" in sys.argv
    errors = []
    for page, lang, en_url, tr_url in pages():
        if page.exists():
            check_page(page, lang, en_url, tr_url, allow_placeholders, errors)
        else:
            errors.append(f"missing page: {page.relative_to(ROOT)}")

    seen = {}
    if SELL.exists():
        for f in sorted(SELL.rglob("*")):
            if not f.is_file() or f.name == "index.html" or f.name.startswith("."):
                continue
            if f.name in seen:
                errors.append(f"duplicate file name: {seen[f.name]} and {f.relative_to(ROOT)}")
            seen[f.name] = f.relative_to(ROOT)

    if "sellwithdayioglu" in (ROOT / "index.html").read_text(encoding="utf-8"):
        errors.append("index.html (homepage) mentions sellwithdayioglu")

    for e in errors:
        print("FAIL", e)
    print("OK" if not errors else f"{len(errors)} problem(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run it and confirm it fails**

Run: `python3 tools/check_sell.py --allow-placeholders`
Expected: ten `FAIL missing page: …` lines, `10 problem(s)`, exit code 1.

- [ ] **Step 3: Commit**

```bash
git add tools/check_sell.py
git commit -m "Add checker for sell-with-me pages"
```

---

### Task 2: Shared stylesheet and script

**Files:**
- Create: `sellwithdayioglu/sell.css`
- Create: `sellwithdayioglu/sell.js`

- [ ] **Step 1: Write `sellwithdayioglu/sell.css`**

```css
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:#06080A;color:#E8EEF4;font-family:'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:17px;line-height:1.62;-webkit-font-smoothing:antialiased}
::selection{background:#FF8A3D;color:#06080A}
a{color:#E8EEF4;text-decoration:none}
a:hover{color:#FF8A3D}
a:focus-visible,button:focus-visible{outline:1px solid #FF8A3D;outline-offset:4px}
p{color:#C3CEDA}

.grid{position:fixed;inset:0;z-index:0;pointer-events:none;background-image:repeating-linear-gradient(to right,rgba(255,255,255,.028) 0 1px,transparent 1px 96px)}
.wrap{position:relative;z-index:1;max-width:76rem;margin:0 auto;padding:clamp(1.5rem,4vw,2.5rem) clamp(1.25rem,5vw,4.5rem) clamp(3rem,6vw,4.5rem)}
.mono{font-family:ui-monospace,'SF Mono',SFMono-Regular,Menlo,Consolas,monospace}

.top{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:.75rem 1rem;margin:0;font-size:.6875rem;letter-spacing:.18em;text-transform:uppercase;color:#7C8794}
.top a{color:#7C8794}
.top a:hover{color:#FF8A3D}
.top-right{display:flex;align-items:center;gap:1.5rem}
.lang-current{color:#E8EEF4}

.kicker{margin:clamp(3.5rem,9vw,6rem) 0 1rem;font-size:.75rem;letter-spacing:.2em;text-transform:uppercase;color:#FF8A3D}
h1{font-weight:600;font-size:clamp(2.5rem,8vw,5rem);line-height:.95;letter-spacing:-.04em;margin:0;overflow-wrap:anywhere}
.lead{margin:1.5rem 0 0;max-width:52ch}
.link{border-bottom:1px solid rgba(255,138,61,.5);padding-bottom:1px}

section{margin-top:clamp(3.5rem,8vw,5.5rem)}
h2{font-size:.6875rem;font-weight:500;letter-spacing:.24em;text-transform:uppercase;color:#FF8A3D;margin:0 0 2rem;display:flex;align-items:center;gap:.9rem}
h2::after{content:"";flex:1;height:1px;background:linear-gradient(to right,rgba(255,138,61,.45),rgba(255,255,255,.06))}
.prose{max-width:62ch;margin:0}

.btn{display:inline-flex;align-items:center;gap:.6rem;min-height:44px;padding:0 1.05rem;border:1px solid rgba(255,255,255,.14);border-radius:2px;color:#C3CEDA;background:rgba(255,255,255,.02);font-size:.6875rem;font-weight:500;letter-spacing:.14em;text-transform:uppercase;cursor:pointer;transition:all .2s ease}
.btn:hover{border-color:#FF8A3D;color:#FF8A3D;background:rgba(255,138,61,.06)}

.email{max-width:62ch;border:1px solid rgba(255,255,255,.1);border-radius:2px;background:rgba(255,255,255,.02)}
.email-bar{display:flex;justify-content:flex-end;padding:.5rem;border-bottom:1px solid rgba(255,255,255,.08)}
.email pre{margin:0;padding:1.25rem;font-size:.875rem;line-height:1.65;color:#C3CEDA;white-space:pre-wrap;overflow-wrap:anywhere}

.kit{margin:0 0 1.5rem}
.rows{list-style:none;margin:0;padding:0;border-top:1px solid rgba(255,255,255,.08)}
.rows a{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:.25rem 2rem;padding:1.1rem 0;border-bottom:1px solid rgba(255,255,255,.08)}
.row-title{font-weight:500}
.rows a:hover .row-title{color:#FF8A3D}
.row-meta{font-size:.6875rem;letter-spacing:.1em;text-transform:uppercase;color:#7C8794}
.row-desc{flex:1 0 100%;color:#C3CEDA}

.contact-note{max-width:48ch;margin:0 0 1.5rem}
.mail{display:inline-block;max-width:100%;padding:0 0 .35rem;background:none;border:0;border-bottom:1px solid rgba(255,138,61,.55);cursor:pointer}
.mail:hover{border-bottom-color:#FF8A3D}
.mail img{display:block;width:min(100%,28rem);height:auto}
```

- [ ] **Step 2: Write `sellwithdayioglu/sell.js`**

```js
function openMail(){var u=['burak',String.fromCharCode(64),'burakdayioglu','.net'].join('');window.location.href='mail'+'to:'+u;}

(function(){
  var btn=document.getElementById('copy-email'),text=document.getElementById('email-text');
  if(!btn||!text)return;
  var label=btn.dataset;
  function flash(msg){btn.textContent=msg;setTimeout(function(){btn.textContent=label.copy;},2000);}
  function selectText(){
    var range=document.createRange();range.selectNodeContents(text);
    var sel=window.getSelection();sel.removeAllRanges();sel.addRange(range);
    flash(label.manual);
  }
  btn.addEventListener('click',function(){
    if(navigator.clipboard&&window.isSecureContext){
      navigator.clipboard.writeText(text.textContent).then(function(){flash(label.copied);},selectText);
    }else{selectText();}
  });
})();
```

The button carries its labels: `data-copy`, `data-copied`, `data-manual`. Pages load the script with `defer`, so the DOM is ready when it runs.

- [ ] **Step 3: Commit**

```bash
git add sellwithdayioglu/sell.css sellwithdayioglu/sell.js
git commit -m "Add shared styles and script for sell-with-me pages"
```

---

### Task 3: English hub

**Files:**
- Create: `sellwithdayioglu/index.html`

- [ ] **Step 1: Write the page**

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Sell with Burak Dayioglu</title>
<meta property="og:title" content="Sell with Burak Dayioglu">
<link rel="alternate" hreflang="en" href="/sellwithdayioglu/">
<link rel="alternate" hreflang="tr" href="/sellwithdayioglu/tr/">
<link rel="stylesheet" href="/sellwithdayioglu/sell.css">
</head>
<body>
<div class="grid" aria-hidden="true"></div>
<main class="wrap">
  <div class="top mono">
    <span>burakdayioglu.net</span>
    <span class="top-right"><span><span class="lang-current" aria-current="true">EN</span> / <a href="/sellwithdayioglu/tr/" hreflang="tr" lang="tr">TR</a></span><a href="#contact">Contact</a></span>
  </div>

  <p class="kicker mono">Partners</p>
  <h1>Sell with me</h1>
  <p class="lead">[[PLACEHOLDER: hub intro, English]]</p>

  <section>
    <h2 class="mono">Businesses</h2>
    <ul class="rows">
      <li><a href="/sellwithdayioglu/veridiumid/"><span class="row-title">VeridiumID</span><span class="row-meta mono">Head of Growth</span><span class="row-desc">[[PLACEHOLDER: VeridiumID one-liner, English]]</span></a></li>
      <li><a href="/sellwithdayioglu/onlayer-tprm/"><span class="row-title">Onlayer TPRM</span><span class="row-meta mono">Head of Sales</span><span class="row-desc">[[PLACEHOLDER: Onlayer TPRM one-liner, English]]</span></a></li>
      <li><a href="/sellwithdayioglu/archie/"><span class="row-title">Archie</span><span class="row-meta mono">Co-founder</span><span class="row-desc">[[PLACEHOLDER: Archie one-liner, English]]</span></a></li>
      <li><a href="/sellwithdayioglu/metric-maestro/"><span class="row-title">Metric Maestro</span><span class="row-meta mono">Co-founder</span><span class="row-desc">[[PLACEHOLDER: Metric Maestro one-liner, English]]</span></a></li>
    </ul>
  </section>

  <section id="contact">
    <h2 class="mono">Contact</h2>
    <p class="contact-note">[[PLACEHOLDER: hub contact note, English]]</p>
    <button type="button" class="mail" onclick="openMail()" title="Click to compose"><img src="/img/e-lg.png" alt="my email address"></button>
  </section>
</main>
<script src="/sellwithdayioglu/sell.js" defer></script>
</body>
</html>
```

All internal links are root-relative (`/sellwithdayioglu/…`) so the same markup works at any depth.

On Turkish pages, anything English that is shown in uppercase (like the domain name) needs `lang="en"`, otherwise Turkish casing turns `i` into `İ`.

- [ ] **Step 2: Run the checker**

Run: `python3 tools/check_sell.py --allow-placeholders`
Expected: for `sellwithdayioglu/index.html`, only `broken link` FAILs for `/sellwithdayioglu/tr/` and the four business URLs; nine `missing page` lines.

- [ ] **Step 3: Commit**

```bash
git add sellwithdayioglu/index.html
git commit -m "Add English sell-with-me hub"
```

---

### Task 4: English business pages

**Files:**
- Create: `sellwithdayioglu/veridiumid/index.html`
- Create: `sellwithdayioglu/onlayer-tprm/index.html`
- Create: `sellwithdayioglu/archie/index.html`
- Create: `sellwithdayioglu/metric-maestro/index.html`

- [ ] **Step 1: Create the four pages from this template**

Shown for VeridiumID. For the other three, substitute slug, name and role from the per-business table (in the title, og:title, alternates, switch link, kicker, h1 and every placeholder).

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>VeridiumID — Sell with Burak Dayioglu</title>
<meta property="og:title" content="VeridiumID — Sell with Burak Dayioglu">
<link rel="alternate" hreflang="en" href="/sellwithdayioglu/veridiumid/">
<link rel="alternate" hreflang="tr" href="/sellwithdayioglu/tr/veridiumid/">
<link rel="stylesheet" href="/sellwithdayioglu/sell.css">
</head>
<body>
<div class="grid" aria-hidden="true"></div>
<main class="wrap">
  <div class="top mono">
    <a href="/sellwithdayioglu/">← All businesses</a>
    <span class="top-right"><span><span class="lang-current" aria-current="true">EN</span> / <a href="/sellwithdayioglu/tr/veridiumid/" hreflang="tr" lang="tr">TR</a></span><a href="#contact">Contact</a></span>
  </div>

  <p class="kicker mono">Head of Growth</p>
  <h1>VeridiumID</h1>
  <p class="lead">[[PLACEHOLDER: VeridiumID website link, or delete this line]]</p>

  <section>
    <h2 class="mono">Summary</h2>
    <p class="prose">[[PLACEHOLDER: VeridiumID summary, English]]</p>
  </section>

  <section>
    <h2 class="mono">Cold email template</h2>
    <div class="email">
      <div class="email-bar"><button type="button" class="btn mono" id="copy-email" data-copy="Copy" data-copied="Copied" data-manual="Press Ctrl/⌘+C">Copy</button></div>
      <pre id="email-text" class="mono">Subject: [[PLACEHOLDER: VeridiumID email subject, English]]

[[PLACEHOLDER: VeridiumID email body, English]]</pre>
    </div>
  </section>

  <section>
    <h2 class="mono">Materials</h2>
    <p class="kit">[[PLACEHOLDER: VeridiumID sales kit zip button]]</p>
    <ul class="rows">
      <li>[[PLACEHOLDER: VeridiumID material rows, English labels]]</li>
    </ul>
  </section>

  <section id="contact">
    <h2 class="mono">Contact</h2>
    <p class="contact-note">[[PLACEHOLDER: VeridiumID contact note, English]]</p>
    <button type="button" class="mail" onclick="openMail()" title="Click to compose"><img src="/img/e-lg.png" alt="my email address"></button>
  </section>
</main>
<script src="/sellwithdayioglu/sell.js" defer></script>
</body>
</html>
```

For Metric Maestro, the website line is known: `<p class="lead"><a class="link" href="https://metricmaestro.com">metricmaestro.com</a></p>`.

- [ ] **Step 2: Run the checker**

Run: `python3 tools/check_sell.py --allow-placeholders`
Expected: the only FAILs are `broken link` to the five `/sellwithdayioglu/tr/…` URLs (one per English page) and five `missing page` lines for the Turkish pages.

- [ ] **Step 3: Commit**

```bash
git add sellwithdayioglu/veridiumid sellwithdayioglu/onlayer-tprm sellwithdayioglu/archie sellwithdayioglu/metric-maestro
git commit -m "Add English sell-with-me business pages with placeholders"
```

---

### Task 5: Turkish hub

**Files:**
- Create: `sellwithdayioglu/tr/index.html`

- [ ] **Step 1: Write the page**

```html
<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Burak Dayioglu ile satış yapın</title>
<meta property="og:title" content="Burak Dayioglu ile satış yapın">
<link rel="alternate" hreflang="en" href="/sellwithdayioglu/">
<link rel="alternate" hreflang="tr" href="/sellwithdayioglu/tr/">
<link rel="stylesheet" href="/sellwithdayioglu/sell.css">
</head>
<body>
<div class="grid" aria-hidden="true"></div>
<main class="wrap">
  <div class="top mono">
    <span lang="en">burakdayioglu.net</span>
    <span class="top-right"><span><a href="/sellwithdayioglu/" hreflang="en" lang="en">EN</a> / <span class="lang-current" aria-current="true">TR</span></span><a href="#contact">İletişim</a></span>
  </div>

  <p class="kicker mono">İş ortakları</p>
  <h1>Benimle satış yapın</h1>
  <p class="lead">[[PLACEHOLDER: hub intro, Turkish]]</p>

  <section>
    <h2 class="mono">Şirketler</h2>
    <ul class="rows">
      <li><a href="/sellwithdayioglu/tr/veridiumid/"><span class="row-title">VeridiumID</span><span class="row-meta mono">[[PLACEHOLDER: VeridiumID role, Turkish]]</span><span class="row-desc">[[PLACEHOLDER: VeridiumID one-liner, Turkish]]</span></a></li>
      <li><a href="/sellwithdayioglu/tr/onlayer-tprm/"><span class="row-title">Onlayer TPRM</span><span class="row-meta mono">[[PLACEHOLDER: Onlayer TPRM role, Turkish]]</span><span class="row-desc">[[PLACEHOLDER: Onlayer TPRM one-liner, Turkish]]</span></a></li>
      <li><a href="/sellwithdayioglu/tr/archie/"><span class="row-title">Archie</span><span class="row-meta mono">[[PLACEHOLDER: Archie role, Turkish]]</span><span class="row-desc">[[PLACEHOLDER: Archie one-liner, Turkish]]</span></a></li>
      <li><a href="/sellwithdayioglu/tr/metric-maestro/"><span class="row-title">Metric Maestro</span><span class="row-meta mono">[[PLACEHOLDER: Metric Maestro role, Turkish]]</span><span class="row-desc">[[PLACEHOLDER: Metric Maestro one-liner, Turkish]]</span></a></li>
    </ul>
  </section>

  <section id="contact">
    <h2 class="mono">İletişim</h2>
    <p class="contact-note">[[PLACEHOLDER: hub contact note, Turkish]]</p>
    <button type="button" class="mail" onclick="openMail()" title="E-posta yazmak için tıklayın"><img src="/img/e-lg.png" alt="e-posta adresim"></button>
  </section>
</main>
<script src="/sellwithdayioglu/sell.js" defer></script>
</body>
</html>
```

- [ ] **Step 2: Run the checker**

Run: `python3 tools/check_sell.py --allow-placeholders`
Expected: no FAIL mentions `sellwithdayioglu/index.html` (its TR link now resolves); the remaining FAILs are `broken link` to the four `/sellwithdayioglu/tr/<slug>/` URLs (from `tr/index.html` and from each English business page) and four `missing page` lines.

- [ ] **Step 3: Commit**

```bash
git add sellwithdayioglu/tr/index.html
git commit -m "Add Turkish sell-with-me hub"
```

---

### Task 6: Turkish business pages

**Files:**
- Create: `sellwithdayioglu/tr/veridiumid/index.html`
- Create: `sellwithdayioglu/tr/onlayer-tprm/index.html`
- Create: `sellwithdayioglu/tr/archie/index.html`
- Create: `sellwithdayioglu/tr/metric-maestro/index.html`

- [ ] **Step 1: Create the four pages from this template**

Shown for VeridiumID. For the other three, substitute slug and name from the per-business table.

```html
<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>VeridiumID — Burak Dayioglu ile satış yapın</title>
<meta property="og:title" content="VeridiumID — Burak Dayioglu ile satış yapın">
<link rel="alternate" hreflang="en" href="/sellwithdayioglu/veridiumid/">
<link rel="alternate" hreflang="tr" href="/sellwithdayioglu/tr/veridiumid/">
<link rel="stylesheet" href="/sellwithdayioglu/sell.css">
</head>
<body>
<div class="grid" aria-hidden="true"></div>
<main class="wrap">
  <div class="top mono">
    <a href="/sellwithdayioglu/tr/">← Tüm şirketler</a>
    <span class="top-right"><span><a href="/sellwithdayioglu/veridiumid/" hreflang="en" lang="en">EN</a> / <span class="lang-current" aria-current="true">TR</span></span><a href="#contact">İletişim</a></span>
  </div>

  <p class="kicker mono">[[PLACEHOLDER: VeridiumID role, Turkish]]</p>
  <h1>VeridiumID</h1>
  <p class="lead">[[PLACEHOLDER: VeridiumID website link, or delete this line]]</p>

  <section>
    <h2 class="mono">Özet</h2>
    <p class="prose">[[PLACEHOLDER: VeridiumID summary, Turkish]]</p>
  </section>

  <section>
    <h2 class="mono">Soğuk e-posta şablonu</h2>
    <div class="email">
      <div class="email-bar"><button type="button" class="btn mono" id="copy-email" data-copy="Kopyala" data-copied="Kopyalandı" data-manual="Ctrl/⌘+C'ye basın">Kopyala</button></div>
      <pre id="email-text" class="mono">Konu: [[PLACEHOLDER: VeridiumID email subject, Turkish]]

[[PLACEHOLDER: VeridiumID email body, Turkish]]</pre>
    </div>
  </section>

  <section>
    <h2 class="mono">Materyaller</h2>
    <p class="kit">[[PLACEHOLDER: VeridiumID sales kit zip button, Turkish]]</p>
    <ul class="rows">
      <li>[[PLACEHOLDER: VeridiumID material rows, Turkish labels]]</li>
    </ul>
  </section>

  <section id="contact">
    <h2 class="mono">İletişim</h2>
    <p class="contact-note">[[PLACEHOLDER: VeridiumID contact note, Turkish]]</p>
    <button type="button" class="mail" onclick="openMail()" title="E-posta yazmak için tıklayın"><img src="/img/e-lg.png" alt="e-posta adresim"></button>
  </section>
</main>
<script src="/sellwithdayioglu/sell.js" defer></script>
</body>
</html>
```

For Metric Maestro, the website line is known: `<p class="lead"><a class="link" href="https://metricmaestro.com">metricmaestro.com</a></p>`.

- [ ] **Step 2: Run the checker**

Run: `python3 tools/check_sell.py --allow-placeholders`
Expected: `OK`, exit code 0.

Run: `python3 tools/check_sell.py`
Expected: ten `contains PLACEHOLDER` FAILs (one per page), exit code 1 — the content still to come.

- [ ] **Step 3: Commit**

```bash
git add sellwithdayioglu/tr
git commit -m "Add Turkish sell-with-me business pages with placeholders"
```

---

### Task 7: Browser check of the skeleton

- [ ] **Step 1: Serve the site**

Run (background): `python3 -m http.server 8000` from the repo root.

- [ ] **Step 2: Check in a browser**

Open `http://localhost:8000/sellwithdayioglu/` and `http://localhost:8000/sellwithdayioglu/tr/` and every business page in both languages. Confirm:
- Styling matches the homepage (dark, orange accent, grid lines, section rules).
- Hub rows open the right page in the same language; "← All businesses" / "← Tüm şirketler" returns to the same-language hub.
- EN / TR switch on every page lands on the same page in the other language.
- Copy button copies the email block (localhost is a secure context) and shows "Copied" / "Kopyalandı".
- Email image renders; clicking it opens a compose window.
- At ~375px width nothing overflows horizontally, including the top bar with the language switch and the longer Turkish headings.

Fix any problem in `sell.css` or the page, then re-run `python3 tools/check_sell.py --allow-placeholders` (expect `OK`).

- [ ] **Step 3: Stop the server.**

---

### Task 8: Fill in content for one business (repeat per business as Burak supplies it)

Inputs from Burak for a business, in **English and Turkish**: role (Turkish only — English is known), one-liner, summary, email subject + body, contact note, and a label per file. Once: website link (optional), the material files, optional pre-made zip. Hub intro and hub contact notes (both languages) arrive separately and go into the two hub pages the same way.

**Files:**
- Modify: `sellwithdayioglu/index.html` and `sellwithdayioglu/tr/index.html` (that business's row; Turkish role)
- Modify: `sellwithdayioglu/<slug>/index.html` and `sellwithdayioglu/tr/<slug>/index.html`
- Create: `sellwithdayioglu/<slug>/<files>`

- [ ] **Step 1: Paste the copy verbatim, each language into its own page**

Replace the placeholders. In the `<pre>` block, escape `&` as `&amp;` and `<` as `&lt;`. Website line format (same on both pages): `<p class="lead"><a class="link" href="https://example.com">example.com</a></p>`; if no website, delete the line on both pages.

- [ ] **Step 2: Copy and name the files (English folder only)**

Copy each file into `sellwithdayioglu/<slug>/` following the spec's naming rules, using the file-name prefix from the per-business table:
- Keep a name that already identifies business and document; otherwise `<Prefix>-<Document>.<ext>`.
- Several of one type → every one gets a qualifier from its English label: `VeridiumID-Brochure-Banking.pdf`. No `-1`/`-2`; if labels don't distinguish them, stop and ask Burak.
- No spaces; English file names on both language pages.

```bash
cp "/path/from/burak/brochure banking.pdf" sellwithdayioglu/veridiumid/VeridiumID-Brochure-Banking.pdf
```

- [ ] **Step 3: Build or place the zip**

If Burak supplied a zip: copy it to `sellwithdayioglu/<slug>/<Prefix>-Sales-Kit.zip`. Otherwise:

```bash
cd sellwithdayioglu/veridiumid && rm -f VeridiumID-Sales-Kit.zip && zip -j -X VeridiumID-Sales-Kit.zip $(ls | grep -v -e '^index.html$' -e '\.zip$') && cd -
```

- [ ] **Step 4: Get sizes**

```bash
python3 -c "import os,sys
for f in sys.argv[1:]:
    n=os.path.getsize(f); print(f'{n/1e6:.1f} MB' if n>=1e5 else f'{max(1,round(n/1e3))} KB', os.path.basename(f))" $(find sellwithdayioglu/veridiumid -type f ! -name index.html ! -name '.*')
```

- [ ] **Step 5: Write the materials markup on both pages**

Same files, same order, same sizes; labels in the page's language. Links are root-relative, so the markup is identical apart from labels and the zip button text.

English page:
```html
    <p class="kit"><a class="btn mono" href="/sellwithdayioglu/veridiumid/VeridiumID-Sales-Kit.zip" download>Download everything · ZIP · 14.2 MB</a></p>
    <ul class="rows">
      <li><a href="/sellwithdayioglu/veridiumid/VeridiumID-Brochure-Banking.pdf" download><span class="row-title">Brochure: Banking</span><span class="row-meta mono">PDF · 3.1 MB</span></a></li>
      <li><a href="/sellwithdayioglu/veridiumid/VeridiumID-Brochure-Workforce.pdf" download><span class="row-title">Brochure: Workforce</span><span class="row-meta mono">PDF · 2.8 MB</span></a></li>
    </ul>
```

Turkish page:
```html
    <p class="kit"><a class="btn mono" href="/sellwithdayioglu/veridiumid/VeridiumID-Sales-Kit.zip" download>Hepsini indir · ZIP · 14.2 MB</a></p>
    <ul class="rows">
      <li><a href="/sellwithdayioglu/veridiumid/VeridiumID-Brochure-Banking.pdf" download><span class="row-title">Broşür: Bankacılık</span><span class="row-meta mono">PDF · 3.1 MB</span></a></li>
      <li><a href="/sellwithdayioglu/veridiumid/VeridiumID-Brochure-Workforce.pdf" download><span class="row-title">Broşür: Çalışan kimliği</span><span class="row-meta mono">PDF · 2.8 MB</span></a></li>
    </ul>
```

(The labels above are illustrative; use Burak's.) Labels within each page must all differ.

- [ ] **Step 6: Run the checker**

Run: `python3 tools/check_sell.py --allow-placeholders`
Expected: `OK`. A `duplicate file name` or `zip is missing` FAIL means Step 2 or 3 needs fixing; if a supplied zip's contents don't match the listed files, ask Burak whether to rebuild it. An `English interface text` FAIL on a Turkish page means English slipped in — if it's inside Burak's own Turkish copy (e.g. a product term), tell him and adjust `ENGLISH_UI` only with his agreement.

Run: `grep -n PLACEHOLDER sellwithdayioglu/<slug>/index.html sellwithdayioglu/tr/<slug>/index.html`
Expected: no output.

- [ ] **Step 7: Commit**

```bash
git add sellwithdayioglu
git commit -m "Add <Business> content to sell-with-me pages"
```

---

### Task 9: Final verification

- [ ] **Step 1: Strict check**

Run: `python3 tools/check_sell.py`
Expected: `OK`, exit code 0.

- [ ] **Step 2: Homepage unchanged by this work**

Run: `git diff <commit before Task 1> -- index.html`
Expected: no output.

- [ ] **Step 3: Browser pass**

Repeat Task 7 Step 2 with real content, plus: download every file and every zip into one folder and confirm nothing was overwritten and each zip opens.

- [ ] **Step 4: Report** — tell Burak what's ready, and remind him of the open items in the spec's "Unlisted" section (`X-Robots-Tag` header; whether `docs/` and `tools/` get published).
