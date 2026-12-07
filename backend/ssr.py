import os
import json
from html import escape as E
from urllib.parse import urlsplit, parse_qs, urlencode
from core import db, SITE_URL, PATH_TO_PAGE
from routes_public import get_site, public_page, public_note, list_notes

SCRIPTS = [s for s in os.environ.get("SSR_SCRIPT_TAGS", "").split(",") if s]
KIND_LABEL = {"article": "Article", "photo_essay": "Photo essay", "interview": "Interview", "workshop_reflection": "Workshop reflection", "resource": "Resource"}


def a(o, k, d=""):
    return (o or {}).get(k) or d


def picture(m, cls="", eager=False, sizes="(min-width: 1024px) 60vw, 100vw"):
    if not m:
        return ""
    srcset = ", ".join(f"{s['url']} {s['w']}w" for s in m["srcs"])
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img src="{E(m["src"])}" srcset="{E(srcset)}" sizes="{sizes}" width="{m["width"]}" height="{m["height"]}" alt="{E(m["alt"])}" class="{cls}" {load}>'


def author_ld(name, site):
    """A Field Note's author: the organisation itself when it is written by USP ("USP India", "the USP team"),
    else the person who wrote it."""
    name = (name or "").strip() or site["site_name"]
    org = {site["site_name"].lower(), (site.get("full_name") or "").lower()}
    if name.lower() in org or "team" in name.lower() or name.lower().startswith("usp"):
        return {"@type": "Organization", "name": name, "url": SITE_URL + "/"}
    return {"@type": "Person", "name": name}


def preload_image(m, sizes):
    """Start downloading a photo the finished page shows first, with the same sizes as its <img> there (so the
    browser picks the same file and uses this download)."""
    if not m or not m.get("srcs"):
        return ""
    srcset = ", ".join(f"{x['url']} {x['w']}w" for x in m["srcs"])
    return f'<link rel="preload" as="image" imagesrcset="{E(srcset)}" imagesizes="{E(sizes)}" fetchpriority="high">'


def figure(ref, eager=False, sizes=None):
    m = (ref or {}).get("media")
    if not m:
        return ""
    cap = a(ref, "caption") or m.get("caption")
    credit = m.get("credit")
    fc = f'<figcaption>{E(cap)}{(" — " + E(credit)) if credit else ""}</figcaption>' if cap or credit else ""
    orig = f'<p><a href="{E(m["original"]["src"])}">View the original photograph</a>{(" — edit: " + E(m["edit_note"])) if m.get("edit_note") else ""}</p>' if m.get("original") else ""
    return f"<figure>{picture(m, eager=eager, **({'sizes': sizes} if sizes else {}))}{fc}{orig}</figure>"


def buttons(items):
    return "".join(f'<a class="btn" href="{E(b["href"])}">{E(b["label"])}</a>' for b in items or [] if b.get("label"))


def note_list(items):
    if not items:
        return "<p>No Field Notes have been published yet.</p>"
    lis = "".join(f'<li><article><h3><a href="/field-notes/{E(n["slug"])}">{E(n["title"])}</a></h3><p>{E(n.get("standfirst") or "")}</p>'
                  f'<p><small>{E(KIND_LABEL.get(n.get("kind"), ""))} · {E(n.get("author") or "")} · <time datetime="{E((n.get("published_at") or "")[:10])}">{E((n.get("published_at") or "")[:10])}</time></small></p></article></li>' for n in items)
    return f"<ul>{lis}</ul>"


def hero_photo_sizes(key, d):
    """The `sizes` the finished page gives a hero's photo (frontend: Blocks.jsx Hero and the pages' own heroes), so the
    photo this page starts downloading is the very one the finished page shows; None when it shows no hero photo
    (the home page's design, for one, starts with words only: its hero photo is only used for sharing)."""
    layout = d.get("layout") or ""
    page = "" if layout == "image-hero" else key  # a hero added in the live editor looks the same on every page
    if page == "home" or (page == "about" and layout == "about-hero") or layout == "plain-hero":
        return None
    if layout == "split-hero":
        return "(min-width: 961px) 46vw, 100vw"
    if page == "theatre" and layout != "theatre-rehearsal-reference":
        return {"theatre-collage": "(min-width: 1440px) 560px, (min-width: 961px) 39vw, (min-width: 768px) 400px, 53vw", "theatre-split": "(min-width: 961px) 60vw, 100vw"}.get(layout, "(min-width: 1440px) 1240px, 90vw")
    return {"rakhigarhi": "(min-width: 1440px) 650px, (min-width: 761px) 50vw, 90vw", "workshops-learning": "96vw", "craft-livelihood": "(min-width: 1440px) 1240px, 92vw"}.get(page, "(min-width: 1240px) 1160px, 100vw")


