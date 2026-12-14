#!/usr/bin/env python3
"""Builds the static site from src/content into the repo root.

Run from anywhere:  python3 src/build.py
No dependencies beyond the Python standard library.

Content files are HTML fragments with a small header:

    ---
    title: FIFA 23
    key: value
    ---
    <p>Body HTML…</p>

Special tags inside bodies:
    <yt id="VIDEO_ID" caption="…">      -> click-to-play YouTube embed
    <fig src="images/x/y.jpg" caption="…"> -> image figure; shows a placeholder
                                          until the file exists in /images
"""
import html
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
CONTENT = SRC / "content"

SITE = {
    "name": "Adrian Novell",
    "role": "Game Designer",
    "email": "adriannovell@gmail.com",
    "resume": "https://drive.google.com/file/d/1aG781sZl4X_sCkelc_VHQRGSups3K2uQ/view",
    "links": [
        ("LinkedIn", "https://www.linkedin.com/in/adrian-novell/"),
        ("Bluesky", "https://bsky.app/profile/adriannovell.bsky.social"),
        ("YouTube", "https://www.youtube.com/channel/UCnQyaKlDxxJTuFzQGo76Ifw"),
        ("itch.io", "https://adriannovell.itch.io/"),
    ],
}

REDIRECTS = {
    "fifa-22": "competitive",
    "fifa-23": "power-shot",
    "eafc-24": "precision-shooting",
    "eafc-25": "error",
    "eafc-26-27": "lead",
}

CATEGORIES = [
    ("aaa", "Console & PC", "2017 — 2026"),
    ("mobile", "Mobile", "2012 — 2016"),
    ("personal", "Games", "2014 — 2019"),
    ("tinkering", "Tinkering", "2026"),
]

# Bands on the home page: (title, note, category keys)
TIERS = [
    ("Professional Experience", "Studio roles · 2012 — 2026", ("aaa", "mobile")),
    ("Personal & Independent Work", "My own games and hardware · 2014 — 2026", ("personal", "tinkering")),
]


def parse(path):
    text = path.read_text(encoding="utf-8")
    meta, body = {}, text
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = m.group(2)
    meta["slug"] = path.stem
    meta["body"] = body
    return meta


def asset_exists(src):
    return (ROOT / src.lstrip("/")).is_file()


def yt_block(vid, caption, prefix):
    start = ""
    if "&t=" in vid:
        vid, t = vid.split("&t=")
        start = t
    cap = f'<figcaption>{caption}</figcaption>' if caption else ""
    return (
        f'<figure class="media yt" data-yt="{vid}" data-start="{start}">'
        f'<button class="yt-play" aria-label="Play video: {html.escape(caption or "video")}">'
        f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy">'
        f'<span class="yt-icon" aria-hidden="true"></span></button>{cap}</figure>'
    )


def fig_block(src, caption, prefix):
    cap = f'<figcaption>{caption}</figcaption>' if caption else ""
    if asset_exists(src):
        return (f'<figure class="media"><img src="{prefix}{src}" alt="{html.escape(caption or "")}" '
                f'loading="lazy">{cap}</figure>')
    return (f'<figure class="media missing"><div class="missing-box"><span>Image to add</span>'
            f'<code>{src}</code></div>{cap}</figure>')


def vid_block(src, loop, caption, prefix):
    cap = f'<figcaption>{caption}</figcaption>' if caption else ""
    attrs = "autoplay muted loop playsinline" if loop else "controls playsinline preload=metadata"
    return f'<figure class="media"><video {attrs} src="{prefix}{src}"></video>{cap}</figure>'


def expand(body, prefix):
    body = re.sub(r'<vid src="([^"]+)"( loop)?(?: caption="([^"]*)")?>',
                  lambda m: vid_block(m.group(1), m.group(2), m.group(3), prefix), body)
    body = re.sub(r'<yt id="([^"]+)"(?: caption="([^"]*)")?>',
                  lambda m: yt_block(m.group(1), m.group(2), prefix), body)
    body = re.sub(r'<fig src="([^"]+)"(?: caption="([^"]*)")?>',
                  lambda m: fig_block(m.group(1), m.group(2), prefix), body)
    return body


def cover_url(p, prefix):
    c = p.get("cover", "")
    if c and asset_exists(c):
        return prefix + c
    if p.get("youtube"):
        return f"https://i.ytimg.com/vi/{p['youtube']}/hqdefault.jpg"
    return ""


