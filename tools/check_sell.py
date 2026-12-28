#!/usr/bin/env python3
"""Checks the unlisted /sellwithdayioglu/ pages (Turkish at the root, English under en/).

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
    yield SELL / "index.html", "tr", BASE + "en/", BASE
    yield SELL / "en" / "index.html", "en", BASE + "en/", BASE
    for s in SLUGS:
        yield SELL / s / "index.html", "tr", f"{BASE}en/{s}/", f"{BASE}{s}/"
        yield SELL / "en" / s / "index.html", "en", f"{BASE}en/{s}/", f"{BASE}{s}/"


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

    kits = [u for u in parser.downloads if u.endswith("-Sales-Kit.zip")]
    listed = {Path(u).name for u in parser.downloads if u not in kits}
    for url in kits:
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
