# -*- coding: utf-8 -*-
"""Loads everything the site needs from the content/ folder (edited in Pages CMS)."""
import os, json, re, glob

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CONTENT = os.path.join(ROOT, "content")


def _j(name):
    with open(os.path.join(CONTENT, name), encoding="utf-8") as f:
        return json.load(f)


def px(i, w=1200):
    return f"https://images.pexels.com/photos/{i}/pexels-photo-{i}.jpeg?auto=compress&cs=tinysrgb&w={w}"


S = _j("settings.json")
C = {
    "domain": S["domain"].rstrip("/"),
    "street": S["street"], "postcode": S["postcode"], "city": S.get("city", "Surat"),
    "phone_display": S["phone_display"], "phone_tel": S["phone_tel"], "whatsapp": S["whatsapp"],
    "hours_text": S["hours_text"], "hours_schema": S["hours_schema"],
    "contact_person": S.get("contact_person", ""),
    "ga": (S.get("google_analytics_id") or "").strip(),
    "gsc": (S.get("gsc_verification") or "").strip(),
}
REGION = S.get("region", "South Gujarat")
BIZ = {"since": str(S.get("since") or ""), "gst": S.get("gstin") or "", "dismantling": bool(S.get("show_dismantling", True))}

_r = _j("rates.json")
RATES_UPDATED = _r.get("updated", "")
RATES_SAMPLE = bool(_r.get("show_sample_notice", False))
RATES = [(r["category"], r["grade"], r.get("source", ""), int(r["low"]), int(r["high"])) for r in _r["rates"]]

HOME = _j("home.json")
if HOME.get("sell_photo"): HOME["sell_image"] = HOME["sell_photo"]
HOME_FAQ = [(f["q"], f["a"]) for f in HOME.get("faqs", [])]

_p = _j("process.json")
PROMISES = [(x["title"], x["text"]) for x in _p["promises"]]
STEPS = [(x["title"], x["text"]) for x in _p["steps"]]

MATERIALS = []
for m in _j("materials.json")["materials"]:
    if m["slug"] == "plant-dismantling" and not BIZ["dismantling"]:
        continue
    MATERIALS.append({"slug": m["slug"], "name": m["name"], "short": m["short"], "img": m.get("photo") or m.get("image") or "yard",
                      "kw": m.get("keyword", m["name"]), "lead": m["lead"],
                      "grades": [(g["grade"], g.get("sources", "")) for g in m.get("grades", [])],
                      "faqs": [(f["q"], f["a"]) for f in m.get("faqs", [])],
                      "seo": {k: m.get(k) for k in ("seo_title", "seo_description", "schema", "structured_data", "noindex")}})
MAT = {m["slug"]: m for m in MATERIALS}

IND = [x for x in _j("industries.json")["industries"] if x.get("name")]
for _x in IND:
    _x["slug"] = re.sub(r"[^a-z0-9-]+", "-", (_x.get("slug") or _x["name"]).lower()).strip("-")
    _x["seo"] = {k: _x.get(k) for k in ("seo_title", "seo_description", "schema", "structured_data", "noindex")}
INDUSTRIES = [(x["name"], x.get("text", "")) for x in IND]

LOCATIONS = [{"slug": l["slug"], "city": l["city"], "district": l.get("district", l["city"]), "areas": l["areas"],
              "inds": l["industries"], "note": l["note"], "rate_adjust": l.get("rate_adjust", 0),
              "seo": {k: l.get(k) for k in ("seo_title", "seo_description", "schema", "structured_data", "noindex")}} for l in _j("locations.json")["locations"]]

_a = _j("about.json")
PILLARS = _a.get("pillars", [])
LEADERS = [(x["name"], x["role"], x.get("initials") or "".join(w[0] for w in x["name"].split()[:2]).upper(), x.get("bio", ""), x.get("phone") or None) for x in _a["leaders"]]
VALUES = [(x["title"], x["text"]) for x in _a["values"]]
STORY = [(x["title"], x["text"]) for x in _a["story"]]
MVG = [(x["label"], x["title"], x["text"]) for x in _a["vision_mission"]]

MARKET = _j("market.json")


def _front(text):
    """Very small front matter reader (YAML subset written by Pages CMS)."""
    meta, body = {}, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if m:
        try:
            import yaml
            meta = yaml.safe_load(m.group(1)) or {}
        except Exception:
            for line in m.group(1).splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"')
        body = m.group(2)
    return meta, body


def _to_html(body):
    try:
        import markdown
        return markdown.markdown(body, extensions=["extra", "sane_lists"])
    except Exception:
        return body


POSTS = []
for path in glob.glob(os.path.join(CONTENT, "posts", "*.md")):
    meta, body = _front(open(path, encoding="utf-8").read())
    if meta.get("draft"):
        continue
    slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", os.path.splitext(os.path.basename(path))[0])
    d = meta.get("date")
    d = d.isoformat() if hasattr(d, "isoformat") else str(d or "2026-01-01")[:10]
    POSTS.append({"slug": slug, "title": meta.get("title", slug), "desc": meta.get("description", ""), "date": d,
                  "cat": meta.get("category", "Guides"), "read": int(meta.get("read_minutes") or 4),
                  "img": meta.get("photo") or meta.get("image") or "inspect", "body": _to_html(body),
                  "seo": {k: meta.get(k) for k in ("seo_title", "schema", "structured_data", "noindex")}})
POSTS.sort(key=lambda p: p["date"], reverse=True)


try:
    PAGESEO = _j("pages.json")
except FileNotFoundError:
    PAGESEO = {}

# Header menu, footer columns and buttons (Pages CMS: Menu and footer)
try:
    NAV = _j("navigation.json")
except FileNotFoundError:
    NAV = {}

# Pages made with the page builder (Pages CMS: Custom pages), one JSON file each
CUSTOM_PAGES = []
for path in sorted(glob.glob(os.path.join(CONTENT, "custom-pages", "*.json"))):
    try:
        with open(path, encoding="utf-8") as f:
            pg = json.load(f)
    except Exception as e:
        print(f"WARNING: skipped {os.path.basename(path)}: {e}")
        continue
    if pg.get("draft"):
        continue
    slug = re.sub(r"[^a-z0-9-]+", "-", (pg.get("slug") or os.path.splitext(os.path.basename(path))[0]).lower()).strip("-")
    if slug:
        pg["slug"] = slug
        CUSTOM_PAGES.append(pg)