def block(s, first, key=""):
    d, t = s["data"], s["type"]
    h = "h1" if first and t == "hero" else "h2"
    head = (f'<p>{E(a(d, "eyebrow"))}</p>' if a(d, "eyebrow") and t != "hero" else "") + (f'<{h}>{E(a(d, "heading"))}</{h}>' if a(d, "heading") else "") + (f'<p>{E(a(d, "subheading"))}</p>' if a(d, "subheading") else "")
    html = _block(s, d, t, h, head, key)
    # texts added to the section with the live editor ("Add a text"; already cleaned when saved)
    html += "".join(f"<div>{x['text_html']}</div>" for x in d.get("extras") or [] if isinstance(x, dict) and a(x, "text_html"))
    return f'<div id="{E(d["anchor"])}">{html}</div>' if a(d, "anchor") and html else html


def _block(s, d, t, h, head, key=""):
    if t == "hero":
        intro = "".join(f"<p>{E(x)}</p>" for x in a(d, "intro").split("\n\n") if x.strip())
        if d.get("intro_heading"):
            intro = f'<p>{E(d["intro_heading"])}</p>' + intro
        return f'<section><p>{E(a(d, "eyebrow"))}</p>{head}{intro}{buttons(d.get("buttons"))}{figure(d.get("image"), eager=bool(hero_photo_sizes(key, d)), sizes=hero_photo_sizes(key, d))}</section>'
    if t == "text":
        if d.get("layout") == "rakhigarhi-ambition-aligned" and "body_1_html" in d:
            boxes = "".join(f'<div>{a(d, f"body_{i}_html")}</div>' for i in range(1, 4))
            return f'<section>{head}{boxes}</section>'
        if d.get("layout") == "about-approach":
            values = "".join(f'<li>{E(a(value, "text"))}</li>' for value in d.get("values", []))
            return f'<section>{head}{a(d, "body_html")}<aside aria-label="Our principles"><ul>{values}</ul></aside></section>'
        if d.get("layout") == "theatre-production":
            link = buttons([{"href": d["link_href"], "label": d["link_label"]}]) if d.get("link_href") else ""
            return f'<section>{head}{a(d, "body_html")}{link}<p>{E(a(d, "question"))}</p>{a(d, "aside_html")}</section>'
        film = a(d, "film_url")
        film = f'<p><a href="{E(film)}">{E(a(d, "film_label") or "Watch An Excerpt")}</a></p>' if film.startswith(("/", "https://", "http://")) and not film.startswith("//") else ""
        return f'<section>{head}{a(d, "body_html")}{film}{("<p>" + E(d["aside"]) + "</p>") if a(d, "aside") else ""}</section>'
    if t == "image_text":
        if d.get("layout") == "theatre-archive":
            link = buttons([{"href": d["link_href"], "label": d["link_label"]}]) if d.get("link_href") else ""
            return f'<section>{head}{a(d, "body_html")}{figure(d.get("image"))}{link}</section>'
        return f'<section>{head}{a(d, "body_html")}{figure(d.get("image"))}</section>'
    if t == "image":
        return f"<section>{head}{figure(d.get('image'))}{a(d, 'body_html')}</section>"
    if t == "gallery":
        if d.get("layout") == "about-team":
            people = []
            for i, person in enumerate(d.get("items", [])):
                image = person.get("image") or {}
                portrait = figure(image) or f'<p>{E(a(image, "placeholder_label", "Photograph"))}</p>'
                people.append(f'<article data-testid="about-team-member-{i}">{portrait}<h3>{E(a(person, "name"))}</h3><p>{E(a(person, "intro"))}</p></article>')
            return f'<section>{head}{"".join(people)}</section>'
        return f'<section>{head}{"".join(figure(i.get("image")) for i in d.get("items", []))}</section>'
    if t == "quote" and d.get("approved"):
        return f'<section><blockquote><p>{E(a(d, "quote"))}</p><footer>{E(a(d, "attribution"))}</footer></blockquote></section>'
    if t == "video" and a(d, "url"):
        tr = f'<details><summary>Transcript</summary>{a(d, "transcript_html")}</details>' if a(d, "transcript_html") else ""
        return f'<section>{head}<p><a href="{E(d["url"])}">Watch the video{(": " + E(a(d, "caption"))) if a(d, "caption") else ""}</a></p>{tr}</section>'
    if t == "related_work":
        items = "".join(f'<li><a href="{E(i["href"])}">{E(i["title"])}{(": " + E(i["subtitle"])) if a(i, "subtitle") else ""}</a> — {E(a(i, "text"))}{figure(i.get("image"))}</li>' for i in d.get("items", []))
        return f'<section>{head}<p>{E(a(d, "intro"))}</p><ul>{items}</ul></section>'
    if t == "notes_feed":
        return f'<section>{head}{("<p>" + E(d["intro"]) + "</p>") if a(d, "intro") else ""}{note_list(s.get("notes"))}<p><a href="/field-notes">All Field Notes</a></p></section>'
    if t == "download":
        items = "".join(f'<li><a href="/api/media/{E(i["media"]["id"])}/file">{E(a(i, "label", "Download"))}</a></li>' for i in d.get("items", []) if i.get("media"))
        return f"<section>{head}<ul>{items}</ul></section>" if items else ""
    if t == "contact_invite":
        btns = [b for b in d.get("buttons") or [] if b.get("label")]
        links = buttons(btns) if btns else f'<a class="btn" href="{E(a(d, "href", "/connect"))}">{E(a(d, "button_label", "Connect with Us"))}</a>'
        return f'<section>{head}<p>{E(a(d, "text"))}</p>{links}</section>'
    if t == "contact_form":
        return f'<section>{head}<p>{E(a(d, "intro"))}</p><noscript><p>The enquiry form needs JavaScript to send. Please enable JavaScript.</p></noscript></section>'
    return ""


