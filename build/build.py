# -*- coding: utf-8 -*-
"""Corporate B2B site generator for Poonam Traders. Run: python3 build2.py"""
import os, re, json, html, shutil, urllib.parse
import datetime, hashlib
from images import variants
from data import (C, px, REGION, BIZ, PROMISES, STEPS, MATERIALS, MAT, INDUSTRIES, LOCATIONS, HOME, HOME_FAQ,
                  RATES_UPDATED, RATES_SAMPLE, RATES, LEADERS, VALUES, STORY, MVG, PILLARS, POSTS, MARKET, ROOT, PAGESEO, NAV, CUSTOM_PAGES, IND)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "_site")
D = C["domain"]; E = html.escape
BIZ_ID = D + "/#business"
TODAY = datetime.date.today().isoformat()
MAPQ = urllib.parse.quote("Poonam Traders, Ramshyam Building, Road No 10, Udhna, Surat 394210")
MAPS = "https://www.google.com/maps/search/?api=1&query=" + MAPQ
MAP_EMBED = f"https://maps.google.com/maps?q={MAPQ}&z=15&output=embed"
TEL = C["phone_tel"]; PH = C["phone_display"]; WA = C["whatsapp"]

def wa(text="Hello Poonam Traders, we have industrial scrap to sell. Please share your rate."):
    return f"https://wa.me/{WA}?text=" + urllib.parse.quote(text)

def _min_css(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css)
    return css.replace(";}", "}").strip()
CSS_MIN = _min_css(open(os.path.join(ROOT, "assets", "style.css"), encoding="utf-8").read()).replace("url(fonts/", "url(/assets/fonts/")
CSSV = hashlib.md5(CSS_MIN.encode()).hexdigest()[:8]

# ---------- SEO text helpers ----------
B = " | Poonam Traders"
def fit(options, limit):
    """First option within the limit (Google shows about 60 title and 155 description characters)."""
    for o in options:
        if len(o) <= limit: return o
    return options[-1]
MAT_META = {  # default title and meta per material page; each can be overridden in the CMS
 "ferrous-scrap": ("Ferrous Scrap Buyer in Surat, South Gujarat" + B,
   "We buy HMS, MS turnings, CRC cuttings, cast iron and old machinery from factories and sites in South Gujarat. Rates by grade, GST bill, bank payment."),
 "non-ferrous-scrap": ("Copper, Brass & Aluminium Scrap Buyer Surat" + B,
   "Copper, brass, aluminium and stainless steel scrap from plants across South Gujarat. Each grade weighed and paid separately. GST bill, bank payment."),
 "paper-scrap": ("Paper & Corrugated Box Scrap Buyer in Surat" + B,
   "We buy corrugated boxes, kraft paper, cores and office records from warehouses and packaging units. Bins or scheduled bale collection in South Gujarat."),
 "plastic-scrap": ("Industrial Plastic Scrap Buyer in Surat" + B,
   "HDPE, LDPE film, PP, drums, crates and moulding rejects from chemical, textile and FMCG units. Clean, sorted plastic is rated by polymer. GST bill."),
 "e-waste-battery-scrap": ("E-waste & Battery Scrap Buyer in Surat" + B,
   "Old computers, servers, UPS, panels, cables and lead acid batteries from offices and plants in South Gujarat. Data bearing items handled as you instruct."),
 "plant-dismantling": ("Factory & Plant Dismantling in Surat" + B,
   "Complete clearance of closed units, sheds, process lines and machinery in South Gujarat. One price for the lot, safe dismantling, clean site handover."),
}

# ---------- images (free Pexels photos, self hosted at build time) ----------
PEX = {"hero": 39839890, "yard": 29693630, "truck": 13682408, "inspect": 37367055, "paper": 2058495,
       "iron": 6156586, "cast": 6156586, "lead": 30789632, "copper": 5279317, "aluminium": 6591428, "plastic": 27312908,
       "ewaste": 7598913, "battery": 6473244, "appliance": 11229452, "hdpe": 27312908, "pp": 27312908}
ALIAS = {"cardboard": "cardboard-pile"}
def is_path(key): return "/" in key or "." in key
def img(key, alt, root="", w=1000, h=667, eager=False, cls="", sizes=None, lazy=True, budget=1.0):
    """Image tag. Pexels photos are self hosted as WebP with srcset (see images.py).
    eager=True: LCP image (fetchpriority high). lazy=False: above the fold, not lazy."""
    key = ALIAS.get(key, key)
    load = 'fetchpriority="high"' if eager else ('loading="lazy"' if lazy else "")
    c = f' class="{cls}"' if cls else ""
    if is_path(key):
        src = key if key.startswith("http") else root + key.lstrip("/")
        return f'<img{c} src="{src}" alt="{E(alt)}" width="{w}" height="{h}" {load} decoding="async">'
    fb = f"{root}assets/img/{key}.webp"
    if key in PEX:
        vs = variants(PEX[key], os.path.join(OUT, "assets", "img", "p"), budget)
        if vs:
            srcset = ", ".join(f"/assets/img/p/{n} {vw}w" for vw, n in vs)
            src = next((n for vw, n in vs if vw >= min(w, 960)), vs[-1][1])
            sz = sizes or f"(min-width: 1000px) {min(w, 900)}px, 100vw"
            return (f'<img{c} src="/assets/img/p/{src}" srcset="{srcset}" sizes="{sz}" alt="{E(alt)}" '
                    f'width="{w}" height="{h}" {load} decoding="async">')
        return (f'<img{c} src="{px(PEX[key], w)}" alt="{E(alt)}" width="{w}" height="{h}" {load} decoding="async" '
                f'onerror="this.onerror=null;this.src=\'{fb}\'">')
    return f'<img{c} src="{fb}" alt="{E(alt)}" width="{w}" height="{h}" {load} decoding="async">'
def abs_img(key):
    key = ALIAS.get(key, key)
    if is_path(key): return key if key.startswith("http") else f"{D}/{key.lstrip('/')}"
    return f"{D}/assets/img/{key}.webp"

# ---------- icons ----------
I = {
 "phone": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg>',
 "wa": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.8-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.6.3-.2.2-.8.8-.8 2s.8 2.3 1 2.5c.1.2 1.6 2.5 4 3.5 1.5.6 2 .7 2.8.6.4-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.1-1.2l-.4-.2z"/></svg>',
 "pin": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>',
 "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M5 12h14M13 6l6 6-6 6"/></svg>',
 "check": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" d="m5 12.5 4.5 4.5L19 7.5"/></svg>',
 "clock": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm1 10.6 3.2 1.9-.8 1.3L11 13V7h2z"/></svg>',
}
P_ICO = [  # promise icons: invoice, scale, bank, truck
 '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" d="M6 3h9l4 4v14H6zM14 3v5h5M9 12h7M9 16h7"/></svg>',
 '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M12 4v16M5 20h14M4 8h16M7 8l-3 6a3 3 0 0 0 6 0zM17 8l-3 6a3 3 0 0 0 6 0z"/></svg>',
 '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M3 10 12 4l9 6M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18"/></svg>',
 '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" d="M2 6h12v10H2zM14 9h4l4 4v3h-8z"/><circle cx="6" cy="17.5" r="2" fill="#fff" stroke="currentColor" stroke-width="1.8"/><circle cx="17.5" cy="17.5" r="2" fill="#fff" stroke="currentColor" stroke-width="1.8"/></svg>',
]

# ---------- logo ----------
MARK = ('<svg class="mark" viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="24" fill="#16a34a"/>'
        '<path fill="#fff" d="M14.14 22.19 18.58 22.16V23.53Q18.58 24.98 19.32 25.73Q20.07 26.47 21.58 26.47Q22.51 26.47 23.30 26.13Q24.1 25.79 24.31 25.42L25.15 28.61Q24.59 29.20 23.41 29.65Q22.24 30.10 20.69 30.10Q18.92 30.10 17.43 29.49Q15.94 28.89 15.04 27.48Q14.14 26.07 14.14 23.65ZM18.58 22.6H14.14V21.42Q14.14 20.77 13.93 20.32Q13.71 19.87 12.90 19.87H12.25Q12.13 19.62 12.04 19.25Q11.94 18.88 11.94 18.53Q11.94 17.36 12.70 16.80Q13.46 16.24 14.70 16.24Q16.50 16.24 17.54 17.28Q18.58 18.32 18.58 20.55ZM28.56 18.13V35.0Q28.22 35.12 27.64 35.18Q27.07 35.24 26.51 35.24Q25.37 35.24 24.75 34.81Q24.13 34.38 24.13 33.32V16.49Q24.50 16.36 25.04 16.30Q25.58 16.24 26.14 16.24Q27.29 16.24 27.92 16.66Q28.56 17.08 28.56 18.13Z"/>'
        '<path fill="#1a1a1a" d="M37.60 36.15Q35.89 36.15 34.88 35.73Q33.86 35.31 33.41 34.34Q32.95 33.37 32.95 31.72L32.97 22.77H36.16L36.14 31.82Q36.14 32.52 36.51 32.89Q36.88 33.26 37.59 33.26H39.03V36.15ZM31.43 28.02V25.51H39.03V28.02Z"/></svg>')
def logo(root=""):
    return f'<a class="logo" href="{root}index.html">{MARK}<span><b>Poonam Traders</b></span></a>'

# ---------- schema ----------
def org_ld():
    o = {"@type": ["LocalBusiness", "RecyclingCenter"], "@id": BIZ_ID, "name": "Poonam Traders",
         "description": f"Industrial scrap buyer serving factories and companies across {REGION}: ferrous, non ferrous, paper, plastic, e-waste and plant dismantling.",
         "url": D + "/", "logo": D + "/assets/logo.svg", "image": D + "/assets/og-image.png", "telephone": TEL,
         "address": {"@type": "PostalAddress", "streetAddress": C["street"], "addressLocality": "Surat", "addressRegion": "Gujarat", "postalCode": C["postcode"], "addressCountry": "IN"},
         "areaServed": [{"@type": "City", "name": l["city"]} for l in LOCATIONS] + [{"@type": "AdministrativeArea", "name": REGION}],
         "openingHours": C["hours_schema"], "priceRange": "Rates per kg by grade",
         "hasMap": MAPS, "knowsAbout": [m["name"] for m in MATERIALS]}
    if BIZ["gst"]: o["taxID"] = BIZ["gst"]
    if BIZ["since"]: o["foundingDate"] = BIZ["since"]
    return o
def crumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": D + "/" + u} for i, (n, u) in enumerate(items)]}
def faq_ld(faqs):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
def ld(*objs):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [org_ld(), *objs]}, ensure_ascii=False) + "</script>"

# ---------- layout ----------
NAV_OLD = [("Materials", "materials.html"), ("Industries", "industries.html"), ("Service areas", "service-areas.html"),
       ("Scrap rates", "scrap-rates.html"), ("Blog", "blog.html"), ("Who we are", "who-we-are.html"), ("Contact", "contact.html")]

GSC = f'<meta name="google-site-verification" content="{E(C["gsc"])}">\n' if C["gsc"] else ""
# GA4 loads after the page: on the first scroll, tap or key press, or 2.5 s after load.
# The page view is queued straight away, so it is still recorded when the script arrives.
GA = (f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","{C["ga"]}");'
      f'(function(){{var d=0,ev=["scroll","pointerdown","keydown","touchstart"];function l(){{if(d)return;d=1;ev.forEach(function(e){{removeEventListener(e,l,{{passive:true}})}});'
      f'var s=document.createElement("script");s.async=1;s.src="https://www.googletagmanager.com/gtag/js?id={C["ga"]}";document.head.appendChild(s)}}'
      f'ev.forEach(function(e){{addEventListener(e,l,{{passive:true,once:true}})}});addEventListener("load",function(){{setTimeout(l,2500)}})}})();</script>\n') if C["ga"] else ""

# ---------- per page SEO and schema overrides (Pages CMS: Page SEO and schema) ----------
PAGE_KEYS = {"home": "index.html", "materials": "materials.html", "scrap_rates": "scrap-rates.html", "service_areas": "service-areas.html",
             "industries": "industries.html", "who_we_are": "who-we-are.html", "contact": "contact.html", "blog": "blog.html", "brand": "brand.html"}
OVR = {}
for _k, _path in PAGE_KEYS.items():
    if isinstance(PAGESEO.get(_k), dict): OVR[_path] = PAGESEO[_k]