def nav(prefix, active=""):
    items = [("Work", f"{prefix}index.html#work", "work"),
             ("Method", f"{prefix}method.html", "method"),
             ("Talks & writing", f"{prefix}talks.html", "talks"),
             ("Consulting", f"{prefix}consulting.html", "consulting"),
             ("Contact", f"{prefix}index.html#contact", "contact")]
    lis = "".join(
        f'<li><a href="{h}"{" aria-current=page" if k == active else ""}>{t}</a></li>'
        for t, h, k in items)
    return f'''<header class="site-header">
  <a class="brand" href="{prefix}index.html"><span class="brand-mark">AN</span><span class="brand-name">Adrian Novell</span></a>
  <nav aria-label="Main"><ul>{lis}</ul></nav>
</header>'''


def footer(prefix):
    links = "".join(f'<li><a href="{u}" rel="me noopener" target="_blank">{n}</a></li>'
                    for n, u in SITE["links"])
    return f'''<footer class="site-footer" id="contact">
  <div class="wrap footer-row">
    <p class="footer-line">Let's make something together <span aria-hidden="true">·</span> <a href="mailto:{SITE["email"]}">{SITE["email"]}</a></p>
    <ul class="social">{links}<li><a href="{SITE["resume"]}" target="_blank" rel="noopener">Resume (PDF)</a></li></ul>
    <p class="fine">© 2026 Adrian Novell · Vancouver</p>
  </div>
</footer>'''


def page(title, body, prefix="", active="", desc="", cls=""):
    full = f"{title} · Adrian Novell" if title else "Adrian Novell · Game Designer"
    desc = desc or ("Adrian Novell is a Lead and Senior Game Designer in Vancouver with 14 years "
                    "across AAA sports (EA SPORTS FC, FIFA, NHL), indie and mobile games.")
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full)}</title>
<meta name="claude:search" content="A dark, cinematic portfolio website for a game designer, with a large name headline, project case-study cards and pages for a design method, talks and consulting. Similar to a studio or creative portfolio site.">
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(full)}">
<meta property="og:description" content="{html.escape(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<link rel="icon" href="{prefix}favicon.ico" sizes="any">
<link rel="icon" type="image/png" href="{prefix}favicon.png?v=2">
<link rel="apple-touch-icon" href="{prefix}apple-touch-icon.png">
<link rel="stylesheet" href="{prefix}assets/site.css">
<script src="{prefix}assets/site.js" defer></script>
</head>
<body class="{cls}">
<a class="skip" href="#main">Skip to content</a>
{nav(prefix, active)}
<main id="main">
{body}
</main>
{footer(prefix)}
</body>
</html>
'''


def card(p, prefix):
    img = cover_url(p, prefix)
    bg = f'<img src="{img}" alt="" loading="lazy">' if img else '<div class="card-blank"></div>'
    return f'''<a class="card" href="{prefix}work/{p["slug"]}.html">
  <div class="card-img">{bg}</div>
  <div class="card-meta"><span class="label">{html.escape(p.get("years", ""))} · {html.escape(p.get("studio", ""))}</span>
  <h3>{html.escape(p["title"])}</h3>
  <p>{html.escape(p.get("summary", ""))}</p></div>
</a>'''


def build():
    projects = sorted((parse(f) for f in (CONTENT / "work").glob("*.html")),
                      key=lambda p: int(p.get("order", 99)))
    pages = {f.stem: parse(f) for f in CONTENT.glob("*.html")}

    # Project pages
    out = ROOT / "work"
    out.mkdir(exist_ok=True)
    for i, p in enumerate(projects):
        prev_p = projects[i - 1] if i > 0 else None
        next_p = projects[i + 1] if i + 1 < len(projects) else None
        cov = cover_url(p, "../")
        hero_img = f'<img src="{cov}" alt="">' if cov else ""
        facts = "".join(
            f'<div><dt>{k}</dt><dd>{html.escape(p[v])}</dd></div>'
            for k, v in (("Role", "role"), ("Studio", "studio"), ("Years", "years"), ("Platform", "platform"))
            if p.get(v))
        pn = '<nav class="pager" aria-label="More projects">'
        if prev_p:
            pn += f'<a href="{prev_p["slug"]}.html"><span class="label">Previous</span>{html.escape(prev_p["title"])}</a>'
        else:
            pn += "<span></span>"
        if next_p:
            pn += f'<a class="next" href="{next_p["slug"]}.html"><span class="label">Next</span>{html.escape(next_p["title"])}</a>'
        pn += "</nav>"
        body = f'''<article class="case">
  <header class="case-hero">
    <div class="case-hero-img">{hero_img}</div>
    <div class="wrap case-hero-text">
      <a class="back label" href="../index.html#work">← All work</a>
      <h1>{html.escape(p["title"])}</h1>
      <p class="lede">{html.escape(p.get("summary", ""))}</p>
    </div>
  </header>
  <div class="wrap case-grid">
    <dl class="facts">{facts}</dl>
    <div class="prose">{expand(p["body"], "../")}</div>
  </div>
  <div class="wrap">{pn}</div>