def sub_menu(c):
    links = "".join(f'<li><a href="{E(g["href"])}">{E(g["label"])}</a></li>' for g in c.get("children") or [])
    return f"<ul>{links}</ul>" if links else ""


def menu_html(menu):
    out = ""
    for i in menu:
        kids = "".join(f'<li><a href="{E(c["href"])}">{E(c["label"])}</a>{sub_menu(c)}</li>' for c in i.get("children", []))
        out += f'<li><a href="{E(i["href"])}">{E(i["label"])}</a>{f"<ul>{kids}</ul>" if kids else ""}</li>'
    return out


# Public Sans is served by the site itself (frontend/public/fonts/v1, SIL Open Font License): one variable font file for
# every weight (the same file Google Fonts sent), without first connecting to Google. Also in frontend/public/index.html.
FONT_PRELOAD = ('<link rel="preload" href="/fonts/v1/public-sans-latin-normal.woff2" as="font" type="font/woff2" crossorigin>'
                '<style>@font-face {font-family:\"Public Sans\";font-style:normal;font-weight:100 900;font-display:swap;src:url(\"/fonts/v1/public-sans-latin-normal.woff2\") format(\"woff2\");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}@font-face {font-family:\"Public Sans\";font-style:italic;font-weight:100 900;font-display:swap;src:url(\"/fonts/v1/public-sans-latin-italic.woff2\") format(\"woff2\");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}@font-face {font-family:\"Public Sans\";font-style:normal;font-weight:100 900;font-display:swap;src:url(\"/fonts/v1/public-sans-latin-ext-normal.woff2\") format(\"woff2\");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}@font-face {font-family:\"Public Sans\";font-style:italic;font-weight:100 900;font-display:swap;src:url(\"/fonts/v1/public-sans-latin-ext-italic.woff2\") format(\"woff2\");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}</style>')