for _m in MATERIALS: OVR[_m["slug"] + ".html"] = _m.get("seo") or {}
for _l in LOCATIONS: OVR[f"industrial-scrap-buyer-{_l['slug']}.html"] = _l.get("seo") or {}
for _b in POSTS: OVR[f"blog/{_b['slug']}.html"] = _b.get("seo") or {}
for _i in IND: OVR[f"industry-{_i['slug']}.html"] = _i.get("seo") or {}
for _p in CUSTOM_PAGES: OVR[_p["slug"] + ".html"] = {k: _p.get(k) for k in ("seo_title", "seo_description", "og_image", "noindex", "schema", "structured_data")}
CUR = {"path": ""}

def custom_schema(raw, where):
    """Turns schema pasted in the CMS into JSON-LD script tags. Invalid JSON is skipped with a warning, so a typo never breaks the site."""
    if not raw or not str(raw).strip(): return ""
    txt = re.sub(r"(?is)</?script[^>]*>", "\n", str(raw)).strip()
    blocks, dec, i = [], json.JSONDecoder(), 0
    while i < len(txt):
        while i < len(txt) and txt[i] in " \t\r\n,": i += 1
        if i >= len(txt): break
        try:
            obj, i = dec.raw_decode(txt, i)
        except ValueError as e:
            print(f"WARNING: custom schema on {where} is not valid JSON, skipped ({e})"); return ""
        blocks.extend(obj if isinstance(obj, list) else [obj])
    return "".join('\n<script type="application/ld+json">' + json.dumps(b, ensure_ascii=False).replace("</", "<\\/") + "</script>" for b in blocks if isinstance(b, dict))

def _t(x): return (str(x).strip() if x is not None else "")
def _iso_minutes(m):
    try:
        m = int(float(m)); return f"PT{m // 60}H{m % 60}M" if m >= 60 else f"PT{m}M"
    except (TypeError, ValueError): return ""
def _abs(u):
    u = _t(u)
    if not u: return ""
    return u if u.startswith("http") else D + "/" + u.lstrip("/")