</article>'''
        (out / f"{p['slug']}.html").write_text(
            page(p["title"], body, "../", "work", p.get("summary", ""), "page-case"), encoding="utf-8")

    # Old per-edition EA pages now live as sections of one page
    for old, anchor in REDIRECTS.items():
        target = f"ea-sports-fc.html#{anchor}"
        (out / f"{old}.html").write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Moved</title>
<meta name="robots" content="noindex"><link rel="canonical" href="https://adriannovell.com/work/ea-sports-fc.html">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace("{target}")</script></head>
<body><a href="{target}">This page moved here.</a></body></html>
''', encoding="utf-8")

    # Standalone pages (method, talks, consulting)
    for slug in ("method", "talks", "consulting"):
        p = pages[slug]
        body = f'''<article class="doc">
  <header class="wrap doc-hero"><p class="label">{html.escape(p.get("kicker", ""))}</p>
  <h1>{html.escape(p["title"])}</h1><p class="lede">{html.escape(p.get("summary", ""))}</p></header>
  <div class="wrap"><div class="prose">{expand(p["body"], "")}</div></div>
</article>'''
        (ROOT / f"{slug}.html").write_text(
            page(p["title"], body, "", slug, p.get("summary", "")), encoding="utf-8")

    # Home
    home = pages["home"]
    sections = ""
    cats = {k: (label, years) for k, label, years in CATEGORIES}
    for n, (tier, note, keys) in enumerate(TIERS, 1):
        sections += f'''<div class="tier-head"><span class="tier-num">0{n}</span><h2>{tier}</h2><span class="label">{note}</span></div>'''
        for key in keys:
            label, years = cats[key]
            cards = "".join(card(p, "") for p in projects if p.get("category") == key)
            sections += f'''<section class="work-group">
  <div class="group-head"><h3>{label}</h3><span class="label">{years}</span></div>
  <div class="grid grid-{key}">{cards}</div>
</section>'''
    hero_video = ""
    if asset_exists("media/hero.mp4"):
        poster = ' poster="media/hero.jpg"' if asset_exists("media/hero.jpg") else ""
        webm = '<source src="media/hero.webm" type="video/webm">' if asset_exists("media/hero.webm") else ""
        hero_video = f'<video class="hero-video" autoplay muted loop playsinline preload="auto"{poster} aria-hidden="true"><source src="media/hero.mp4" type="video/mp4">{webm}</video>'
    body = expand(home["body"], "").replace("{{HERO_VIDEO}}", hero_video).replace("{{WORK}}", sections)
    home_html = page("", body, "", "", "", "page-home")

    # Intro prototype on a hidden test page (always plays; live version will play once per visit)
    intro_head = """<meta name="robots" content="noindex">
<script>(function(){var d=document.documentElement,q=location.search.indexOf('once')>-1,seen=false;try{seen=q&&sessionStorage.getItem('an-intro')}catch(e){}if(!seen&&!matchMedia('(prefers-reduced-motion: reduce)').matches)d.classList.add('intro')})()</script>
"""
    intro_markup = """<div id="intro" aria-hidden="true"><div class="intro-stage">
<svg class="intro-mark" viewBox="0 0 110 72"><g class="lt">
<path class="st" pathLength="1" d="M15 58 L30 14"/><path class="st" pathLength="1" d="M45 58 L30 14"/>
<path class="st" pathLength="1" d="M20.5 42 L39.5 42"/><path class="st" pathLength="1" d="M60 58 L60 14"/>
<path class="st" pathLength="1" d="M60 14 L95 58"/><path class="st" pathLength="1" d="M95 58 L95 14"/></g>
<path class="fr" pathLength="1" d="M5.5 4 H104.5 V68 H5.5 Z"/></svg></div></div>
"""
    def with_intro(h, head):
        h = h.replace("<head>", "<head>\n" + head, 1)
        h = h.replace('<a class="skip"', intro_markup + '<a class="skip"', 1)
        return h.replace("</body>", '<script src="assets/intro.js"></script>\n</body>', 1)
    # Live home: plays once per visit
    live_head = intro_head.replace('<meta name="robots" content="noindex">\n', "").replace("q=location.search.indexOf('once')>-1", "q=true")
    (ROOT / "index.html").write_text(with_intro(home_html, live_head), encoding="utf-8")
    # Test page: always plays
    (ROOT / "intro-test.html").write_text(with_intro(home_html, intro_head), encoding="utf-8")

    missing = sorted(set(re.findall(r'<code>(images/[^<]+)</code>',
                                    "".join(f.read_text() for f in ROOT.glob("**/*.html")
                                            if "src" not in f.parts))))
    print(f"Built {len(projects)} projects + 4 pages. Images still to add: {len(missing)}")


if __name__ == "__main__":
    build()