def tracking_head(site):
    """Search-console ownership codes and the Google tag (Google Analytics 4), from Admin → SEO & Sharing.
    The Google tag loads once the page has finished loading (or at the first tap or scroll), so it never slows the
    page down; it is left out for logged-in editors and in the live editor's preview."""
    t = site.get("tracking") or {}
    out = ""
    if t.get("google_verification"):
        out += f'<meta name="google-site-verification" content="{E(t["google_verification"])}">'
    if t.get("bing_verification"):
        out += f'<meta name="msvalidate.01" content="{E(t["bing_verification"])}">'
    ga = t.get("ga4_id") or ""
    if ga:
        out += (f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","{E(ga)}");'
                f'(function(){{if(/(^|; )csrf_token=/.test(document.cookie)||/[?&](edit|editor-preview)\b/.test(location.search))return;var done=0;'
                f'function load(){{if(done)return;done=1;var s=document.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtag/js?id={E(ga)}";document.head.appendChild(s);}}'
                f'if(document.readyState==="complete")setTimeout(load,1);else addEventListener("load",function(){{setTimeout(load,1)}});'
                f'["pointerdown","keydown","scroll"].forEach(function(e){{addEventListener(e,load,{{once:true,passive:true}})}});}})();</script>')
    return out


def initial_data(items):
    """The page's data for the site's script, so it can draw the page without asking the server again."""
    data = json.dumps(items, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return f'<script id="usp-initial" type="application/json">{data}</script>'


def first_image(obj):
    """The first photo in a page's content (for its sharing preview when none is chosen)."""
    if isinstance(obj, dict):
        m = obj.get("media")
        if isinstance(m, dict) and m.get("kind") == "image" and m.get("src"):
            return m
        for v in obj.values():
            found = first_image(v)
            if found:
                return found
    elif isinstance(obj, list):
        for v in obj:
            found = first_image(v)
            if found:
                return found
    return None


def doc(site, title, desc, canonical, body, jsonld, noindex=False, og_image=None, og_type="website", keywords="", extra_head="", initial=None):
    th = site["theme"]
    c = th["colors"]
    robots = "noindex, nofollow" if noindex or not site.get("indexing_enabled") else "index, follow"
    css = ";".join(f"--c-{k}:{v}" for k, v in c.items())
    og_image = og_image or site.get("default_share") or site.get("logo")
    og_img = (f'<meta property="og:image" content="{SITE_URL}{og_image["src"]}"><meta property="og:image:alt" content="{E(og_image.get("alt") or title)}">'
              + (f'<meta property="og:image:width" content="{og_image["width"]}"><meta property="og:image:height" content="{og_image["height"]}">' if og_image.get("width") and og_image.get("height") else "")) if og_image else ""
    discover = ('<link rel="ard" href="/.well-known/ard.json"><link rel="alternate" type="text/markdown" href="/llms.txt" title="Summary for AI assistants">' if site.get("indexing_enabled") else "")
    fav = f'<link rel="icon" href="{site["favicon"]["src"]}">' if site.get("favicon") else ""
    ld = json.dumps(jsonld, ensure_ascii=False).replace("<", "\\u003c")  # (no "</script>" can end it early)
    # if the site's script can't load, show this plain version straight away (see "booting" below)
    # fetchpriority: the site's script draws the page, so it comes before photos further down (browsers give scripts
    # loaded with "defer" a low priority by default)
    scripts = "".join(f'<script defer fetchpriority="high" src="{s}" onerror="document.documentElement.classList.remove(\'booting\')"></script>' for s in SCRIPTS)
    footer = f'<footer><p>{E(site.get("footer_text") or "")}</p><details><summary>Privacy</summary>{site.get("privacy_html") or ""}</details></footer>'
    # (The finished page appears at once, without a fade: browsers count a page as shown only once a fade-in has
    # finished, which would make it seem a third of a second slower to visitors' browsers and to Google.)
    # Visitors with JavaScript never see this plain version: html.booting keeps the page hidden until the site
    # has drawn the finished page (frontend/src/lib/boot.js), even on a slow connection, and keeps its photos
    # from downloading (only the hero photo does, in the size the finished page shows it). It is shown at once if
    # the site's script fails to load, and after 15 s whatever happens. Search engines and visitors without
    # JavaScript read it as before.
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{E(canonical)}"><meta name="robots" content="{robots}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{E(canonical)}"><meta property="og:type" content="{og_type}"><meta property="og:site_name" content="{E(site["site_name"])}">{og_img}
<meta property="og:locale" content="en_IN"><meta name="twitter:card" content="{'summary_large_image' if og_image else 'summary'}"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}">{('<meta name="twitter:image" content="' + SITE_URL + og_image["src"] + '">') if og_image else ""}{('<meta name="keywords" content="' + E(keywords) + '">') if keywords else ""}{extra_head}{fav}{discover}{tracking_head(site)}
{FONT_PRELOAD}
<script>document.documentElement.classList.add("booting");setTimeout(function(){{document.documentElement.classList.remove("booting")}},15000)</script>
<style>html.booting #root{{opacity:0}}html.booting .ssr{{display:none}}:root{{{css}}}body{{background:var(--c-background);color:var(--c-text);margin:0}}.ssr{{font-family:'Public Sans',sans-serif;font-weight:300;font-size:18px;line-height:1.6;max-width:1240px;margin:0 auto;padding:0 24px}}.ssr h1,.ssr h2,.ssr h3{{font-weight:300}}.ssr img{{max-width:100%;height:auto}}.ssr a{{color:var(--c-green)}}</style>
<script type="application/ld+json">{ld}</script></head>
<body><div id="root"><div class="ssr"><a href="#main">Skip to content</a><header><p><a href="/">{E(site["site_name"])} — {E(site.get("full_name") or "")}</a></p><nav aria-label="Main"><ul>{menu_html(site["menus"]["main"])}</ul></nav></header>
<main id="main">{body}</main>{footer}</div></div>{initial_data(initial) if initial else ""}{scripts}</body></html>"""


def org_ld(site, geo=None):
    geo = geo or {}
    o = {"@type": "NGO", "@id": f"{SITE_URL}/#org", "name": site["site_name"], "alternateName": site.get("full_name"), "url": SITE_URL + "/"}
    if geo.get("org_description") or site.get("tagline"):
        o["description"] = geo.get("org_description") or site.get("tagline")
    if geo.get("area_served"):
        o["areaServed"] = geo["area_served"]
    if geo.get("founded"):
        o["foundingDate"] = geo["founded"]
    contact = site.get("contact") or {}
    if contact.get("email"):
        o["email"] = contact["email"]
    if contact.get("phone"):
        o["telephone"] = contact["phone"]
    if contact.get("address"):
        o["address"] = {"@type": "PostalAddress", "streetAddress": contact["address"].replace("\n", ", "), "addressCountry": "IN"}
    if site.get("logo"):
        o["logo"] = SITE_URL + site["logo"]["src"]
    links = [s["url"] for s in site.get("social") or []]
    if links:
        o["sameAs"] = links
    return o


def faq_ld(faq):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in faq]} if faq else None


def geo_html(seo):
    """Plain-language summary and Q&A — what AI answer engines read first."""
    out = ""
    if seo.get("summary"):
        out += f'<section aria-label="Summary"><h2>In brief</h2><p>{E(seo["summary"])}</p></section>'
    if seo.get("faq"):
        out += "<section><h2>Questions and answers</h2>" + "".join(f"<h3>{E(f['q'])}</h3><p>{E(f['a'])}</p>" for f in seo["faq"]) + "</section>"
    return out


def place_ld(seo):
    return {"@type": "Place", "name": seo["place"]} if seo.get("place") else None


def crumbs(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE_URL + p} for i, (n, p) in enumerate(items)]}


def crumb_trail(path, title):
    trail = [("Home", "/")]
    if path.startswith("/field-notes/"):
        trail.append(("Field Notes", "/field-notes"))
    if path != "/":
        trail.append((title, path))
    return trail


def crumb_html(trail):
    if len(trail) < 2:
        return ""
    return '<nav aria-label="Breadcrumb"><ol>' + "".join(f'<li><a href="{p}">{E(n)}</a></li>' for n, p in trail) + "</ol></nav>"


async def share_image(seo, site, fallback=None):
    from core import resolve_media_tree
    if seo.get("share_media_id"):
        r = await resolve_media_tree({"media_id": seo["share_media_id"]})
        if r.get("media"):
            return r["media"]
    return fallback or None


async def not_found(site):
    body = '<h1>Page not found</h1><p>This address does not exist on the USP India website.</p><p><a href="/">Go to Home</a> · <a href="/field-notes">Read Field Notes</a></p>'
    return 404, doc(site, f"Page not found — {site['site_name']}", "Page not found.", SITE_URL + "/404", body, {"@context": "https://schema.org", "@graph": [org_ld(site)]}, noindex=True), {}


async def render(raw_path):
    parts = urlsplit(raw_path)
    path = parts.path.rstrip("/") or "/"
    qs = {k: v[0] for k, v in parse_qs(parts.query).items()}
    site = await get_site()
    geo = ((await db.settings.find_one({"key": "site"}, {"_id": 0, "geo": 1})) or {}).get("geo") or {}
    r = await db.redirects.find_one({"from_path": path}, {"_id": 0})
    if r:
        return 301, "", {"Location": r["to_path"]}
    if path != (parts.path or "/"):
        return 301, "", {"Location": path + (("?" + parts.query) if parts.query else "")}
    key = PATH_TO_PAGE.get(path)
    if key:
        p = await public_page(key)
        if not p:
            return await not_found(site)
        c = p["content"]
        seo = c["seo"]
        title = seo.get("title") or (f"{c['title']} — {site['site_name']}" if key != "home" else f"{site['site_name']} — {site.get('full_name')}")
        canonical = seo.get("canonical") or (SITE_URL + (path if path != "/" else "/"))
        trail = crumb_trail(path, c["title"])
        body = "".join(block(s, i == 0, key) for i, s in enumerate(c["sections"])) + geo_html(seo)
        if "<h1" not in body:  # every page has one main heading (the page's own title when its first section has none)
            body = f"<h1>{E(c['title'])}</h1>" + body
        hero_img = next((s["data"]["image"]["media"] for s in c["sections"] if s["type"] == "hero" and (s["data"].get("image") or {}).get("media")), None)
        graph = [org_ld(site, geo), {"@type": "WebSite", "@id": f"{SITE_URL}/#website", "url": SITE_URL + "/", "name": site["site_name"],
                                     "alternateName": site.get("full_name"), "inLanguage": "en-IN", "publisher": {"@id": f"{SITE_URL}/#org"}}]
        ptype = {"about": "AboutPage", "connect": "ContactPage", "field-notes": "CollectionPage"}.get(key, "WebPage")
        webpage = {"@type": ptype, "@id": canonical + "#webpage", "url": canonical, "name": title, "description": seo.get("description", ""), "inLanguage": "en-IN",
                   "dateModified": p["updated_at"], "isPartOf": {"@id": f"{SITE_URL}/#website"}, "about": {"@id": f"{SITE_URL}/#org"}}
        if seo.get("summary"):
            webpage["abstract"] = seo["summary"]
        if seo.get("keywords"):
            webpage["keywords"] = seo["keywords"]
        if place_ld(seo):
            webpage["contentLocation"] = place_ld(seo)
        graph.append(webpage)
        if faq_ld(seo.get("faq")):
            graph.append(faq_ld(seo["faq"]))
        if len(trail) > 1:
            graph.append(crumbs(trail))
        notes_initial, preload = None, ""
        if key == "field-notes":
            listing = await list_notes(qs.get("q", ""), qs.get("category", ""), qs.get("tag", ""), int(qs.get("page", "1") or 1) if qs.get("page", "1").isdigit() else 1)
            body += "<section><h2>All Field Notes</h2>" + note_list(listing["items"])
            nav = []
            for n in range(1, listing["pages"] + 1):
                q = urlencode({k: v for k, v in {**qs, "page": n}.items() if v})
                nav.append(f'<a href="/field-notes?{q}">Page {n}</a>')
            body += f'<nav aria-label="Pagination">{" ".join(nav)}</nav></section>'
            if qs.get("q") or qs.get("category") or qs.get("tag"):
                seo = {**seo, "noindex": True}
            elif listing["page"] == 1:
                # the full list comes with the page (no second request), and the latest note's photo, which is the
                # first thing on the page, starts downloading straight away (same sizes as NoteReader.jsx SIZES.stripFirst)
                notes_initial = listing
                cover = (listing["items"] or [{}])[0].get("cover") or {}
                preload = preload_image(cover, "(min-width: 1440px) 270px, (min-width: 761px) 19vw, 92vw")
        # a photo added to the first section with the live editor ("Add a photo") is drawn straight away by the
        # finished page (Blocks.jsx SectionExtras, same sizes): it starts downloading with the page
        first_extra = next((x["image"]["media"] for x in ((c["sections"] or [{}])[0].get("data") or {}).get("extras") or []
                            if isinstance(x, dict) and isinstance(x.get("image"), dict) and x["image"].get("media")), None)
        if first_extra and not preload:
            preload = preload_image(first_extra, "(min-width: 1200px) 40vw, 100vw")
        og = await share_image(seo, site, hero_img or first_image(c["sections"]) or site.get("default_share"))
        initial = {"/public/site": site, f"/public/pages/{key}": p}
        if notes_initial:
            initial["/public/notes"] = notes_initial
        return 200, doc(site, title, seo.get("description", ""), canonical, body, {"@context": "https://schema.org", "@graph": graph}, seo.get("noindex"), og,
                        keywords=seo.get("keywords", ""), extra_head=preload, initial=initial), {}
    if path.startswith("/field-notes/") and path.count("/") == 2:
        slug = path.split("/")[2]
        n = await public_note(slug)
        if not n:
            return await not_found(site)
        note = n["note"]
        seo = note["seo"]
        title = seo.get("title") or f"{note['title']} — {site['site_name']}"
        canonical = seo.get("canonical") or f"{SITE_URL}/field-notes/{slug}"
        trail = crumb_trail(path, note["title"])
        cover = (note.get("cover") or {}).get("media")
        refs = "".join(f"<li>{E(a(r, 'text'))}{(' — <a href=' + chr(34) + E(r['url']) + chr(34) + '>source</a>') if a(r, 'url') else ''}</li>" for r in note.get("references", []))
        dls = "".join(f'<li><a href="/api/media/{d["media"]["id"]}/file">{E(a(d, "label", "Download"))}</a></li>' for d in note.get("downloads", []))
        body = (f'<article><header><p>{E(KIND_LABEL.get(note.get("kind"), ""))} · {E(note.get("category") or "")}</p><h1>{E(note["title"])}</h1>'
                f'<p>{E(note.get("standfirst") or "")}</p><p>By {E(note.get("author") or "")} · Published <time datetime="{n["published_at"][:10]}">{n["published_at"][:10]}</time>'
                f' · Updated <time datetime="{n["updated_at"][:10]}">{n["updated_at"][:10]}</time></p></header>{figure(note.get("cover"), eager=True, sizes="(min-width: 1240px) 1100px, 100vw")}'
                f'{note.get("body_html", "")}{("<p>Credits: " + E(note["credits"]) + "</p>") if note.get("credits") else ""}'
                f'{("<section><h2>References</h2><ol>" + refs + "</ol></section>") if refs else ""}{("<section><h2>Downloads</h2><ul>" + dls + "</ul></section>") if dls else ""}{geo_html(seo)}</article>'
                f'<section><h2>Related Field Notes</h2>{note_list(n["related"])}</section>')
        art = {"@type": "BlogPosting", "headline": note["title"], "description": seo.get("description") or note.get("standfirst", ""), "datePublished": n["published_at"],
               "dateModified": n["updated_at"], "author": author_ld(note.get("author"), site),
               "publisher": {"@id": f"{SITE_URL}/#org"}, "mainEntityOfPage": canonical, "inLanguage": "en-IN", "isPartOf": {"@id": f"{SITE_URL}/#website"}}
        if note.get("category"):
            art["articleSection"] = note["category"]
        kw = seo.get("keywords") or ", ".join(note.get("tags") or [])
        if kw:
            art["keywords"] = kw
        if seo.get("summary"):
            art["abstract"] = seo["summary"]
        if place_ld(seo):
            art["contentLocation"] = place_ld(seo)
        if cover:
            art["image"] = {"@type": "ImageObject", "url": SITE_URL + cover["src"], "width": cover["width"], "height": cover["height"], "caption": cover.get("caption")}
        og = await share_image(seo, site, cover or first_image(note) or site.get("default_share"))
        graph = [org_ld(site, geo), art, crumbs(trail)] + ([faq_ld(seo["faq"])] if seo.get("faq") else [])
        times = f'<meta property="article:published_time" content="{E(n["published_at"])}"><meta property="article:modified_time" content="{E(n["updated_at"])}">'
        return 200, doc(site, title, seo.get("description") or note.get("standfirst", ""), canonical, body,
                        {"@context": "https://schema.org", "@graph": graph}, seo.get("noindex"), og, "article", keywords=kw, extra_head=times,
                        initial={"/public/site": site, f"/public/notes/{slug}": n}), {}
    return await not_found(site)
