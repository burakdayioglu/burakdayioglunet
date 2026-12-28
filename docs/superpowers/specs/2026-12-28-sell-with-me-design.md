# Sell with me — design

Date: 2026-12-28

## Purpose

An unlisted set of pages for **partners who sell on Burak's behalf** (resellers, referral
partners, consultants, freelance sellers). Each page gives a partner what they need to
start outreach for one business: a summary, a cold email template, and the sales
materials. Every page exists in **English and Turkish**.

## Businesses

| Business       | Slug             | Burak's role (EN) | Burak's role (TR)    |
|----------------|------------------|-------------------|----------------------|
| VeridiumID     | `veridiumid`     | Head of Growth    | Büyüme Direktörü     |
| Onlayer TPRM   | `onlayer-tprm`   | Head of Sales     | Satış Direktörü      |
| Archie         | `archie`         | Co-founder        | Kurucu Ortak         |
| Metric Maestro | `metric-maestro` | Co-founder        | Kurucu Ortak         |

## Structure

Plain hand-written HTML, no build step, no dependencies — same approach as `index.html`.

```
sellwithdayioglu/
  index.html                  hub (TR, default)
  sell.css · sell.js          shared by all ten pages
  logos/ · burak-dayioglu.png hub images
  veridiumid/
    index.html                business page (TR)
    <material files>          descriptive names, see Materials — stored once, here
    <sales kit zip>
  onlayer-tprm/   …same
  archie/         …same
  metric-maestro/ …same
  en/
    index.html                hub (EN)
    veridiumid/index.html     business page (EN) — links to /sellwithdayioglu/veridiumid/<files>
    onlayer-tprm/index.html
    archie/index.html
    metric-maestro/index.html
```

URLs: `burakdayioglu.net/sellwithdayioglu/` and `…/sellwithdayioglu/<slug>/` (Turkish),
`…/sellwithdayioglu/en/` and `…/sellwithdayioglu/en/<slug>/` (English).
The homepage is not changed, stays English-only, and does not link here.

## Languages

- Turkish is the default (unprefixed paths); English lives under `en/` with the same
  slugs. No browser-language detection or redirects — Burak sends each partner the
  link in their language.
- Every page has an **EN / TR** switch in the top bar linking to the same page in the
  other language (hub ↔ hub, business ↔ same business). The current language is shown
  but not linked.
- `<html lang="en">` / `<html lang="tr">` as appropriate.
- Every page declares both versions with
  `<link rel="alternate" hreflang="en" href="/sellwithdayioglu/en/…">` and
  `<link rel="alternate" hreflang="tr" href="/sellwithdayioglu/…">`.
- **Copy:** Burak supplies every piece of copy in both languages and it is pasted
  verbatim — nothing is translated by Claude.