def builder_schema(blocks, url, where, existing=""):
    """Schema builder (Pages CMS): turns form blocks into JSON-LD. Incomplete blocks are skipped with a warning."""
    out = []
    for b in blocks or []:
        t = _t(b.get("type"))
        o = None
        if t == "faq":
            qs = [(_t(x.get("q")), _t(x.get("a"))) for x in b.get("items") or [] if _t(x.get("q")) and _t(x.get("a"))]
            if '"FAQPage"' in existing:
                print(f"WARNING: {where} already has FAQ schema from its FAQ section, schema builder FAQ skipped")
            elif qs:
                o = faq_ld(qs)
        elif t == "howto":
            steps = [x for x in b.get("steps") or [] if _t(x.get("text"))]
            if _t(b.get("name")) and steps:
                o = {"@type": "HowTo", "name": _t(b["name"]), "description": _t(b.get("description")),
                     "step": [{"@type": "HowToStep", "position": i + 1, "name": _t(x.get("name")) or f"Step {i + 1}", "text": _t(x.get("text"))} for i, x in enumerate(steps)]}
                if _iso_minutes(b.get("total_minutes")): o["totalTime"] = _iso_minutes(b.get("total_minutes"))
                if _abs(b.get("image")): o["image"] = _abs(b.get("image"))
        elif t == "service":
            if _t(b.get("name")):
                o = {"@type": "Service", "name": _t(b["name"]), "serviceType": _t(b.get("service_type")) or _t(b["name"]),
                     "description": _t(b.get("description")), "provider": {"@id": BIZ_ID}, "url": url,
                     "areaServed": [{"@type": "City", "name": _t(a)} for a in (b.get("areas") or []) if _t(a)] or [{"@type": "State", "name": "Gujarat"}]}
        elif t == "article":
            if _t(b.get("headline")):
                o = {"@type": _t(b.get("article_type")) or "Article", "headline": _t(b["headline"]), "description": _t(b.get("description")),
                     "mainEntityOfPage": url, "publisher": {"@id": BIZ_ID},
                     "author": {"@type": "Person", "name": _t(b["author"])} if _t(b.get("author")) else {"@id": BIZ_ID}}
                if _abs(b.get("image")): o["image"] = _abs(b.get("image"))
                if _t(b.get("date_published")): o["datePublished"] = _t(b.get("date_published"))[:10]
                if _t(b.get("date_modified")): o["dateModified"] = _t(b.get("date_modified"))[:10]
        elif t == "video":
            if _t(b.get("name")) and _abs(b.get("thumbnail")) and _t(b.get("upload_date")):
                o = {"@type": "VideoObject", "name": _t(b["name"]), "description": _t(b.get("description")) or _t(b["name"]),
                     "thumbnailUrl": _abs(b["thumbnail"]), "uploadDate": _t(b["upload_date"])[:10]}
                if _t(b.get("embed_url")): o["embedUrl"] = _t(b["embed_url"])
                if _t(b.get("content_url")): o["contentUrl"] = _t(b["content_url"])
                if _t(b.get("duration_seconds")):
                    try:
                        sec = int(float(b["duration_seconds"])); o["duration"] = f"PT{sec // 60}M{sec % 60}S"
                    except ValueError: pass
            else:
                print(f"WARNING: video schema on {where} needs a name, thumbnail and upload date, skipped")
        elif t == "webpage":
            o = {"@type": _t(b.get("page_type")) or "WebPage", "name": _t(b.get("name")), "description": _t(b.get("description")), "url": url}
            o = {k: v for k, v in o.items() if v}
        elif t == "custom":
            out.append(("raw", b.get("json")))
            continue
        if o: out.append(("obj", o))
    html_out = ""
    for kind, v in out:
        if kind == "raw":
            html_out += custom_schema(v, where)
        else:
            v = {"@context": "https://schema.org", **v}
            html_out += '\n<script type="application/ld+json">' + json.dumps(v, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    return html_out

def head(path, title, desc, schema, root="", og_img=None, og_type="website"):
    CUR["path"] = path
    o = OVR.get(path) or {}
    title = (o.get("seo_title") or "").strip() or title
    desc = (o.get("seo_description") or "").strip() or desc
    if o.get("og_image"): og_img = abs_img(o["og_image"])
    robots = "noindex, follow" if o.get("noindex") else "index, follow, max-image-preview:large"
    url = D + "/" + ("" if path == "index.html" else path)
    schema = schema + builder_schema(o.get("structured_data"), url, path, schema) + custom_schema(o.get("schema"), path)
    ogi = og_img or D + "/assets/og-image.png"
    return f'''<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#0f1113">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Poonam Traders">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ogi}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{ogi}">
<meta name="geo.region" content="IN-GJ">
<meta name="geo.placename" content="Surat">
<link rel="icon" href="{root}favicon.ico" sizes="48x48">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{root}assets/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="{root}assets/apple-touch-icon.png">
<link rel="manifest" href="{root}site.webmanifest">
<link rel="preload" href="/assets/fonts/manrope-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/sora-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css?v={CSSV}">
{GSC}{GA}{schema}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''

SOLUTIONS = [
    ("For factories and plants", [("Regular scrap lifting", "contact.html#quote"), ("Ferrous scrap", "ferrous-scrap.html"), ("Non ferrous scrap", "non-ferrous-scrap.html"), ("Plant dismantling", "plant-dismantling.html")]),
    ("For warehouses and offices", [("Corrugated and paper waste", "paper-scrap.html"), ("Plastic and film", "plastic-scrap.html"), ("E-waste and batteries", "e-waste-battery-scrap.html")]),
    ("By industry", [(a, "industries.html") for a, _ in INDUSTRIES[:4]]),
]
QUICK = [("Home", "index.html"), ("What we buy", "materials.html"), ("Scrap rates", "scrap-rates.html"), ("Service areas", "service-areas.html"),
         ("Industries", "industries.html"), ("Blog", "blog.html"), ("Who we are", "who-we-are.html"), ("Contact", "contact.html")]
TAB_I = {
 "home": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" d="M3 11 12 4l9 7v9h-6v-6H9v6H3z"/></svg>',
 "buy": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" d="m12 3 9 5-9 5-9-5zM3 13l9 5 9-5M3 17.5l9 5 9-5"/></svg>',
 "rate": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M7 4h10M7 9h10M7 4c4 0 6 2 6 5s-2 5-6 5l7 6"/></svg>',
 "area": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
}
# ---------- menus (Pages CMS: Menu and footer, content/navigation.json) ----------
def nav_links(links):
    """Expand a list of {label, link, auto} rows; auto rows become dynamic lists."""
    out = []
    for x in links or []:
        kind = (x.get("auto") or "").strip()
        if kind == "cities":
            out += [(f"Scrap buyer in {l['city']}", f"industrial-scrap-buyer-{l['slug']}.html") for l in LOCATIONS]
        elif kind == "city_names":
            out += [(l["city"], f"industrial-scrap-buyer-{l['slug']}.html") for l in LOCATIONS]
        elif kind == "materials":
            out += [(m["name"], f"{m['slug']}.html") for m in MATERIALS if not (m["slug"] == "plant-dismantling" and not BIZ["dismantling"])]
        elif kind == "latest_posts":
            out += [(b["title"].split(":")[0], f"blog/{b['slug']}.html") for b in POSTS[:3]]
        elif kind == "industries":
            out += [(i["name"], f"industry-{i['slug']}.html") for i in IND]
        elif kind == "custom_pages":
            out += [(cp.get("menu_label") or cp.get("title") or cp["slug"], f"/{cp['slug']}/") for cp in CUSTOM_PAGES]
        elif x.get("label") and x.get("link"):
            out.append((x["label"], x["link"]))
    return out

def href(root, u):
    return u if u.startswith(("/", "http:", "https:", "tel:", "mailto:", "#")) else root + u

def _is_current(link):
    if ROUTES is None or not CUR["path"]: return False
    here = ROUTES.get(CUR["path"], "")
    link = link.split("#")[0]
    if link.endswith(".html"): link = ROUTES.get(link, link)
    return bool(link) and (here == link or (link != "/" and here.startswith(link)))

def header(root="", cur=""):
    global ROUTES
    if ROUTES is None: ROUTES = build_routes()
    items = NAV.get("header_menu") or []
    lis = []
    for it in items:
        label, link = E(it.get("label", "")), it.get("link", "")
        cols = [c for c in (it.get("columns") or []) if nav_links(c.get("links"))]
        sub = [u for c in cols for _, u in nav_links(c.get("links"))]
        here = ROUTES.get(CUR["path"], "")
        on = ' aria-current="page"' if _is_current(link) or any((ROUTES.get(u, u).split("#")[0] == here) for u in sub if "#" not in u) else ""
        if cols:
            inner = "".join(f'<div class="mm-col"><h4>{E(c.get("heading", ""))}</h4><ul>' + "".join(f'<li><a href="{href(root, u)}">{E(n)}</a></li>' for n, u in nav_links(c.get("links"))) + "</ul></div>" for c in cols)
            lis.append(f'<li class="dd"><a class="dd-a" href="{href(root, link)}"{on}>{label}</a><button type="button" class="dd-b" aria-expanded="false" aria-label="Show {label} links"><i aria-hidden="true"></i></button><div class="mm">{inner}</div></li>')
        else:
            lis.append(f'<li><a href="{href(root, link)}"{on}>{label}</a></li>')
    btn = NAV.get("header_button") or {}
    bl, bu = E(btn.get("label") or "Sell scrap"), btn.get("link") or "contact.html#quote"
    return f'''<header class="hdr"><div class="wrap">
{logo(root)}
<nav id="nav" aria-label="Main"><ul>{"".join(lis)}</ul>
<div class="nav-cta"><a class="btn ghost" href="tel:{TEL}">{I["phone"]} {PH}</a><a class="btn red" href="{href(root, bu)}">{bl}</a></div></nav>
<a class="btn ghost hdr-call" href="tel:{TEL}">{I["phone"]}<span>{PH}</span></a>
<a class="btn red hdr-q" href="{href(root, bu)}">{bl}</a>
<button class="menu" type="button" aria-controls="nav" aria-expanded="false" aria-label="Open menu"><span></span><span></span><span></span></button>
</div>
</header>
<main id="main">
'''

def quote_form(root="", title="Request a bulk scrap quote", pre=""):
    mats = "".join(f'<option{" selected" if m["name"] == pre else ""}>{m["name"]}</option>' for m in MATERIALS) + "<option>Mixed or not sure</option>"
    locs = "".join(f"<option>{l['city']}</option>" for l in LOCATIONS) + "<option>Other location</option>"
    pills = "".join(f'<label class="pill"><input type="radio" name="who" value="{v}"{" checked" if i == 0 else ""}><span>{v}</span></label>' for i, v in enumerate(["Factory or plant", "Warehouse", "Office", "Contractor", "Other"]))
    return f'''<form class="qform" id="quote" data-wa="{WA}" novalidate>
<h2 class="qf-h">{title}</h2>
<p class="qf-s">We reply on WhatsApp or call back within working hours.</p>
<fieldset class="pills-f"><legend>You are a</legend><div class="pills-r">{pills}</div></fieldset>
<div class="f2"><label>Company name<input name="company" autocomplete="organization" required></label>
<label>Your name<input name="name" autocomplete="name" required></label></div>
<div class="f2"><label>Phone<input name="phone" type="tel" inputmode="tel" autocomplete="tel" required></label>
<label>Plant location<select name="loc">{locs}</select></label></div>
<div class="f2"><label>Material<select name="mat">{mats}</select></label>
<label>Approx quantity<select name="qty"><option>Under 1 tonne</option><option>1 to 5 tonnes</option><option>5 to 20 tonnes</option><option>Over 20 tonnes</option><option>Regular monthly lifting</option></select></label></div>
<label>Details (optional)<textarea name="msg" rows="2" placeholder="Grade, condition, lifting date"></textarea></label>
<p class="qf-err" aria-live="polite"></p>
<button class="btn red full" type="submit">Send on WhatsApp {I["arrow"]}</button>
<p class="qf-note">Photos help us quote faster. You can attach them in the WhatsApp chat that opens.</p>
</form>'''

def cta(root=""):
    return f'''<section class="cta"><div class="wrap">
<div><h2>Have scrap piling up at your plant?</h2><p>Share the material and location. We will come back with a rate and a lifting date.</p></div>
<div class="cta-b"><a class="btn red" href="{root}contact.html#quote">Get a quote {I["arrow"]}</a><a class="btn light" href="{wa()}" target="_blank" rel="noopener">{I["wa"]} WhatsApp</a></div>
</div></section>
'''

def footer(root=""):
    cols = NAV.get("footer_columns") or []
    colhtml = "".join(f'<div><h3>{E(c.get("heading", ""))}</h3><ul>' + "".join(f'<li><a href="{href(root, u)}">{E(n)}</a></li>' for n, u in nav_links(c.get("links"))) + "</ul></div>" for c in cols)
    gst = f'<li>GSTIN {BIZ["gst"]}</li>' if BIZ["gst"] else ""
    ftext = E(NAV.get("footer_text") or f"Buying industrial scrap from factories, warehouses and project sites across {REGION}.")
    copy = E(NAV.get("copyright") or "© 2026 Poonam Traders, Surat. All rights reserved.")
    return f'''</main>
<footer class="ftr"><div class="wrap f-top">
<div class="f-brand">{logo(root)}<p>{ftext}</p>
<h3>Talk to us</h3><ul class="f-c"><li><a href="tel:{TEL}">{PH}</a></li><li>{C["hours_text"]}</li><li>{C["street"]}, Surat, Gujarat {C["postcode"]}</li>{gst}<li><a href="{MAPS}" target="_blank" rel="noopener">Open in Google Maps</a></li></ul></div>
{colhtml}
</div>
<div class="wrap f-bot"><span>{copy}</span></div>
</footer>
<a class="fwa" href="{wa()}" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp">{I["wa"]}<span>Chat with us</span></a>

<script src="{root}assets/main.js" defer></script>
</body>
</html>
'''

def crumbs(items, root=""):
    out = []
    for n, u in items:
        out.append(f'<a href="{root}{u}">{n}</a>' if u else f'<span aria-current="page">{n}</span>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + " / ".join(out) + "</nav>"

def phero(items, h1, lead, root="", photo=None, extra=""):
    o = OVR.get(CUR["path"]) or {}
    h1 = (o.get("h1") or "").strip() or h1
    lead = (o.get("lead") or "").strip() or lead
    pic = f'<div class="ph-img">{img(photo, h1, root, 900, 600, eager=True, sizes="(min-width: 1000px) 50vw, 100vw")}</div>' if photo else ""
    return f'''<section class="phero{" has-img" if photo else ""}"><div class="wrap">
<div class="ph-t">{crumbs(items, root)}<h1>{h1}</h1><p class="lead">{lead}</p>{extra}</div>{pic}
</div></section>
'''

def faq_block(faqs, title="Frequently asked questions"):
    q = "".join(f"<details><summary>{a}</summary><p>{b}</p></details>" for a, b in faqs)
    return f'<div class="faq"><h2>{title}</h2>{q}</div>'

def promises():
    return "".join(f'<div class="pr"><span class="pr-i">{P_ICO[i]}</span><div><b>{a}</b><p>{b}</p></div></div>' for i, (a, b) in enumerate(PROMISES))

def steps():
    return "".join(f'<li><span class="sn">{i + 1:02d}</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(STEPS))

def mat_cards(root="", above_fold=False):
    return "".join(f'''<a class="mcard" href="{root}{m["slug"]}.html"><div class="mc-img">{img(m["img"], m["name"], root, 640, 420, lazy=not (above_fold and n < 3), sizes="(min-width: 1000px) 400px, (min-width: 640px) 50vw, 100vw")}</div>
<div class="mc-b"><h3>{m["name"]}</h3><p>{m["short"]}</p><ul>{"".join(f"<li>{g[0]}</li>" for g in m["grades"][:4])}</ul><span class="more">View grades {I["arrow"]}</span></div></a>''' for n, m in enumerate(MATERIALS))

def map_block(root=""):
    chips = "".join(f'<a href="{root}industrial-scrap-buyer-{l["slug"]}.html">{l["city"]}</a>' for l in LOCATIONS)
    return f'''<section class="sec"><div class="wrap areas">
<div><span class="eyebrow">Service area</span><h2>Lifting scrap across {REGION}</h2>
<p>Our yard is in Udhna, Surat. From here our lorries cover every major industrial estate between Bharuch and Umbergaon.</p>
<div class="chips">{chips}</div>
<address>{I["pin"]} <span>Poonam Traders, {C["street"]}, Surat, Gujarat {C["postcode"]}</span></address>
<a class="btn ghost" href="{MAPS}" target="_blank" rel="noopener">Get directions {I["arrow"]}</a></div>
<div class="map"><iframe title="Poonam Traders on Google Maps" src="{MAP_EMBED}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
</div></section>
'''

# ---------- clean URLs ----------
# Pages are generated under legacy keys like "ferrous-scrap.html"; ROUTES maps each key
# to its clean, trailing slash URL. write() saves every page as <folder>/index.html and
# rewrites every internal link, canonical, schema URL and sitemap entry to the final
# 200 URL, so no internal link ever goes through a redirect.
import re, posixpath
def build_routes():
    r = {"index.html": "/", "404.html": "/404.html", "sitemap.xml": "/sitemap.xml", "robots.txt": "/robots.txt"}
    for k in ["materials", "industries", "service-areas", "scrap-rates", "blog", "who-we-are", "contact", "brand"]:
        r[k + ".html"] = f"/{k}/"
    for m in MATERIALS:
        r[m["slug"] + ".html"] = f"/{m['slug']}/" if m["slug"] == "plant-dismantling" else f"/materials/{m['slug']}/"
    for l in LOCATIONS:
        r[f"industrial-scrap-buyer-{l['slug']}.html"] = f"/service-areas/{l['slug']}/"
    for b in POSTS:
        r[f"blog/{b['slug']}.html"] = f"/blog/{b['slug']}/"
    for i in IND:
        r[f"industry-{i['slug']}.html"] = f"/industries/{i['slug']}/"
    for cp in CUSTOM_PAGES:
        k, u = cp["slug"] + ".html", f"/{cp['slug']}/"
        if k in r or u in r.values() or cp["slug"] in RESERVED:
            print(f"WARNING: custom page URL /{cp['slug']}/ is already used by the site, page skipped"); cp["skip"] = True; continue
        r[k] = u
    return r
RESERVED = {"assets", "blog", "materials", "service-areas", "scrap-rates", "industries", "who-we-are", "contact", "brand", "plant-dismantling", "sitemap", "robots", "404", "index"}
ROUTES = None
SKIP = ("http:", "https:", "tel:", "mailto:", "#", "data:", "//", "javascript:")
def clean_href(val, base):
    if not val or val.startswith(SKIP) or val.startswith("/"): return val
    path, frag = (val.split("#", 1) + [""])[:2]
    key = posixpath.normpath(posixpath.join(posixpath.dirname(base), path)).lstrip("./")
    if key == ".": key = "index.html"
    url = ROUTES.get(key, "/" + key)
    return url + ("#" + frag if frag else "")
def rewrite(s, base):
    s = re.sub(r'(\s(?:href|src)=")([^"]*)(")', lambda m: m.group(1) + clean_href(m.group(2), base) + m.group(3), s)
    s = re.sub(r"(this\.src=\\?')([^']*)(')", lambda m: m.group(1) + clean_href(m.group(2), base) + m.group(3), s)
    s = re.sub(re.escape(D) + r"/([A-Za-z0-9_\-/]+\.html)", lambda m: D + ROUTES.get(m.group(1), "/" + m.group(1)), s)
    return s
def out_path(path):
    if not path.endswith(".html") or path == "404.html": return path
    return ROUTES[path].strip("/") + "/index.html" if ROUTES[path] != "/" else "index.html"

def write(path, s):
    global ROUTES
    if ROUTES is None: ROUTES = build_routes()
    if path.endswith((".html", ".xml", ".txt")): s = rewrite(s, path)
    p = os.path.join(OUT, out_path(path)); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)

PAGES = []
def page(path, pri):
    if (OVR.get(path) or {}).get("noindex"): return
    PAGES.append((path, pri))

# ---------- pages ----------
IC = {
 "pin": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5" fill="none" stroke="currentColor" stroke-width="1.7"/></svg>',
 "layers": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" d="m12 3 9 5-9 5-9-5zM3 13l9 5 9-5M3 17.5l9 5 9-5"/></svg>',
 "scale": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" d="M12 4v16M6 20h12M5 7h14M7 7l-3 6a3 3 0 0 0 6 0zM17 7l-3 6a3 3 0 0 0 6 0z"/></svg>',
 "cal": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" d="M4 6h16v14H4zM4 10h16M8 3v4M16 3v4"/></svg>',
 "truck": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" d="M2 6h12v10H2zM14 9h4l4 4v3h-8z"/><circle cx="6" cy="17.5" r="2" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="17.5" cy="17.5" r="2" fill="none" stroke="currentColor" stroke-width="1.7"/></svg>',
 "sort": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" d="M4 5h16l-6 7v6l-4 2v-8z"/></svg>',
 "recycle": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" d="M7 19H4.8a1.8 1.8 0 0 1-1.6-2.7L5 13M11 19h8.2a1.8 1.8 0 0 0 1.6-2.7l-1.4-2.4M9.5 5.7l1-1.8a1.8 1.8 0 0 1 3.1 0L17 10M8 16l3 3-3 3M17 6.5l.4 3.9-3.8.6M3.5 10.5 5 13l2.6-1.4"/></svg>',
 "factory": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" d="M3 21V10l5 3V10l5 3V5h4l1 16zM7 17h2M12 17h2"/></svg>',
 "box": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" d="m12 3 8 4v10l-8 4-8-4V7zM4 7l8 4 8-4M12 11v10"/></svg>',
 "crane": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" d="M6 21V4h2v17M3 21h8M8 5h13M8 5l4 4M18 5v5M16 10h4v3h-4z"/></svg>',
}
G1, G2, GL, GT, DK, GR = "#16a34a", "#11803a", "#86e3a5", "#d6f3df", "#14181c", "#9aa3ab"
ILL = {
"lift": f'''<svg viewBox="0 0 280 170" role="img" aria-label="Lorry being loaded with scrap by a crane">
<rect x="0" y="140" width="280" height="30" fill="{GT}"/><line x1="0" y1="140" x2="280" y2="140" stroke="#bfe6cb" stroke-width="2"/>
<g fill="#7d8790"><path d="M196 140 l8-18 10 6 8-14 12 10 10-6 10 22z"/></g><path d="M206 140 l6-10 8 4 6-8 6 6 6 8z" fill="#5b6670"/>
<rect x="164" y="34" width="6" height="106" fill="{DK}"/><path d="M167 38 L240 38" stroke="{DK}" stroke-width="5"/><path d="M167 60 L200 38" stroke="{DK}" stroke-width="3"/>
<line x1="226" y1="40" x2="226" y2="70" stroke="{GR}" stroke-width="2" stroke-dasharray="3 3"/>
<g><rect x="212" y="70" width="28" height="18" rx="3" fill="#8a949c"/><path d="M214 74h24M214 79h24M214 84h24" stroke="#6b757d" stroke-width="1.5"/></g>
<rect x="20" y="78" width="96" height="46" rx="5" fill="{G1}"/><path d="M28 88h80M28 98h80M28 108h80" stroke="{G2}" stroke-width="2"/>
<path d="M116 92h22l14 16v16h-36z" fill="{DK}"/><path d="M122 97h14l9 11h-23z" fill="#cfe9d8"/>
<rect x="14" y="120" width="140" height="8" rx="2" fill="{G2}"/>
<circle cx="42" cy="134" r="11" fill="{DK}"/><circle cx="42" cy="134" r="4.5" fill="{GR}"/><circle cx="126" cy="134" r="11" fill="{DK}"/><circle cx="126" cy="134" r="4.5" fill="{GR}"/>
<g fill="#5b6670"><rect x="36" y="66" width="14" height="12" rx="2"/><rect x="54" y="62" width="18" height="16" rx="2" fill="#8a949c"/><rect x="76" y="68" width="16" height="10" rx="2"/></g>
<path d="M248 20 a10 10 0 1 1 -1 0" fill="none" stroke="{GL}" stroke-width="0"/></svg>''',
"weigh": f'''<svg viewBox="0 0 280 170" role="img" aria-label="Lorry on a weighbridge with digital weight display and printed slip">
<rect x="0" y="140" width="280" height="30" fill="{GT}"/>
<rect x="10" y="132" width="200" height="10" rx="2" fill="#5b6670"/><path d="M20 137h180" stroke="#8a949c" stroke-width="2" stroke-dasharray="6 6"/>
<rect x="28" y="80" width="92" height="40" rx="5" fill="{G1}"/><g fill="#5b6670"><rect x="36" y="68" width="16" height="12" rx="2"/><rect x="56" y="64" width="20" height="16" rx="2" fill="#8a949c"/><rect x="80" y="70" width="18" height="10" rx="2"/></g>
<path d="M120 90h22l14 16v14h-36z" fill="{DK}"/><path d="M126 95h14l9 11h-23z" fill="#cfe9d8"/><rect x="22" y="116" width="138" height="8" rx="2" fill="{G2}"/>
<circle cx="48" cy="128" r="9" fill="{DK}"/><circle cx="132" cy="128" r="9" fill="{DK}"/>
<rect x="222" y="40" width="6" height="100" fill="{DK}"/><rect x="190" y="18" width="78" height="38" rx="6" fill="{DK}"/>
<text x="229" y="44" text-anchor="middle" font-family="monospace" font-weight="700" font-size="17" fill="{GL}">12.48 T</text>
<g transform="translate(236 66) rotate(6)"><rect width="38" height="52" rx="3" fill="#fff" stroke="#d6dade"/><path d="M7 11h24M7 18h18M7 25h24M7 32h14" stroke="#c3cad0" stroke-width="2.5"/><rect x="7" y="38" width="24" height="7" rx="2" fill="{G1}"/></g>
</svg>''',
"sort": f'''<svg viewBox="0 0 280 170" role="img" aria-label="Scrap being sorted into separate bins by material">
<rect x="0" y="140" width="280" height="30" fill="{GT}"/>
<rect x="20" y="30" width="240" height="12" rx="6" fill="{DK}"/><g fill="#5b6670"><circle cx="34" cy="36" r="3"/><circle cx="246" cy="36" r="3"/></g>
<g><rect x="40" y="20" width="16" height="10" rx="2" fill="#8a949c"/><path d="M92 24 q8-8 16 0 q-8 8-16 0" fill="#c8733a"/><rect x="146" y="18" width="18" height="12" rx="1" fill="#c9a26b"/><path d="M202 18h10l2 12h-14z" fill="#5fa8d3"/></g>
<g stroke="{GR}" stroke-width="2" stroke-dasharray="3 4"><path d="M48 46v34"/><path d="M100 46v34"/><path d="M155 46v34"/><path d="M207 46v34"/></g>
<g><path d="M28 84h40l-5 56h-30z" fill="#5b6670"/><path d="M80 84h40l-5 56h-30z" fill="#c8733a"/><path d="M135 84h40l-5 56h-30z" fill="#c9a26b"/><path d="M187 84h40l-5 56h-30z" fill="#5fa8d3"/></g>
<g font-family="sans-serif" font-weight="700" font-size="9" fill="#fff" text-anchor="middle"><text x="48" y="118">IRON</text><text x="100" y="118">CU</text><text x="155" y="118">PAPER</text><text x="207" y="118">PET</text></g>
<circle cx="250" cy="110" r="14" fill="{G1}"/><path d="M243 110l5 5 9-10" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
</svg>''',
"new": f'''<svg viewBox="0 0 280 170" role="img" aria-label="Sorted scrap going to a mill and coming out as new products">
<rect x="0" y="140" width="280" height="30" fill="{GT}"/>
<path d="M20 140V86l26 16V86l26 16V64h24v76z" fill="{DK}"/><rect x="76" y="40" width="12" height="26" fill="{DK}"/>
<g fill="#c3cad0" opacity=".9"><circle cx="84" cy="30" r="7"/><circle cx="94" cy="20" r="9"/><circle cx="108" cy="14" r="6"/></g>
<rect x="30" y="112" width="12" height="10" fill="{GL}"/><rect x="56" y="112" width="12" height="10" fill="{GL}"/><rect x="80" y="104" width="10" height="18" fill="{GL}"/>
<path d="M108 104h44" stroke="{G1}" stroke-width="4" stroke-linecap="round" stroke-dasharray="2 8"/><path d="M150 96l12 8-12 8z" fill="{G1}"/>
<g><ellipse cx="190" cy="124" rx="16" ry="16" fill="#8a949c"/><ellipse cx="190" cy="124" rx="6" ry="6" fill="{GT}"/><circle cx="190" cy="124" r="11" fill="none" stroke="#6b757d" stroke-width="1.5"/></g>
<g><path d="M214 100l18-9 18 9v22l-18 9-18-9z" fill="#c9a26b"/><path d="M214 100l18 9 18-9M232 109v22" fill="none" stroke="#a7834f" stroke-width="1.5"/></g>
<g><rect x="256" y="104" width="14" height="30" rx="4" fill="#5fa8d3"/><rect x="259" y="98" width="8" height="7" rx="1.5" fill="{G1}"/></g>
<g font-family="sans-serif" font-weight="700" font-size="10" fill="{G2}" text-anchor="middle"><text x="190" y="156">STEEL</text><text x="232" y="156">BOXES</text><text x="263" y="156">PET</text></g>
</svg>''',
}
FLOW = [("lift", "Lifted", "Our lorry and team load the scrap at your gate."), ("weigh", "Weighed", "Every vehicle on a weighbridge. You keep the slip."),
        ("sort", "Sorted", "Each grade separated at our Udhna yard."), ("new", "Made new", "Melters, mills and recyclers turn it into raw material.")]
AUD = [("factory", "Factories and plants", "Regular lifting from the production floor and stores, rated by grade every month.", ["Weekly or monthly lifting day", "Monthly rate sheet", "GST bill and weighbridge slip"], "contact.html#quote", "Set up regular lifting"),
       ("box", "Warehouses and offices", "Corrugated boxes, stretch film, pallets, old IT and UPS batteries on a fixed day.", ["Bins or bale collection", "Records shredding on request", "E-waste and batteries"], "paper-scrap.html", "Plan a pickup"),
       ("crane", "Plant closures", "Closed units, old sheds and machinery. One price for the lot, site left clean.", ["Single lot price", "Dismantling and gas cutting", "Site handed back clean"], "plant-dismantling.html", "Book a site visit")]
if HOME.get("flow"):
    FLOW = [(FLOW[i][0] if i < len(FLOW) else "new", x.get("title", ""), x.get("text", "")) for i, x in enumerate(HOME["flow"][:4])]
if HOME.get("vendor_cards"):
    _ic = ["factory", "box", "crane"]
    AUD = [(_ic[i % 3], x.get("title", ""), x.get("text", ""), x.get("points") or [], x.get("link") or "contact.html#quote", x.get("button") or "Get a quote")
           for i, x in enumerate(HOME["vendor_cards"][:3])]

def home():
    title = "Industrial Scrap Buyer Surat, South Gujarat | Poonam Traders"
    desc = "We buy industrial scrap from factories in Surat, Bharuch, Ankleshwar, Vapi, Valsad and Navsari. Metal, paper, plastic, e-waste. GST bill, bank payment."
    GR = sum(len(m["grades"]) for m in MATERIALS)
    stats = "".join(f'<div class="hst"><span class="hi">{IC[i]}</span><b>{a}</b><span>{b}</span></div>' for i, a, b in [("pin", f"{len(LOCATIONS)} cities", "across South Gujarat"), ("layers", f"{GR}+ grades", "bought and rated"), ("scale", "100%", "weighbridge weight"), ("cal", "7 days", "a week lifting")])
    gidc = HOME.get("estates", [])
    mq = "".join(f"<span>{g}</span>" for g in gidc)
    flow = "".join(f'<li><div class="fl-art">{ILL[i]}<span class="fl-n">{n + 1:02d}</span></div><div class="fl-b"><h3>{a}</h3><p>{b}</p></div></li>' for n, (i, a, b) in enumerate(FLOW))
    chips = [("Ferrous", "c1"), ("Copper", "c2"), ("Corrugated", "c3"), ("HDPE drums", "c4"), ("E-waste", "c5"), ("SS 304", "c6")]
    chip_h = "".join(f'<span class="fchip {c}">{I["check"]} {t}</span>' for t, c in chips)
    mats = "".join(f'<a class="mt" href="{m["slug"]}.html"><div class="mt-img">{img(m["img"], m["name"], "", 640, 440, sizes="(min-width: 1000px) 300px, 50vw")}</div><div class="mt-b"><h3>{m["name"]}</h3><p>{m["short"]}</p><span class="mt-go">{I["arrow"]}</span></div></a>' for m in MATERIALS)
    PILE = {"factory": "factory", "box": "warehouse", "crane": "closure"}
    aud = "".join(f'<div class="dcard"><img class="dc-pile" src="assets/img/pile-{PILE.get(i, "factory")}.svg" alt="" width="260" height="180" loading="lazy"><span class="fi">{IC[i]}</span><h3>{t}</h3><p>{d}</p><ul class="ticks">{"".join(f"<li>{I[chr(99)+chr(104)+chr(101)+chr(99)+chr(107)]} {x}</li>" for x in bl)}</ul><a class="btn red" href="{u}">{c} {I["arrow"]}</a></div>' for i, t, d, bl, u, c in AUD)
    rr = "".join(f'<tr><th scope="row">{r[1]}<small>{r[2]}</small></th><td class="cat"><span class="tag">{r[0]}</span></td><td class="rt">₹{r[3]:,} – {r[4]:,}<small>per kg</small></td></tr>' for r in RATES[:8])
    posts = "".join(post_card(b) for b in POSTS[:3])
    s = head("index.html", title, desc, ld(faq_ld(HOME_FAQ), {"@type": "WebSite", "@id": D + "/#site", "url": D + "/", "name": "Poonam Traders", "publisher": {"@id": BIZ_ID}}, {"@type": "ItemList", "name": "Main navigation", "itemListElement": [{"@type": "SiteNavigationElement", "position": i + 1, "name": n, "url": D + "/" + ("" if u == "index.html" else u)} for i, (n, u) in enumerate(QUICK)]})) + header("", "Home") + f'''
<section class="hx">
<div class="hx-bg">{img("hero", "Industrial scrap yard", "", 1800, 1100, eager=True, sizes="100vw", budget=0.6)}</div>
<div class="wrap hx-in">
<span class="badge">{I["pin"]} {E(HOME["badge"])}</span>
<h1>{E(HOME["h1_before"])} <em>{E(HOME["h1_highlight"])}</em> {E(HOME["h1_after"])}</h1>
<p class="lead">{E(HOME["lead"])}</p>
<div class="h-b"><a class="btn red big" href="contact.html#quote">Sell scrap {I["arrow"]}</a><a class="btn light big" href="tel:{TEL}">{I["phone"]} {PH}</a></div>
<div class="hstats">{stats}</div>
</div></section>

<section class="mqd" aria-label="Industrial estates we lift from"><span class="plab">Lifting scrap from</span><div class="mq-t"><div class="mq-i">{mq}{mq}</div></div></section>

<section class="sec dots"><div class="wrap">
<h2 class="quote"><span class="qm">“</span>{E(HOME["quote"]).replace(E(HOME.get("quote_highlight", "")), "<em>" + E(HOME.get("quote_highlight", "")) + "</em>", 1) if HOME.get("quote_highlight") else E(HOME["quote"])}</h2>
<p class="qsub">{E(HOME["quote_sub"])}</p>
<ol class="flow4">{flow}</ol>
</div></section>

<section class="sec tint"><div class="wrap sell">
<div>
<h2>{E(HOME["sell_title"])}<br><em>{E(HOME["sell_title_2"])}</em></h2>
<span class="note">Factory, warehouse or project site? <b>We come to you.</b></span>
<p class="lead">{E(HOME["sell_text"])}</p>
<ul class="ticks big">{"".join(f"<li>{I['check']} {E(x)}</li>" for x in HOME.get("sell_points", []))}</ul>
<div class="h-b"><a class="btn red" href="contact.html#quote">Get a quote {I["arrow"]}</a><a class="btn ghost" href="scrap-rates.html">Today's rates</a></div>
</div>
<div class="collage"><div class="cl-img">{img(HOME.get("sell_image") or "cardboard", "Scrap ready for lifting", "", 800, 800, sizes="(min-width: 1000px) 480px, 100vw")}</div>{chip_h}
<div class="cl-card"><span class="fi">{IC["scale"]}</span><div><b>Weighbridge slip</b><small>Shared for every lorry</small></div><span class="ok">{I["check"]}</span></div></div>
</div></section>

<section class="sec"><div class="wrap">
<div class="shead c"><h2>What we buy</h2><p>Every grade weighed and paid separately, so a mixed heap never pulls your rate down.</p></div>
<div class="mtgrid">{mats}</div>
</div></section>

<section class="sec dark"><div class="wrap">
<div class="shead c"><h2>One vendor for <em>all your plant scrap</em></h2><p>Pick what fits. We plan the lifting around your gate, stores and security process.</p></div>
<div class="dgrid">{aud}</div>
</div></section>

<section class="sec tint"><div class="wrap split2">
<div><h2>Scrap rates <em>today</em></h2><p class="lead">Indicative rates per kg, before GST. Updated {RATES_UPDATED}.{" Sample figures for now, call for the live rate." if RATES_SAMPLE else ""}</p>
<div class="h-b"><a class="btn red" href="scrap-rates.html">All {len(RATES)} grades {I["arrow"]}</a><a class="btn ghost" href="tel:{TEL}">{I["phone"]} Live rate</a></div></div>
<div>{market_strip()}<div class="tcard"><table class="ledger"><thead><tr><th scope="col">Grade</th><th scope="col">Type</th><th scope="col">Rate</th></tr></thead><tbody>{rr}</tbody></table></div></div>
</div></section>

<section class="sec dots"><div class="wrap">
<div class="shead c"><h2>How a lifting works</h2><p>Four steps, all on paper. Simple for stores, accounts and security.</p></div>
<ol class="steps">{steps()}</ol>
</div></section>

{map_block()}

<section class="sec tint"><div class="wrap">
<div class="shead c"><h2>Guides for plant teams</h2><p><a class="lnk" href="blog.html">All articles {I["arrow"]}</a></p></div>
<div class="pgrid hsc">{posts}</div>
</div></section>

<section class="sec"><div class="wrap narrow">{faq_block(HOME_FAQ, "Questions companies ask us")}</div></section>

<section class="sec dark" id="contact"><div class="wrap contact2">
<div><h2>Let's clear your yard, <em>together.</em></h2>
<p class="lead">Material, rough quantity and plant location is enough to start. We reply with a rate and a lifting date.</p>
<ul class="clist"><li><span class="fi">{I["phone"]}</span><div><small>Call for a quote</small><a href="tel:{TEL}">{PH}</a></div></li><li><span class="fi">{I["wa"]}</span><div><small>WhatsApp</small><a href="{wa()}" target="_blank" rel="noopener">Send photos of your scrap</a></div></li><li><span class="fi">{I["pin"]}</span><div><small>Yard</small>{C["street"]}, Surat {C["postcode"]}</div></li></ul></div>
<div>{quote_form()}</div>
</div></section>
''' + footer()
    write("index.html", s); page("index.html", "1.0")

def materials_hub():
    title = "Scrap Materials We Buy in South Gujarat | Poonam Traders"
    desc = f"Industrial scrap grades we buy across {REGION}: HMS, MS turnings, copper, brass, aluminium, SS, OCC, HDPE, LDPE film, e-waste and plant dismantling."
    items = {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{D}/{m['slug']}.html", "name": m["name"]} for i, m in enumerate(MATERIALS)]}
    s = head("materials.html", title, desc, ld(items, crumbs_ld([("Home", ""), ("What we buy", "materials.html")]))) + header("", "Materials") + phero(
        [("Home", "index.html"), ("What we buy", "")], "Scrap materials we buy", "Six categories, each bought by grade. Click a category to see the grades and what we need from you to quote.") + f'''
<section class="sec" aria-labelledby="mcats"><div class="wrap"><h2 id="mcats" class="sr">Scrap categories</h2><div class="mgrid">{mat_cards(above_fold=True)}</div></div></section>
''' + cta() + footer()
    write("materials.html", s); page("materials.html", "0.9")

def material_page(m):
    path = m["slug"] + ".html"
    if m["slug"] == "plant-dismantling" and not BIZ["dismantling"]:
        return
    title, desc = MAT_META.get(m["slug"], (f"{m['name']} Buyer in Surat{B}", m["lead"][:150]))
    rows = "".join(f"<tr><th scope=\"row\">{a}</th><td>{b}</td></tr>" for a, b in m["grades"])
    posts = "".join(f'<li><a href="blog/{b["slug"]}.html">{b["title"]}</a></li>' for b in POSTS[:3])
    others = "".join(f'<li><a href="{x["slug"]}.html">{x["name"]}</a></li>' for x in MATERIALS if x is not m)
    svc = {"@type": "Service", "@id": f"{D}/{path}#service", "name": f"{m['name']} purchase", "serviceType": m["kw"], "provider": {"@id": BIZ_ID},
           "areaServed": [l["city"] for l in LOCATIONS], "description": m["lead"]}
    # breadcrumb follows the URL: /materials/<slug>/ sits under What we buy, /plant-dismantling/ sits at the top level
    trail = [("Home", "index.html")] + ([] if m["slug"] == "plant-dismantling" else [("What we buy", "materials.html")])
    s = head(path, title, desc, ld(svc, crumbs_ld([(n, "" if u == "index.html" else u) for n, u in trail] + [(m["name"], path)]), faq_ld(m["faqs"])), og_img=abs_img(m["img"])) + header("", "Materials") + phero(
        trail + [(m["name"], "")], f"{m['name']} buyer", m["lead"], "", m["img"],
        f'<div class="h-b"><a class="btn red" href="#quote">Get a quote</a><a class="btn ghost" href="tel:{TEL}">{I["phone"]} {PH}</a></div>') + f'''
<section class="sec"><div class="wrap two">
<article class="prose">
<h2>Grades we buy</h2>
<table class="gtab"><thead><tr><th scope="col">Grade</th><th scope="col">Typical sources</th></tr></thead><tbody>{rows}</tbody></table>
<h2>What we need to quote</h2>
<ul class="ticks"><li>{I["check"]} Material and grade, or a few photos</li><li>{I["check"]} Approximate quantity, one time or monthly</li><li>{I["check"]} Plant location and loading access</li><li>{I["check"]} Preferred lifting date</li></ul>
<h2>How rates are set</h2>
<p>Rates move with the daily metal and paper markets. We quote per kg for each grade, or one price for the full lot after a site visit. Clean, sorted material always gets the better rate.</p>
{faq_block(m["faqs"])}
</article>
<aside class="side">
<div class="box">{quote_form("", "Get a quote", m["name"])}</div>
<div class="box hl"><h3>Today's rates</h3><p>See indicative rates for every grade we buy.</p><a class="btn navy full" href="scrap-rates.html">View scrap rates {I["arrow"]}</a></div>
<div class="box"><h3>From the blog</h3><ul>{posts}</ul></div>
<div class="box"><h3>Other materials</h3><ul>{others}</ul></div>
</aside>
</div></section>
''' + cta() + footer()
    s = s.replace('id="quote"', 'id="quote"', 1)
    write(path, s); page(path, "0.9")

def brand_page():
    B = "assets/brand/"
    title = "Brand Assets and Logo | Poonam Traders"
    desc = "Download the Poonam Traders logo, icon, colours and brand kit. Logos for light and dark backgrounds as SVG and PNG, with usage guidelines."
    cols = [("Graphite", "#0F1113", "Backgrounds, header, dark panels"), ("Green", "#16A34A", "Primary brand colour, buttons, logo mark"),
            ("Deep green", "#11803A", "Hover states, green text on light"), ("Mint", "#86E3A5", "Highlights on dark backgrounds"),
            ("Mist", "#EFFAF2", "Light tints and cards"), ("Ink", "#14181C", "Body text on light backgrounds")]
    sw = "".join(f'<button type="button" class="bsw" data-copy="{h}" aria-label="Copy {n} {h}"><span class="bsw-c" style="background:{h}"></span><b>{n}</b><code>{h}</code><small>{u}</small><em class="bcp" aria-hidden="true">Copied</em></button>' for n, h, u in cols)
    short = f"Poonam Traders is an industrial scrap buyer based in Udhna, Surat. We buy ferrous, non ferrous, paper, plastic and e-waste scrap from plants across {REGION}, with weighbridge weight, GST invoices and bank payment."
    long = (f"Poonam Traders is a family run industrial scrap buying business based in Udhna, Surat, serving factories, warehouses and project sites across {REGION}. "
            "We buy iron and steel, copper, brass, aluminium, stainless steel, paper, plastic, batteries and IT e-waste, and handle plant dismantling. "
            "Every lot is weighed on a certified weighbridge, billed with a GST invoice and paid by bank transfer. We bring our own lorries and loading labour, "
            "so units can clear scrap without disturbing production.")
    def dl(f, label): return f'<a class="bdl" href="{B}{f}" download>{label}</a>'
    s = head("brand.html", title, desc, ld(crumbs_ld([("Home", ""), ("Brand assets", "brand.html")]))) + header("", "") + phero(
        [("Home", "index.html"), ("Brand assets", "")], "Brand assets",
        "Logos, icon, colours and copy for press, partners and directories. Download everything in one file or pick what you need.") + f'''
<section class="sec"><div class="wrap">
<div class="bkit"><div><h2 class="h3">Brand kit</h2><p>All logos, icons, colours and the README in one zip.</p></div><a class="btn red" href="{B}poonam-traders-brand-kit.zip" download>Download brand kit (.zip)</a></div>

<h2 id="logo">Logo</h2>
<div class="blg">
<figure class="bcard bdk"><div class="bpv"><img src="{B}poonam-traders-logo-dark-bg.svg" alt="Poonam Traders logo for dark backgrounds" width="520" height="104"></div><figcaption><b>For dark backgrounds</b><span>{dl("poonam-traders-logo-dark-bg.svg", "SVG")}{dl("poonam-traders-logo-dark-bg.png", "PNG")}</span></figcaption></figure>
<figure class="bcard"><div class="bpv"><img src="{B}poonam-traders-logo-light-bg.svg" alt="Poonam Traders logo for light backgrounds" width="520" height="104" loading="lazy"></div><figcaption><b>For light backgrounds</b><span>{dl("poonam-traders-logo-light-bg.svg", "SVG")}{dl("poonam-traders-logo-light-bg.png", "PNG")}</span></figcaption></figure>
</div>

<h2 id="icon">Icon</h2>
<p class="bnote">The પt mark on its own. Use it for profile pictures, app icons, WhatsApp and Google Business Profile.</p>
<div class="bic">
<figure class="bcard"><div class="bpv sq"><img src="{B}poonam-traders-icon-512.png" alt="Poonam Traders round icon" width="160" height="160" loading="lazy"></div><figcaption><b>Round icon</b><span>{dl("poonam-traders-icon.svg", "SVG")}{dl("poonam-traders-icon-512.png", "PNG 512")}{dl("poonam-traders-icon-1024.png", "PNG 1024")}{dl("poonam-traders-icon-round-800.png", "Round 800")}</span></figcaption></figure>
<figure class="bcard"><div class="bpv sq"><img src="{B}poonam-traders-app-icon-square-1024.png" alt="Poonam Traders square app icon" width="160" height="160" loading="lazy"></div><figcaption><b>Square app icon</b><span>{dl("poonam-traders-app-icon-square-1024.png", "PNG 1024")}</span></figcaption></figure>
<figure class="bcard bdk"><div class="bpv sq"><img src="{B}poonam-traders-whatsapp-dp-640.png" alt="Poonam Traders WhatsApp display picture" width="160" height="160" loading="lazy"></div><figcaption><b>WhatsApp DP</b><span>{dl("poonam-traders-whatsapp-dp-640.png", "PNG 640")}</span></figcaption></figure>
</div>

<h2 id="colours">Colours</h2>
<p class="bnote">Click a colour to copy its hex code.</p>
<div class="bsws">{sw}</div>

<h2 id="type">Typography</h2>
<div class="btype">
<div class="bcard"><span class="bt1">Sora</span><p>Headings. Weights 700 and 800, tight letter spacing. Free from Google Fonts.</p></div>
<div class="bcard"><span class="bt2">Manrope</span><p>Body text. Weights 400 to 600. Free from Google Fonts.</p></div>
</div>

<h2 id="about">About Poonam Traders</h2>
<div class="bcopy">
<div class="bcard"><div class="bch"><b>Short description</b><button type="button" class="btn ghost bcb" data-copy-el="bshort">Copy</button></div><p id="bshort">{short}</p></div>
<div class="bcard"><div class="bch"><b>Long description</b><button type="button" class="btn ghost bcb" data-copy-el="blong">Copy</button></div><p id="blong">{long}</p></div>
</div>

<h2 id="usage">Usage guidelines</h2>
<div class="bdo">
<div class="bcard bok"><h3>Do</h3><ul><li>Use the logo files as provided</li><li>Use the dark background version on graphite or photos, the light version on white</li><li>Keep clear space around the logo at least the height of the t in the mark</li><li>Link to www.poonamtraders.com when you use the logo online</li></ul></div>
<div class="bcard bno"><h3>Don't</h3><ul><li>Change the colours, stretch or rotate the logo</li><li>Add shadows, outlines or other effects</li><li>Redraw the mark or combine it with other logos</li><li>Use the name or logo in a way that suggests we endorse something we don't</li></ul></div>
</div>
<p class="small">Poonam Traders and the પt mark belong to Poonam Traders, Surat. These assets are for press, directories, partners and fair reference. For any other use, <a href="contact.html">contact us</a>.</p>
</div></section>
<script>
document.addEventListener("click",function(e){{var b=e.target.closest("[data-copy],[data-copy-el]");if(!b)return;var t=b.dataset.copy||document.getElementById(b.dataset.copyEl).textContent;
function ok(){{b.classList.add("done");var o=b.dataset.copyEl?b.textContent:null;if(o)b.textContent="Copied";setTimeout(function(){{b.classList.remove("done");if(o)b.textContent=o}},1400)}}
if(navigator.clipboard)navigator.clipboard.writeText(t).then(ok,function(){{}});}});
</script>
''' + footer()
    write("brand.html", s); page("brand.html", "0.3")

def industries_page():
    title = "Industries We Buy Scrap From in Gujarat | Poonam Traders"
    desc = f"Scrap purchase for textile, chemical, pharma, engineering, warehouse, diamond, construction, IT and packaging units across {REGION}."
    cards = "".join(f'<a class="ind" href="industry-{i["slug"]}.html"><h2 class="h3">{E(i["name"])}</h2><p>{E(i.get("text", ""))}</p><span class="more">See what we buy {I["arrow"]}</span></a>' for i in IND)
    s = head("industries.html", title, desc, ld(crumbs_ld([("Home", ""), ("Industries", "industries.html")]))) + header("", "Industries") + phero(
        [("Home", "index.html"), ("Industries", "")], "Industries we work with", f"Every plant throws up different scrap. These are the units we lift from most often across {REGION}.") + f'''
<section class="sec"><div class="wrap"><div class="igrid">{cards}</div></div></section>
<section class="sec soft"><div class="wrap"><div class="shead"><div><span class="eyebrow">Process</span><h2>How a lifting works</h2></div></div><ol class="steps">{steps()}</ol></div></section>
''' + cta() + footer()
    write("industries.html", s); page("industries.html", "0.8")

IND_META_TITLE = "Scrap Buyer for {name} Units in Gujarat"
def industry_page(ind):
    path = f"industry-{ind['slug']}.html"
    name = ind["name"]
    title = fit([f"Scrap Buyer for {name} Units | Poonam Traders", f"{name} Scrap Buyer | Poonam Traders", f"{name} Scrap Buyer"], 60)
    intro = _t(ind.get("intro")) or _t(ind.get("text"))
    desc = fit([intro[:155].rsplit(" ", 1)[0] + "." if len(intro) > 155 else intro], 160)
    if len(intro) > 155: desc = intro[:150].rsplit(" ", 1)[0].rstrip(",;:") + "."
    mats = {m["slug"]: m for m in MATERIALS}
    rows = "".join(
        f'<tr><th scope="row">{E(_t(x.get("item")))}</th><td>{E(_t(x.get("detail")))}</td><td>'
        + (f'<a href="{x["material"]}.html">{E(mats[x["material"]]["name"])}</a>' if x.get("material") in mats and not (x["material"] == "plant-dismantling" and not BIZ["dismantling"]) else "")
        + "</td></tr>" for x in ind.get("scrap") or [] if _t(x.get("item")))
    clusters = "".join(f"<li>{E(_t(c))}</li>" for c in ind.get("clusters") or [] if _t(c))
    faqs = [(_t(x.get("q")), _t(x.get("a"))) for x in ind.get("faqs") or [] if _t(x.get("q")) and _t(x.get("a"))]
    others = "".join(f'<li><a href="industry-{o["slug"]}.html">{E(o["name"])}</a></li>' for o in IND if o is not ind)
    svc = {"@type": "Service", "@id": f"{D}/{path}#service", "name": f"Scrap buying for {name.lower()} units", "serviceType": "Industrial scrap buying",
           "provider": {"@id": BIZ_ID}, "audience": {"@type": "BusinessAudience", "name": f"{name} units"},
           "areaServed": [{"@type": "City", "name": l["city"]} for l in LOCATIONS], "description": intro}
    notes = f'<div class="ind-note"><b>Good to know.</b> {E(_t(ind.get("notes")))}</div>' if _t(ind.get("notes")) else ""
    first = next((x.get("material") for x in ind.get("scrap") or [] if x.get("material") in mats), "ferrous-scrap")
    photo = mats[first]["img"] if first in mats else "yard"
    s = head(path, title, desc, ld(svc, crumbs_ld([("Home", ""), ("Industries", "industries.html"), (name, path)]), *([faq_ld(faqs)] if faqs else [])), og_img=abs_img(photo)) + header("", "Industries") + phero(
        [("Home", "index.html"), ("Industries", "industries.html"), (name, "")], f"Scrap buyer for {name.lower()} units", E(intro), "", photo,
        f'<div class="h-b"><a class="btn red" href="#quote">Get a quote</a><a class="btn ghost" href="tel:{TEL}">{I["phone"]} {PH}</a></div>') + f'''
<section class="sec"><div class="wrap ind-main">
<div><h2>Scrap we buy from {E(name.lower())} units</h2>
<div class="tbl"><table class="gtab ind-tab"><thead><tr><th scope="col">Scrap</th><th scope="col">What it usually is</th><th scope="col">Category</th></tr></thead><tbody>{rows}</tbody></table></div>
{notes}</div>
<aside class="ind-side"><h2 class="h3">Where we lift</h2>
<p>{E(name)} units across {REGION}, including:</p>
<ul class="chips2">{clusters}</ul>
<a class="lnk" href="service-areas.html">All service areas {I["arrow"]}</a>
<hr><h2 class="h3">Every lifting includes</h2>
<ul class="ticks"><li>{I["check"]} Rate by grade, agreed before lifting</li><li>{I["check"]} Weighbridge slip for every lorry</li><li>{I["check"]} GST invoice and bank payment</li></ul>
<a class="btn red" href="#quote">Get a quote {I["arrow"]}</a></aside>
</div></section>
<section class="sec soft"><div class="wrap"><div class="shead"><div><span class="eyebrow">Process</span><h2>How a lifting works</h2></div></div><ol class="steps">{steps()}</ol></div></section>
{"<section class='sec'><div class='wrap narrow'>" + faq_block(faqs) + "</div></section>" if faqs else ""}
<section class="sec soft" id="quote"><div class="wrap narrow">{quote_form(title=f"Request a quote for your {name.lower()} unit")}</div></section>
<section class="sec"><div class="wrap"><h2 class="h3">Other industries we work with</h2><ul class="ind-links">{others}</ul></div></section>
''' + cta() + footer()
    write(path, s); page(path, "0.7")

def areas_hub():
    title = f"Scrap Buyer Service Areas in {REGION} | Poonam Traders"
    desc = "Industrial scrap lifting in Surat, Bharuch, Dahej, Ankleshwar, Vapi, Sarigam, Valsad, Atul and Navsari GIDC estates."
    cards = "".join(f'''<a class="acard" href="industrial-scrap-buyer-{l["slug"]}.html"><h2 class="h3">{l["city"]}</h2><p>{", ".join(l["areas"][:4])}</p><span class="more">Scrap buyer in {l["city"]} {I["arrow"]}</span></a>''' for l in LOCATIONS)
    s = head("service-areas.html", title, desc, ld(crumbs_ld([("Home", ""), ("Service areas", "service-areas.html")]))) + header("", "Service areas") + phero(
        [("Home", "index.html"), ("Service areas", "")], f"Service areas in {REGION}", "Based in Udhna, Surat. Our lorries lift scrap from industrial estates across six districts.") + f'''
<section class="sec"><div class="wrap"><div class="agrid">{cards}</div></div></section>
''' + map_block() + cta() + footer()
    write("service-areas.html", s); page("service-areas.html", "0.8")

def location_page(l):
    path = f"industrial-scrap-buyer-{l['slug']}.html"
    c = l["city"]
    title = fit([f"Industrial Scrap Buyer in {c}, {l['areas'][0]}{B}", f"Industrial Scrap Buyer in {c}{B}", f"Scrap Buyer in {c}{B}"], 60)
    desc = fit([f"Sell factory scrap in {c}: {', '.join(l['areas'][:n])}. Metal, paper, plastic and e-waste. GST bill, weighbridge weight, bank payment." for n in (3, 2, 1)], 155)
    faqs = [(f"Do you lift scrap from {l['areas'][0]}?", f"Yes. We lift from {l['areas'][0]} and nearby estates including {', '.join(l['areas'][1:4])}. {l['note']}"),
            (f"How fast can you visit a plant in {c}?", "Share photos on WhatsApp for a first rate. For larger lots we fix a site visit within a few working days, often sooner."),
            ("Who pays for transport and loading?", "We arrange lorries and loading labour. Transport is built into our rate, so there is nothing extra to pay.")]
    areas = "".join(f"<li>{a}</li>" for a in l["areas"])
    mats = "".join(f'<li><a href="{m["slug"]}.html">{m["name"]}</a> <span>{m["short"]}</span></li>' for m in MATERIALS)
    near = "".join(f'<li><a href="industrial-scrap-buyer-{x["slug"]}.html">Scrap buyer in {x["city"]}</a></li>' for x in LOCATIONS if x is not l)
    svc = {"@type": "Service", "name": f"Industrial scrap purchase in {c}", "provider": {"@id": BIZ_ID},
           "areaServed": {"@type": "City", "name": c, "containedInPlace": {"@type": "AdministrativeArea", "name": f"{l['district']} district, Gujarat"}},
           "serviceType": "Industrial scrap buying"}
    s = head(path, title, desc, ld(svc, crumbs_ld([("Home", ""), ("Service areas", "service-areas.html"), (c, path)]), faq_ld(faqs))) + header("", "Service areas") + phero(
        [("Home", "index.html"), ("Service areas", "service-areas.html"), (c, "")], f"Industrial scrap buyer in {c}",
        f"Poonam Traders buys scrap from {l['inds']} units in and around {c}. {l['note']}", "", None,
        f'<div class="h-b"><a class="btn red" href="#quote">Get a quote</a><a class="btn ghost" href="tel:{TEL}">{I["phone"]} {PH}</a></div>') + f'''
<section class="sec"><div class="wrap two">
<article class="prose">
<h2>Industrial areas we cover in {c}</h2>
<ul class="cols">{areas}</ul>
<h2>Scrap we buy from {c} units</h2>
<ul class="mlist">{mats}</ul>
<h2>Why {c} companies choose us</h2>
<div class="prs v">{promises()}</div>
{faq_block(faqs)}
</article>
<aside class="side">
<div class="box">{quote_form("", f"Get a quote in {c}")}</div>
<div class="box"><h3>Nearby service areas</h3><ul>{near}</ul></div>
</aside>
</div></section>
''' + cta() + footer()
    s = s.replace(f"<option>{c}</option>", f"<option selected>{c}</option>")
    write(path, s); page(path, "0.8")

from datetime import date as _d
def fdate(s): y, m, d = map(int, s.split("-")); return _d(y, m, d).strftime("%-d %b %Y")
GRADE_COUNT = sum(len(m["grades"]) for m in MATERIALS)

def market_strip():
    if not MARKET.get("enabled") or not MARKET.get("prices"):
        return ""
    cells = "".join(f'<div class="mk"><small>{E(p["metal"])}</small><b>₹{p["inr_per_kg"]:,.0f}<span>/kg</span></b></div>' for p in MARKET["prices"])
    return (f'<div class="market"><div class="mk-h"><span class="live"></span>LME reference · {E(MARKET.get("updated", ""))}</div>'
            f'<div class="mk-row">{cells}</div><p class="mk-n">{E(MARKET.get("note", ""))}</p></div>')

def rates_page():
    title = "Scrap Rates Today in Surat, Price per kg | Poonam Traders"
    desc = fit([f"Indicative scrap rates per kg in Surat and {REGION}: HMS, copper, brass, aluminium, SS 304, OCC, HDPE, batteries. Updated {RATES_UPDATED}.", f"Indicative scrap rates per kg in Surat: HMS, copper, brass, aluminium, SS, OCC, HDPE, batteries. Updated {RATES_UPDATED}."], 155)
    cats = []
    for r in RATES:
        if r[0] not in cats: cats.append(r[0])
    btns = "".join(f'<button type="button" data-f="{c}" aria-pressed="{"true" if c == "All" else "false"}">{c}</button>' for c in ["All"] + cats)
    rows = "".join(f'<tr data-type="{r[0]}"><th scope="row">{r[1]}<small>{r[2]}</small></th><td>{r[0]}</td><td class="rt">₹{r[3]:,} to ₹{r[4]:,}<small>per kg</small></td></tr>' for r in RATES)
    note = ('<div class="notice"><b>Sample rates.</b> These figures show the layout only and are not live prices. Call us for today\'s rate.</div>' if RATES_SAMPLE else "")
    offers = {"@type": "OfferCatalog", "name": "Industrial scrap purchase rates", "itemListElement": [
        {"@type": "Offer", "itemOffered": {"@type": "Product", "name": r[1] + " scrap"}, "priceSpecification": {"@type": "UnitPriceSpecification", "minPrice": r[3], "maxPrice": r[4], "priceCurrency": "INR", "unitText": "kg"}} for r in RATES]}
    faqs = [("How often are the rates updated?", "Metal rates move every day with the market. We update this page regularly, but the rate on the day of lifting is what we confirm on call or WhatsApp."),
            ("Why is my quoted rate different from this page?", "Final rates depend on the grade, cleanliness, quantity and plant location. Large, sorted lots usually get the top of the range."),
            ("Are these rates with GST?", "No. Rates are per kg before GST. GST, TDS and TCS apply as per the rules for each material.")]
    s = head("scrap-rates.html", title, desc, ld(offers, crumbs_ld([("Home", ""), ("Scrap rates", "scrap-rates.html")]), faq_ld(faqs))) + header("", "Scrap rates") + phero(
        [("Home", "index.html"), ("Scrap rates", "")], "Scrap rates today", f"Indicative purchase rates per kg for industrial scrap across {REGION}. Updated {RATES_UPDATED}.", "", None,
        f'<div class="h-b"><a class="btn red" href="contact.html#quote">Get an exact quote</a><a class="btn ghost" href="tel:{TEL}">{I["phone"]} {PH}</a></div>') + f'''
<section class="sec"><div class="wrap two">
<div>{note}
{market_strip()}
<div class="rtools"><div class="filters" role="group" aria-label="Filter rates">{btns}</div>
<label class="rsearch"><span class="sr">Search grade</span><input type="search" id="rsearch" placeholder="Search grade, e.g. copper"></label></div>
<div class="tscroll"><table class="gtab rtab" id="rtab"><thead><tr><th scope="col">Grade</th><th scope="col">Category</th><th scope="col">Rate</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="small">Rates are per kg before GST, for material lifted from your plant in {REGION}. Final rate depends on grade, cleanliness and quantity.</p>
{faq_block(faqs)}
</div>
<aside class="side"><div class="box">{quote_form("", "Get today's rate for your lot")}</div></aside>
</div></section>
''' + cta() + footer()
    write("scrap-rates.html", s); page("scrap-rates.html", "0.9")

def post_card(b, root="", big=False):
    return (f'<a class="pcard{" big" if big else ""}" href="{root}blog/{b["slug"]}.html" data-type="{b["cat"]}"><div class="pc-img">{img(b["img"], b["title"], root, 800, 500, lazy=not big, sizes="(min-width: 1000px) 600px, 100vw")}</div>'
            f'<div class="pc-b"><span class="pc-m"><b>{b["cat"]}</b> · {fdate(b["date"])} · {b["read"]} min read</span><h3>{b["title"]}</h3><p>{b["desc"]}</p><span class="more">Read article {I["arrow"]}</span></div></a>')

def blog_hub():
    title = "Scrap Industry Blog: Grades, GST and Guides | Poonam Traders"
    desc = "Guides for plant, stores and accounts teams on selling industrial scrap: grades, GST and TDS on scrap, dismantling and best practices."
    cats = []
    for b in POSTS:
        if b["cat"] not in cats: cats.append(b["cat"])
    btns = "".join(f'<button type="button" data-f="{c}" aria-pressed="{"true" if c == "All" else "false"}">{c}</button>' for c in ["All"] + cats)
    blog = {"@type": "Blog", "@id": D + "/blog.html#blog", "name": "Poonam Traders blog", "url": D + "/blog.html", "publisher": {"@id": BIZ_ID},
            "blogPost": [{"@type": "BlogPosting", "headline": b["title"], "url": f"{D}/blog/{b['slug']}.html", "datePublished": b["date"]} for b in POSTS]}
    s = head("blog.html", title, desc, ld(blog, crumbs_ld([("Home", ""), ("Blog", "blog.html")]))) + header("", "Blog") + phero(
        [("Home", "index.html"), ("Blog", "")], "Blog and resources", "Practical guides for plant, stores and accounts teams on selling scrap the right way.") + f'''
<section class="sec" aria-labelledby="latest"><div class="wrap">
<h2 id="latest" class="sr">Latest articles</h2>
{post_card(POSTS[0], "", True)}
<div class="filters bf" role="group" aria-label="Filter articles">{btns}</div>
<div class="pgrid" id="pgrid">{"".join(post_card(b) for b in POSTS)}</div>
</div></section>
''' + cta() + footer()
    write("blog.html", s); page("blog.html", "0.7")

def blog_post(b):
    R = "../"; path = f"blog/{b['slug']}.html"
    more = "".join(post_card(x, R) for x in POSTS if x is not b)[:]
    others = [x for x in POSTS if x is not b][:3]
    art = {"@type": "BlogPosting", "headline": b["title"], "description": b["desc"], "datePublished": b["date"], "dateModified": b["date"],
           "author": {"@type": "Organization", "@id": BIZ_ID, "name": "Poonam Traders"}, "publisher": {"@id": BIZ_ID},
           "mainEntityOfPage": f"{D}/{path}", "image": abs_img(b["img"]), "articleSection": b["cat"]}
    mats = "".join(f'<li><a href="{R}{m["slug"]}.html">{m["name"]}</a></li>' for m in MATERIALS)
    s = head(path, fit([b["title"] + B, b["title"]], 60), b["desc"], ld(art, crumbs_ld([("Home", ""), ("Blog", "blog.html"), (b["title"].split(":")[0].strip(), path)])), R, abs_img(b["img"]), "article") + header(R, "Blog") + f'''
<section class="phero"><div class="wrap narrowh">{crumbs([("Home", "index.html"), ("Blog", "blog.html"), (b["title"].split(":")[0].strip(), "")], R)}
<span class="pc-m"><b>{b["cat"]}</b> · {fdate(b["date"])} · {b["read"]} min read</span><h1>{b["title"]}</h1><p class="lead">{b["desc"]}</p></div></section>
<section class="sec"><div class="wrap two">
<article class="prose post"><div class="post-img">{img(b["img"], b["title"], R, 1000, 600, eager=True, sizes="(min-width: 920px) 880px, 100vw")}</div>{b["body"].replace('src="/assets/', 'src="' + R + 'assets/').replace('src="assets/', 'src="' + R + 'assets/')}
<div class="box hl inpost"><h3>Have scrap to clear?</h3><p>Share the material and location and we will come back with a rate and a lifting date.</p><a class="btn red" href="{R}contact.html#quote">Get a quote {I["arrow"]}</a></div>
</article>
<aside class="side">
<div class="box"><h3>Talk to us</h3><p class="big"><a href="tel:{TEL}">{PH}</a></p><p>{C["hours_text"]}</p><a class="btn ghost full" href="{wa()}" target="_blank" rel="noopener">{I["wa"]} WhatsApp</a></div>
<div class="box"><h3>What we buy</h3><ul>{mats}</ul></div>
</aside>
</div></section>
<section class="sec soft"><div class="wrap"><div class="shead"><div><span class="eyebrow">Keep reading</span><h2>More from the blog</h2></div><p><a class="lnk" href="{R}blog.html">All articles {I["arrow"]}</a></p></div>
<div class="pgrid hsc">{"".join(post_card(x, R) for x in others)}</div></div></section>
''' + cta(R) + footer(R)
    write(path, s); page(path, "0.6")

def who_page():
    title = "Who We Are | Poonam Traders, Scrap Buyers in Surat"
    desc = f"Poonam Traders is a family run industrial scrap business in Udhna, Surat, serving factories across {REGION}. Our story, values and leadership."
    since = BIZ["since"]
    stats = [(str(len(LOCATIONS)), "Cities and GIDC belts served"), (str(len(MATERIALS)), "Scrap categories bought"), (f"{GRADE_COUNT}+", "Grades rated separately"), ("7", "Days a week")]
    if since: stats.insert(0, (since, "In the scrap trade since"))
    stats_h = "".join(f'<div class="st"><b>{a}</b><span>{b}</span></div>' for a, b in stats[:4])
    pills = "".join(f"<li>{p}</li>" for p in PILLARS)
    tl = "".join(f'<li><span class="tn">{i + 1:02d}</span><div><h3>{a}</h3><p>{b}</p></div></li>' for i, (a, b) in enumerate(STORY))
    mvg = "".join(f'<div class="mv"><small>{a}</small><h3>{b}</h3><p>{c}</p></div>' for a, b, c in MVG)
    vals = "".join(f'<div class="val"><span>{i + 1:02d}</span><h3>{a}</h3><p>{b}</p></div>' for i, (a, b) in enumerate(VALUES))
    what = "".join(f'<a class="wd" href="{m["slug"]}.html"><h3>{m["name"]}</h3><p>{m["short"]}</p><span class="more">Learn more {I["arrow"]}</span></a>' for m in MATERIALS)
    leads = "".join(f'''<div class="lead-c"><div class="av" aria-hidden="true">{ini}</div><h3>{n}</h3><p class="role">{r}</p><p>{bio}</p>{f'<a class="lnk" href="tel:{ph.replace(" ", "")}">{I["phone"]} {ph}</a>' if ph else ""}</div>''' for n, r, ini, bio, ph in LEADERS)
    inds = "".join(f"<li>{a}</li>" for a, _ in INDUSTRIES)
    faqs = [("Who runs Poonam Traders?", "Poonam Traders is run by Dinesh Prakash Singh and Divyanshu Singh from our yard in Udhna, Surat."),
            ("Where are you based?", f"Our yard is at {C['street']}, Surat {C['postcode']}."),
            ("Which areas do you serve?", "Surat, Bharuch, Dahej, Ankleshwar, Vapi, Valsad, Navsari and the GIDC estates around them."),
            ("Do you buy from households?", "We focus on companies and bulk lots. For small household quantities a local kabadiwala is usually the better option."),
            ("How do I get a quote?", f"Call {PH}, message us on WhatsApp or fill the quote form with your material and location.")]
    people = [{"@type": "Person", "name": n, "jobTitle": r, "worksFor": {"@id": BIZ_ID}} for n, r, *_ in LEADERS]
    s = head("who-we-are.html", title, desc, ld({"@type": "AboutPage", "url": D + "/who-we-are.html", "about": {"@id": BIZ_ID}}, *people, crumbs_ld([("Home", ""), ("About us", "who-we-are.html")]), faq_ld(faqs))) + header("", "Who we are") + f'''
<section class="whero"><div class="wrap">
<div class="wh-t">{crumbs([("Home", "index.html"), ("About us", "")])}
<h1>Clearing South Gujarat's industrial scrap, one lot at a time</h1>
<p class="lead">A family run scrap trading business from Udhna, Surat, buying metal, paper, plastic and e-waste scrap from factories across {REGION}.</p>
<ul class="pills">{pills}</ul>
<div class="h-b"><a class="btn red" href="contact.html#quote">Work with us</a><a class="btn ghost" href="#story">Our story</a></div></div>
<div class="wh-img">{img("yard", "Poonam Traders scrap yard in Udhna, Surat", "", 900, 640, eager=True)}</div>
</div>
<div class="wrap prow">{img("truck", "Scrap lifting lorry", "", 600, 400, sizes="(min-width: 1000px) 300px, 50vw")}{img("inspect", "Inspecting and grading scrap", "", 600, 400, sizes="(min-width: 1000px) 300px, 50vw")}{img("iron", "Sorted ferrous scrap", "", 600, 400, sizes="(min-width: 1000px) 300px, 50vw")}{img("cardboard", "Corrugated box waste", "", 600, 400)}</div>
</section>
<nav class="subnav" aria-label="On this page"><div class="wrap"><a href="#numbers">Numbers</a><a href="#story">Our story</a><a href="#mission">Mission</a><a href="#values">Values</a><a href="#what">What we do</a><a href="#leadership">Leadership</a><a href="#faq">FAQ</a></div></nav>

<section class="sec" id="numbers"><div class="wrap">
<div class="shead"><div><span class="eyebrow">By the numbers</span><h2>Built for plant scrap</h2></div><p>Trusted by textile, chemical, engineering and logistics units from Bharuch to Umbergaon.</p></div>
<div class="stats">{stats_h}</div>
<ul class="itags">{inds}</ul>
</div></section>

<section class="sec soft" id="story"><div class="wrap split top">
<div><span class="eyebrow">Our story</span><h2>From a yard in Udhna to South Gujarat's plants</h2>
<p>Poonam Traders is a family business. What started as buying and sorting scrap in Udhna grew, unit by unit, into a trading business that factories across South Gujarat call when they have scrap to clear.</p>
<p>The approach has stayed the same: weigh it fairly, rate it honestly and keep the paperwork clean.</p></div>
<ol class="tline">{tl}</ol>
</div></section>

<section class="sec" id="mission"><div class="wrap">
<div class="shead"><div><span class="eyebrow">Vision, mission and goal</span><h2>Why we do this</h2></div></div>
<div class="mvg">{mvg}</div>
</div></section>

<section class="sec soft" id="values"><div class="wrap">
<div class="shead"><div><span class="eyebrow">Core values</span><h2>How we work, every lot</h2></div></div>
<div class="vals">{vals}</div>
</div></section>

<section class="sec" id="what"><div class="wrap">
<div class="shead"><div><span class="eyebrow">What we do</span><h2>Scrap we buy</h2></div><p><a class="lnk" href="scrap-rates.html">See today's rates {I["arrow"]}</a></p></div>
<div class="wdo">{what}</div>
</div></section>

<section class="sec soft" id="leadership"><div class="wrap">
<div class="shead"><div><span class="eyebrow">Leadership</span><h2>The people behind Poonam Traders</h2></div><p>You speak directly with the family that runs the business, from the first call to the last lorry.</p></div>
<div class="leads">{leads}</div>
</div></section>

<section class="sec" id="faq"><div class="wrap narrow">{faq_block(faqs)}</div></section>

<section class="cta"><div class="wrap">
<div><h2>Let's clear your plant scrap, together</h2><p>Tell us what you have and where. We will take it from there.</p></div>
<div class="cta-b"><a class="btn red" href="contact.html#quote">Contact us {I["arrow"]}</a><a class="btn light" href="tel:{TEL}">{I["phone"]} {PH}</a></div>
</div></section>
''' + footer()
    write("who-we-are.html", s); page("who-we-are.html", "0.7")

def contact_page():
    title = "Contact Poonam Traders | Sell Industrial Scrap in Surat"
    desc = f"Call {PH} or send a bulk scrap quote request. Poonam Traders, Ramshyam Building, Road No. 10, Udhna, Surat 394210."
    s = head("contact.html", title, desc, ld({"@type": "ContactPage", "url": D + "/contact.html", "about": {"@id": BIZ_ID}}, crumbs_ld([("Home", ""), ("Contact", "contact.html")]))) + header("", "Contact") + phero(
        [("Home", "index.html"), ("Contact", "")], "Get a quote for your scrap", "Fill the form and it opens a WhatsApp chat with the details filled in. Or call us directly.") + f'''
<section class="sec"><div class="wrap two">
<div>{quote_form("", "Bulk scrap quote request")}</div>
<aside class="side">
<div class="box"><h3>Call for a quote</h3><p class="big"><a href="tel:{TEL}">{PH}</a></p><p>Dinesh Prakash Singh</p><a class="btn ghost full" href="{wa()}" target="_blank" rel="noopener">{I["wa"]} WhatsApp</a></div>
<div class="box"><h3>Yard address</h3><address>Poonam Traders<br>{C["street"]}<br>Surat, Gujarat {C["postcode"]}</address><p>{C["hours_text"]}</p><a class="lnk" href="{MAPS}" target="_blank" rel="noopener">Open in Google Maps {I["arrow"]}</a></div>
</aside>
</div></section>
''' + map_block() + footer()
    write("contact.html", s); page("contact.html", "0.8")

# ---------- page builder (Pages CMS: Custom pages) ----------
def _btn(t, u, cls="btn red"):
    return f'<a class="{cls}" href="{E(u)}">{E(t)} {I["arrow"]}</a>' if _t(t) and _t(u) else ""

def section_html(b, where):
    t = _t(b.get("type")); h = E(_t(b.get("heading")))
    h2 = f"<h2>{h}</h2>" if h else ""
    if t == "text":
        return f'<section class="sec"><div class="wrap narrow prose">{h2}{b.get("body") or ""}</div></section>'
    if t == "image_text":
        pic = img(b["image"], _t(b.get("image_alt")) or _t(b.get("heading")), "", 900, 640, sizes="(min-width: 1000px) 50vw, 100vw") if _t(b.get("image")) else ""
        rev = " rev" if _t(b.get("image_side")) == "right" else ""
        return (f'<section class="sec"><div class="wrap cp-it{rev}"><div class="cp-img">{pic}</div>'
                f'<div class="prose">{h2}{b.get("body") or ""}{_btn(b.get("button_text"), b.get("button_link"))}</div></div></section>')
    if t == "cards":
        cards = "".join(
            (f'<a class="cp-card" href="{E(_t(x.get("link")))}">' if _t(x.get("link")) else '<div class="cp-card">')
            + f'<h3>{E(_t(x.get("title")))}</h3><p>{E(_t(x.get("text")))}</p>'
            + (f'<span class="more">Learn more {I["arrow"]}</span></a>' if _t(x.get("link")) else "</div>")
            for x in b.get("items") or [] if _t(x.get("title")))
        intro = f'<p class="lead">{E(_t(b.get("intro")))}</p>' if _t(b.get("intro")) else ""
        return f'<section class="sec soft"><div class="wrap">{h2}{intro}<div class="cp-cards">{cards}</div></div></section>'
    if t == "steps":
        li = "".join(f'<li><span class="sn">{i + 1:02d}</span><h3>{E(_t(x.get("title")))}</h3><p>{E(_t(x.get("text")))}</p></li>' for i, x in enumerate(b.get("items") or []) if _t(x.get("title")))
        return f'<section class="sec"><div class="wrap">{h2}<ol class="steps">{li}</ol></div></section>'
    if t == "faq":
        qs = [(E(_t(x.get("q"))), E(_t(x.get("a")))) for x in b.get("items") or [] if _t(x.get("q")) and _t(x.get("a"))]
        return f'<section class="sec"><div class="wrap narrow">{faq_block(qs, h or "Frequently asked questions")}</div></section>' if qs else ""
    if t == "materials":
        return f'<section class="sec"><div class="wrap">{h2 or "<h2>Scrap we buy</h2>"}<div class="mgrid">{mat_cards()}</div></div></section>'
    if t == "areas":
        return map_block()
    if t == "quote_form":
        return f'<section class="sec soft"><div class="wrap narrow">{quote_form(title=_t(b.get("heading")) or "Request a bulk scrap quote")}</div></section>'
    if t == "cta":
        return (f'<section class="cta"><div class="wrap"><div>{h2 or "<h2>Have scrap piling up at your plant?</h2>"}<p>{E(_t(b.get("text")))}</p></div>'
                f'<div class="cta-b">{_btn(_t(b.get("button_text")) or "Get a quote", _t(b.get("button_link")) or "/contact/#quote")}</div></div></section>')
    if t == "html":
        return b.get("html") or ""
    print(f"WARNING: unknown section type '{t}' on {where}, skipped")
    return ""

def custom_page(cp):
    if cp.get("skip"): return
    path = cp["slug"] + ".html"
    title = _t(cp.get("title")) or cp["slug"].replace("-", " ").title()
    intro = _t(cp.get("intro"))
    secs = cp.get("sections") or []
    faqs = [(_t(x.get("q")), _t(x.get("a"))) for b in secs if _t(b.get("type")) == "faq" for x in b.get("items") or [] if _t(x.get("q")) and _t(x.get("a"))]
    auto = [crumbs_ld([("Home", ""), (title, path)])] + ([faq_ld(faqs)] if faqs else [])
    desc = _t(cp.get("seo_description")) or (intro[:150].rsplit(" ", 1)[0] if len(intro) > 150 else intro) or title
    s = head(path, fit([title + B, title], 60), desc, ld(*auto), og_img=abs_img(cp["hero_image"]) if _t(cp.get("hero_image")) else None) + header("", "") + phero(
        [("Home", "index.html"), (title, "")], E(title), E(intro), photo=_t(cp.get("hero_image")) or None)
    body = "".join(section_html(b, path) for b in secs)
    if not any(_t(b.get("type")) == "cta" for b in secs): body += cta()
    write(path, s + body + footer()); page(path, "0.7")

def extras():
    global ROUTES
    if ROUTES is None: ROUTES = build_routes()
    urls = "".join(f"<url><loc>{D}{ROUTES[p]}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>" for p, pr in PAGES)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {D}/sitemap.xml\n")
    write("assets/logo.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">' + MARK[MARK.index(">") + 1:])

if __name__ == "__main__":
    if os.path.exists(OUT): shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    open(os.path.join(OUT, "assets", "style.css"), "w", encoding="utf-8").write(CSS_MIN)
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    for f in ("favicon.ico", "site.webmanifest"):
        if os.path.exists(os.path.join(ROOT, f)): shutil.copy(os.path.join(ROOT, f), os.path.join(OUT, f))
    home(); materials_hub()
    for m in MATERIALS: material_page(m)
    industries_page()
    for i in IND: industry_page(i)
    areas_hub()
    for l in LOCATIONS: location_page(l)
    rates_page(); blog_hub()
    for b in POSTS: blog_post(b)
    who_page(); contact_page(); brand_page()
    for cp in CUSTOM_PAGES: custom_page(cp)
    extras()
    nf = head("404.html", "Page not found | Poonam Traders", "This page does not exist. Go to the Poonam Traders home page or call for a scrap quote.", ld()).replace('content="index, follow, max-image-preview:large"', 'content="noindex"').replace(f'<link rel="canonical" href="{D}/404.html">\n', "").replace(f'<meta property="og:url" content="{D}/404.html">\n', "") + header() + f'''
<section class="phero"><div class="wrap"><h1>Page not found</h1><p class="lead">The page you were looking for has moved or does not exist.</p>
<div class="h-b"><a class="btn red" href="index.html">Go to home</a><a class="btn ghost" href="tel:{TEL}">{I["phone"]} {PH}</a></div></div></section>
''' + footer()
    write("404.html", nf)
    print("built", len(PAGES), "pages")
