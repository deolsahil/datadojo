"""Collect the latest Data, AI, ML and Quantum news from official sources into one news.json.

Run by .github/workflows/news.yml every few hours; the app downloads the result. Standard library only.
  python news/build.py OUT.json [PREVIOUS.json]
A source that fails this run keeps its items from PREVIOUS, so one broken feed never empties the page.
Only headlines, short summaries and links are kept: readers open the full article at the source.
"""
import datetime as dt, email.utils, html, json, re, sys, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

SOURCES = [  # (name, category, kind, url)
    ("Anthropic", "ai", "anthropic", "https://www.anthropic.com/news"),
    ("OpenAI", "ai", "feed", "https://openai.com/news/rss.xml"),
    ("Google DeepMind", "ai", "feed", "https://deepmind.google/blog/rss.xml"),
    ("Google Research", "ml", "feed", "https://research.google/blog/rss/"),
    ("Hugging Face", "ml", "feed", "https://huggingface.co/blog/feed.xml"),
    ("AWS Machine Learning", "ml", "feed", "https://aws.amazon.com/blogs/machine-learning/feed/"),
    ("NVIDIA", "ai", "feed", "https://blogs.nvidia.com/feed/"),
    ("Databricks", "data", "feed", "https://www.databricks.com/feed"),
    ("Snowflake", "data", "feed", "https://www.snowflake.com/feed/"),
    ("The Quantum Insider", "quantum", "feed", "https://thequantuminsider.com/feed/"),
]
PER_SOURCE, KEEP_DAYS, MAX_ITEMS = 15, 60, 200
OVERRIDES = Path(__file__).with_name("overrides.json")  # {"hide": [url, ...], "pin": [url, ...]}
UA = {"User-Agent": "Mozilla/5.0 (compatible; DataDojo-news/1.0; +https://datadojo-site.vercel.app)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def text(s, limit=280):
    """Plain text from HTML, cut at a word boundary."""
    s = html.unescape(re.sub(r"<[^>]+>", " ", html.unescape(s or "")))
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"^The post .* appeared first on .*$", "", s)
    return s if len(s) <= limit else s[:limit].rsplit(" ", 1)[0].rstrip(",.;:") + "…"


def when(s):
    """ISO date from RSS (RFC 822), Atom (ISO 8601) or 'Dec 17, 2026'; None if unreadable."""
    s = (s or "").strip()
    for parse in (lambda v: email.utils.parsedate_to_datetime(v), lambda v: dt.datetime.fromisoformat(v.replace("Z", "+00:00")),
                  lambda v: dt.datetime.strptime(v, "%b %d, %Y")):
        try:
            d = parse(s)
            return (d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)).astimezone(dt.timezone.utc).isoformat(timespec="seconds")
        except (TypeError, ValueError, IndexError):
            continue
    return None


def feed(name, cat, url):
    root = ET.fromstring(get(url))
    local = lambda e: e.tag.rsplit("}", 1)[-1]
    out = []
    for e in root.iter():
        if local(e) not in ("item", "entry"):
            continue
        f = {local(c): c for c in e}
        link = f.get("link")
        href = (link.get("href") or link.text or "").strip() if link is not None else ""
        title = text(f["title"].text if "title" in f else "", 200)
        summary = next((f[k].text for k in ("description", "summary", "content") if k in f and f[k].text), "")
        date = next((when(f[k].text) for k in ("pubDate", "published", "updated", "date") if k in f), None)
        if title and href.startswith("http"):
            out.append({"title": title, "url": href, "source": name, "category": cat, "date": date, "summary": text(summary)})
    return out


def anthropic(name, cat, url):
    """anthropic.com has no feed: read the cards on its news page (headline, summary, date, link)."""
    page = get(url)
    try:  # the sitemap's last-changed date stands in when a card shows none (the featured one)
        lastmod = dict(re.findall(r"<loc>https://www\.anthropic\.com(/[^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", get("https://www.anthropic.com/sitemap.xml")))
    except Exception:
        lastmod = {}
    out, seen = [], set()
    for card in re.findall(r"<article\b.*?</article>", page, re.S):
        head = re.search(r'data-component="Headline"[^>]*>(.*?)</h\d>', card, re.S)
        link = re.search(r'<a[^>]+href="(/[^"#?]+)"[^>]*>\s*<h\d', card) or re.search(r'href="(/news/[a-z0-9-]+)"', card)
        if not head or not link or link.group(1) in seen:
            continue
        path = link.group(1)
        seen.add(path)
        body = re.search(r'<p[^>]*data-component="Body"[^>]*>(.*?)</p>', card, re.S)
        t = re.search(r"<time[^>]*>([^<]+)</time>", card)
        out.append({"title": text(head.group(1), 200), "url": "https://www.anthropic.com" + path, "source": name, "category": cat,
                    "date": when(t.group(1)) if t else when(lastmod.get(path) or lastmod.get("/news" + path)),
                    "summary": text(body.group(1)) if body else ""})
    return out


def main(out_path, previous_path=None):
    now = dt.datetime.now(dt.timezone.utc)
    try:
        previous = json.loads(Path(previous_path).read_text()) if previous_path else {}
    except (OSError, ValueError):
        previous = {}
    over = json.loads(OVERRIDES.read_text()) if OVERRIDES.exists() else {}
    items, status = [], {}
    for name, cat, kind, url in SOURCES:
        try:
            got = (anthropic if kind == "anthropic" else feed)(name, cat, url)
            got.sort(key=lambda i: i["date"] or "", reverse=True)
            got = got[:PER_SOURCE]
            if not got:
                raise ValueError("no items found")
            status[name] = "ok"
        except Exception as e:  # keep what this source had last time
            got = [i for i in previous.get("items", []) if i["source"] == name]
            status[name] = f"failed ({type(e).__name__}: {str(e)[:80]}), kept {len(got)} earlier items"
        for i in got:  # first time we see an undated item, date it now; then it keeps that date
            i["date"] = i["date"] or next((p["date"] for p in previous.get("items", []) if p["url"] == i["url"]), None) or now.isoformat(timespec="seconds")
        items += got
    cutoff = (now - dt.timedelta(days=KEEP_DAYS)).isoformat()
    hide, pin = set(over.get("hide", [])), over.get("pin", [])
    unique = {}
    for i in items:
        if i["url"] not in hide and (i["date"] >= cutoff or i["url"] in pin):
            unique.setdefault(i["url"], i)
    items = sorted(unique.values(), key=lambda i: (i["url"] in pin, i["date"]), reverse=True)[:MAX_ITEMS]
    for i in items:
        i["pinned"] = i["url"] in pin
    Path(out_path).write_text(json.dumps({"updated": now.isoformat(timespec="seconds"), "sources": status, "items": items}, indent=1))
    for name, s in status.items():
        print(f"{name:22} {s}")
    print(f"{len(items)} items")


if __name__ == "__main__":
    main(*sys.argv[1:3])