- **Interface text** (fixed UI strings, not Burak's copy) is translated by Claude and
  reviewed by Burak:

  | English              | Turkish                   |
  |----------------------|---------------------------|
  | Sell with me         | Birlikte satalım          |
  | Partners             | İş ortakları              |
  | Businesses           | Şirketler                 |
  | ← All businesses     | ← Tüm şirketler           |
    | Summary              | Özet                      |
  | Cold email template  | Soğuk e-posta şablonu     |
  | Subject:             | Konu:                     |
  | Copy / Copied        | Kopyala / Kopyalandı      |
  | Press Ctrl/⌘+C       | Ctrl/⌘+C'ye basın         |
  | Materials            | Materyaller               |
  | Download everything  | Hepsini indir             |
    
## Hub page

- Short intro addressed to partners (supplied by Burak, per language).
- Intro paragraph with Burak's portrait (`sellwithdayioglu/burak-dayioglu.jpg`, 4:5) to its
  right; the portrait drops below the intro on phones.
- A 2×2 grid of cards (one column on phones), in the order of the table above. Each card:
  company logo (`sellwithdayioglu/logos/`), name, Burak's role, and the business's
  summary paragraph (same text as its page), linking to the business page in the same
  language.

## Business page

Top to bottom:

1. Top bar: "← All businesses" link to the hub (same language) and the EN / TR switch.
2. Business name, Burak's role, and the company website link if one is supplied.
3. **Summary** — one paragraph, supplied by Burak.
4. **Materials** — see below.
5. **Cold email template** — subject line and body, supplied by Burak, shown as plain
   text in a monospace block. A **Copy** button copies subject and body together
   (`navigator.clipboard.writeText`; if unavailable, select the block's text so the
   user can copy manually). Button label changes to "Copied" for ~2 seconds. The
   button's labels come from `data-` attributes so the same script serves both
   languages.

## Materials

- A variable-length list per business. Common items are brochure, whitepaper and
  presentation, but any document can be listed (comparison doc, one-pager, case
  study, …). Businesses may have different sets, and a business may have several of
  the same type (e.g. two brochures); each is its own row with its own label.
- Files are the same in both languages and stored once, in the business folder at the
  root (`sellwithdayioglu/<slug>/`); the English page links to them there. Only the row labels differ — Burak
  supplies each label in both languages.
- Each row shows: the label, file type, and file size. The row is a download link with
  the `download` attribute.
- **File names must be distinct across all businesses**, so a partner downloading
  several files into one folder never overwrites one with another. Rule:
  - If the supplied name already identifies the business and the document
    (e.g. `Archie-Whitepaper-2027.pdf`), keep it.
  - Otherwise rename to `<Business>-<Document>.<ext>`, e.g. `VeridiumID-Brochure.pdf`,
    `Onlayer-TPRM-Comparison.pdf`. No spaces (hyphens instead), original extension kept.
    File names are English regardless of page language.
  - When a business has more than one document of the same type, every one of them
    gets a qualifier taken from its English label: `<Business>-<Document>-<Qualifier>.<ext>`,
    e.g. `VeridiumID-Brochure-Banking.pdf` and `VeridiumID-Brochure-Workforce.pdf`.
    Never fall back to `-1`/`-2` suffixes; if the labels don't distinguish the files,
    ask Burak for a qualifier.
  - Labels within one business page must also be distinct, so partners can tell the
    rows apart.
- **Download everything** — a button above the list downloads one zip for the business,
  named `<Business>-Sales-Kit.zip`, shared by both languages.
  - If Burak supplies a pre-made zip, use it as-is (renamed only if its name is generic).
  - Otherwise build it from that business's listed files with `zip -j` (flat, no folders).
  - Whenever a business's files change, its zip must be rebuilt or replaced in the same
    change, so the zip never goes stale.
  - The zip's size is shown on the button.

## Contact

No contact section, contact link or email address on any page (Burak's decision).
Company websites: veridiumid.com, onlayer.com, archiesec.com, metricmaestro.com.

## Unlisted

- Every page has `<meta name="robots" content="noindex,nofollow">`.
- No `robots.txt` entry — a disallow rule would publish the path.
- Minimal link-preview tags (`og:title` only) so the link renders cleanly when shared
  in chat apps.
- Not covered: material files (PDFs etc.) cannot carry a meta tag. If one is ever linked
  publicly it could be indexed. The fix is an `X-Robots-Tag: noindex` header for
  `/sellwithdayioglu/*` at the host; out of scope for this build.
- This is privacy by obscurity, not access control. Anyone with the link can view and
  download everything.
- Open question: if the host publishes the whole repo, `docs/` (this spec) and
  `tools/` would be public and reveal the path. To resolve before going live once the
  host is known.

## Styling

Matches the homepage: `#06080A` background, `#E8EEF4` text, `#C3CEDA` body copy,
`#FF8A3D` accent, Helvetica Neue body, monospace uppercase labels, faint vertical grid
background, section headings with the orange-to-grey rule. The ten pages share one
stylesheet, `sellwithdayioglu/sell.css`, and one script, `sellwithdayioglu/sell.js`
(the Copy button), so the layout is edited in one place. The homepage
keeps its own inline styles and is not touched. Responsive at phone width.

## Content workflow

- All copy (hub intro, summaries, email templates, material labels) is supplied by Burak
  in English and Turkish and pasted verbatim. Exception: Turkish role titles were
  translated by Claude at Burak's request.
- Pages are built first with clearly marked placeholders (`[[PLACEHOLDER: …]]`) for
  missing copy and files; they are filled in as Burak supplies them.
- Done means: `grep -r "PLACEHOLDER" sellwithdayioglu/` returns nothing.

## Verification

- Serve locally (`python3 -m http.server`) and open all ten pages.
- Every link and download resolves (no 404s); each zip opens and contains the listed
  files.
- No two material or zip file names are the same across all businesses.
- Each page's `lang`, `hreflang` alternates and EN / TR switch point to the correct
  counterpart.
- No English interface strings left on Turkish pages.
- Copy button copies the full template and shows the label in the page's language.
- Layout checked at phone width (~375px) and desktop, including longer Turkish strings.
- `noindex` meta present on all ten pages.
- Homepage unchanged by this work.
