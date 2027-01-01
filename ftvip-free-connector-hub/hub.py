#!/usr/bin/env python3
"""FTVIP Free Connector Hub — muft, local, baghair key/account ke chalne wala
chhota MCP connector hub.

Perplexity jaisi services Computer mein mazeed connectors/plugins add karne
par paid plan (Pro/Max) ki gate lagati hain. Ye hub wohi aam connector walay
kaam — tasks, notes, calculator, date/time, text tools, web fetch/search —
local aur muft deta hai. Ye kisi paid service ke andar ka bypass NAHI hai;
ye alag se chalne wala muft badal hai.

Sirf Python standard library. Koi personal data, email, phone, password ya
token is code mein nahi hai. Data sirf local SQLite file mein rehta hai.
"""
import ast
import datetime as dt
import html
import json
import operator
import os
import re
import sqlite3
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("FTVIP_HUB_DB", os.path.join(HERE, "hub-data.sqlite"))
REGISTRY_PATH = os.path.join(HERE, "registry.json")
AGENTS_DIR = os.environ.get(
    "CLAUDE_AGENTS_DIR", os.path.expanduser("~/.claude/agents"))


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS tasks "
                 "(id INTEGER PRIMARY KEY, title TEXT, done INTEGER DEFAULT 0, "
                 "created TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS notes "
                 "(id INTEGER PRIMARY KEY, title TEXT, body TEXT, created TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS fitness "
                 "(id INTEGER PRIMARY KEY, activity TEXT, minutes REAL, "
                 "distance_km REAL, day TEXT, created TEXT)")
    return conn


def now_iso():
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="seconds")


# ---------- tasks / notes ----------
def task_add(title):
    conn = db()
    cur = conn.execute("INSERT INTO tasks(title, created) VALUES (?, ?)",
                       (title, now_iso()))
    conn.commit()
    return {"id": cur.lastrowid, "title": title, "done": False}


def task_list(include_done=True):
    conn = db()
    rows = conn.execute("SELECT id, title, done FROM tasks ORDER BY id").fetchall()
    return [{"id": r[0], "title": r[1], "done": bool(r[2])}
            for r in rows if include_done or not r[2]]


def task_done(task_id):
    conn = db()
    cur = conn.execute("UPDATE tasks SET done=1 WHERE id=?", (int(task_id),))
    conn.commit()
    return {"id": int(task_id), "updated": cur.rowcount > 0}


def note_add(title, body):
    conn = db()
    cur = conn.execute("INSERT INTO notes(title, body, created) VALUES (?, ?, ?)",
                       (title, body, now_iso()))
    conn.commit()
    return {"id": cur.lastrowid, "title": title}


def note_search(query=""):
    conn = db()
    rows = conn.execute(
        "SELECT id, title, body FROM notes WHERE title LIKE ? OR body LIKE ? "
        "ORDER BY id", (f"%{query}%", f"%{query}%")).fetchall()
    return [{"id": r[0], "title": r[1], "body": r[2]} for r in rows]


# ---------- calculator (safe AST, eval nahi) ----------
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod, ast.Pow: operator.pow,
        ast.USub: operator.neg, ast.UAdd: operator.pos}


def _eval(node):
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    raise ValueError("Sirf numbers aur + - * / // % ** allowed hain")


def calculate(expression):
    return {"expression": expression,
            "result": _eval(ast.parse(expression, mode="eval"))}


# ---------- date / time ----------
def datetime_now(timezone_name="Asia/Karachi"):
    try:
        from zoneinfo import ZoneInfo
        tz = ZoneInfo(timezone_name)
    except Exception:
        tz = dt.timezone.utc
        timezone_name = "UTC"
    return {"timezone": timezone_name,
            "now": dt.datetime.now(tz).isoformat(timespec="seconds")}


def date_add(date_str, days):
    d = dt.date.fromisoformat(date_str) + dt.timedelta(days=int(days))
    return {"date": d.isoformat(), "weekday": d.strftime("%A")}


def date_diff(start, end):
    delta = dt.date.fromisoformat(end) - dt.date.fromisoformat(start)
    return {"days": delta.days}


# ---------- text tools ----------
def text_stats(text):
    words = re.findall(r"\S+", text)
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    return {"characters": len(text), "words": len(words),
            "sentences": len(sentences),
            "reading_minutes": round(len(words) / 200, 2)}


def slugify(text):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return {"slug": slug}


def summarize(text, max_sentences=3):
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    if len(sentences) <= max_sentences:
        return {"summary": text.strip()}
    freq = {}
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        freq[w] = freq.get(w, 0) + 1
    scored = sorted(
        range(len(sentences)),
        key=lambda i: sum(freq.get(w, 0)
                          for w in re.findall(r"[a-z0-9]+", sentences[i].lower())),
        reverse=True)[:max_sentences]
    return {"summary": " ".join(sentences[i] for i in sorted(scored))}


# ---------- web (public, baghair key) ----------
def _fetch(url, limit=200_000):
    req = urllib.request.Request(url, headers={"User-Agent": "ftvip-free-hub/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read(limit)
    return raw.decode("utf-8", errors="replace")


def web_fetch(url):
    if not url.startswith(("http://", "https://")):
        raise ValueError("Sirf http/https URL allowed hai")
    page = _fetch(url)
    page = re.sub(r"(?is)<(script|style).*?</\1>", " ", page)
    text = html.unescape(re.sub(r"(?s)<[^>]+>", " ", page))
    text = re.sub(r"\s+", " ", text).strip()
    return {"url": url, "text": text[:8000]}


def _bing_search(query, max_results):
    url = "https://www.bing.com/search?q=" + urllib.parse.quote(query)
    req = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) "
                                    "AppleWebKit/537.36"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        page = resp.read(600_000).decode("utf-8", errors="replace")
    results = []
    for block in re.findall(r'(?is)<li class="b_algo".*?</li>', page):
        m = re.search(r'(?is)<h2[^>]*>\s*<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',
                      block)
        if not m:
            continue
        snip = re.search(r"(?is)<p[^>]*>(.*?)</p>", block)
        results.append({
            "title": _clean_text(m.group(2)),
            "url": html.unescape(m.group(1)),
            "snippet": _clean_text(snip.group(1))[:300] if snip else ""})
        if len(results) >= int(max_results):
            break
    return results


def web_search(query, max_results=5):
    """Public HTML search — koi key/account nahi. Pehle DuckDuckGo Lite,
    khaali/block ho to Bing public results fallback."""
    url = "https://lite.duckduckgo.com/lite/?q=" + urllib.parse.quote(query)
    try:
        page = _fetch(url)
    except Exception:
        page = ""
    snippets = [html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
                for s in re.findall(
                    r'class=[\'"]result-snippet[\'"][^>]*>(.*?)</td>',
                    page, flags=re.S)]
    results = []
    for m in re.finditer(
            r'<a[^>]*href="([^"]+)"[^>]*class=[\'"]result-link[\'"][^>]*>(.*?)</a>',
            page):
        link = html.unescape(m.group(1))
        if "uddg=" in link:
            link = urllib.parse.unquote(link.split("uddg=", 1)[1].split("&")[0])
        title = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        idx = len(results)
        results.append({"title": title, "url": link,
                        "snippet": snippets[idx] if idx < len(snippets) else ""})
        if len(results) >= int(max_results):
            break
    source = "DuckDuckGo Lite"
    if not results:
        try:
            results = _bing_search(query, max_results)
            source = "Bing public results"
        except Exception:
            results = []
    return {"query": query, "count": len(results), "source": source,
            "results": results,
            "note": "Exa jaisi paid search API ka muft badal: public web search, "
                    "baghair key/account. Asal Exa ke andar connect nahi hua."}


# ---------- paid services ke muft badal ----------
def _clean_text(fragment):
    return html.unescape(re.sub(r"<[^>]+>", " ", fragment)).strip()


def seo_check(url):
    """Ahrefs badal: public page ka basic SEO check, baghair account/key.
    Backlinks/keyword database Ahrefs ki paid cheez hai, ye us ka dawa nahi."""
    if not url.startswith(("http://", "https://")):
        raise ValueError("Sirf http/https URL allowed hai")
    page = _fetch(url)
    title_m = re.search(r"(?is)<title[^>]*>(.*?)</title>", page)
    title = _clean_text(title_m.group(1)) if title_m else ""
    desc_m = re.search(
        r'(?is)<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)', page) \
        or re.search(
        r'(?is)<meta[^>]+content=["\']([^"\']*)["\'][^>]+name=["\']description["\']', page)
    description = html.unescape(desc_m.group(1)).strip() if desc_m else ""
    headings = {}
    for level in (1, 2, 3):
        found = re.findall(rf"(?is)<h{level}[^>]*>(.*?)</h{level}>", page)
        headings[f"h{level}"] = [_clean_text(h)[:120] for h in found[:10]]
        headings[f"h{level}_count"] = len(found)
    links = re.findall(r'(?is)<a[^>]+href=["\']([^"\']+)', page)
    host = urllib.parse.urlparse(url).netloc
    internal = sum(1 for l in links
                   if l.startswith("/") or urllib.parse.urlparse(l).netloc == host)
    images = re.findall(r"(?is)<img\b[^>]*>", page)
    missing_alt = sum(1 for i in images if not re.search(r'alt=["\'][^"\']+', i))
    base = f"{urllib.parse.urlparse(url).scheme}://{host}"
    checks = {}
    for name in ("robots.txt", "sitemap.xml"):
        try:
            body = _fetch(f"{base}/{name}", limit=20_000)
            checks[name] = {"present": bool(body.strip()), "bytes": len(body)}
        except Exception as exc:  # noqa: BLE001
            checks[name] = {"present": False, "error": str(exc)[:120]}
    issues = []
    if not title:
        issues.append("Title tag missing hai")
    elif len(title) > 60:
        issues.append("Title 60 characters se lamba hai")
    if not description:
        issues.append("Meta description missing hai")
    if headings["h1_count"] != 1:
        issues.append(f"H1 count {headings['h1_count']} hai, aam tor par 1 hona chahiye")
    if missing_alt:
        issues.append(f"{missing_alt} images par alt text missing hai")
    if not checks["robots.txt"]["present"]:
        issues.append("robots.txt nahi mila")
    if not checks["sitemap.xml"]["present"]:
        issues.append("sitemap.xml nahi mila")
    return {"url": url, "title": title, "title_length": len(title),
            "meta_description": description,
            "meta_description_length": len(description),
            "headings": headings,
            "links": {"total": len(links), "internal": internal,
                      "external": len(links) - internal},
            "images": {"total": len(images), "missing_alt": missing_alt},
            "site_files": checks, "issues": issues,
            "note": "Ahrefs ka muft badal sirf public page SEO check hai; "
                    "backlinks/keyword data is mein nahi."}


def docs_search(folder, query, max_results=10):
    """Context7 badal: local folder ki markdown/text docs mein search."""
    root = os.path.abspath(os.path.expanduser(str(folder)))
    if not os.path.isdir(root):
        raise ValueError("Folder nahi mila")
    needle = str(query).lower()
    results, scanned = [], 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")
                       and d not in ("node_modules", "__pycache__")]
        for name in sorted(filenames):
            if not name.lower().endswith((".md", ".txt", ".rst")):
                continue
            path = os.path.join(dirpath, name)
            scanned += 1
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    for lineno, line in enumerate(fh, 1):
                        if needle in line.lower():
                            results.append({
                                "file": os.path.relpath(path, root),
                                "line": lineno,
                                "snippet": line.strip()[:200]})
                            if len(results) >= int(max_results):
                                return {"folder": root, "query": query,
                                        "files_scanned": scanned,
                                        "results": results}
            except OSError:
                continue
    return {"folder": root, "query": query, "files_scanned": scanned,
            "results": results,
            "note": "Context7 ka muft badal: apni local docs search, "
                    "online library docs ka dawa nahi."}


def voice_script_planner(text, language="Roman Urdu", words_per_minute=130):
    """Speko badal: voice/TTS ke liye script plan. Asal call/awaaz nahi banti."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    if not sentences:
        sentences = [text.strip()] if text.strip() else []
    wpm = max(60, min(220, int(words_per_minute)))
    chunks, current = [], []
    for sentence in sentences:
        current.append(sentence)
        if len(" ".join(current).split()) >= 35:
            chunks.append(" ".join(current))
            current = []
    if current:
        chunks.append(" ".join(current))
    words = len(text.split())
    return {"language": language, "words": words,
            "estimated_seconds": round(words / wpm * 60, 1),
            "words_per_minute": wpm,
            "chunks": [{"part": i + 1, "text": c,
                        "pause_after_seconds": 0.6 if i < len(chunks) - 1 else 0}
                       for i, c in enumerate(chunks)],
            "checklist": ["Har chunk saaf aur aahista parho",
                          "Numbers aur naam pehle check karo",
                          "Background shor band karo",
                          "Recording ke baad sun kar ghalti theek karo"],
            "note": "Speko ka muft badal sirf script plan hai; asal voice "
                    "call ya TTS awaaz is tool se nahi banti."}


def tiktok_ad_planner(product, budget=0, objective="sales", days=7):
    """TikTok for Business badal: ad plan/checklist. Asal ads account nahi."""
    total = float(budget or 0)
    days = max(1, int(days))
    split = {"testing_creative": 0.4, "winner_scaling": 0.45,
             "retargeting": 0.15}
    return {"product": product, "objective": objective, "days": days,
            "total_budget": total,
            "daily_budget": round(total / days, 2) if total else 0,
            "budget_split": {k: round(total * v, 2) for k, v in split.items()},
            "campaign_structure": [
                "1 campaign, 3 ad groups (alag audience/interest)",
                "Har ad group mein 3 short videos (hook pehle 2 second)",
                "2 din baad kamzor video band, jeetne wali par budget barhao"],
            "creative_checklist": [
                "Pehle 2 second mein masla ya faida saaf dikhao",
                "Asal product istemal hota dikhao, jhoota dawa nahi",
                "Captions lazmi, awaaz baghair bhi samajh aaye",
                "Aakhir mein ek saaf action: message, call ya order",
                "Rate/stock wohi likho jo asal mein de sakte ho"],
            "note": "TikTok for Business ka muft badal sirf planner hai; "
                    "asal ads account mein campaign nahi chalta."}


_AUDIO_EXT = (".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac")
_TEXT_EXT = (".txt", ".md", ".srt", ".vtt")


def recording_organizer(folder):
    """Plaud badal: local recordings/transcripts ki list aur jori check."""
    root = os.path.abspath(os.path.expanduser(str(folder)))
    if not os.path.isdir(root):
        raise ValueError("Folder nahi mila")
    audio, transcripts = [], {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for name in sorted(filenames):
            path = os.path.join(dirpath, name)
            stem, ext = os.path.splitext(name)
            ext = ext.lower()
            try:
                stat = os.stat(path)
            except OSError:
                continue
            item = {"file": os.path.relpath(path, root),
                    "size_bytes": stat.st_size,
                    "modified": dt.datetime.fromtimestamp(
                        stat.st_mtime).isoformat(timespec="seconds")}
            if ext in _AUDIO_EXT:
                audio.append({**item, "_stem": stem.lower()})
            elif ext in _TEXT_EXT:
                transcripts[stem.lower()] = item
    recordings = []
    for item in audio:
        stem = item.pop("_stem")
        recordings.append({**item,
                           "transcript": transcripts.get(stem, {}).get("file"),
                           "has_transcript": stem in transcripts})
    return {"folder": root, "recordings": recordings,
            "counts": {"audio": len(recordings),
                       "with_transcript": sum(r["has_transcript"]
                                              for r in recordings),
                       "transcripts": len(transcripts)},
            "note": "Plaud ka muft badal sirf local file organizer hai; "
                    "Plaud device ya us ki cloud recording ka dawa nahi."}


def fitness_log_add(activity, minutes, distance_km=0, day=""):
    """Strava badal: local fitness activity log."""
    day = day or dt.date.today().isoformat()
    dt.date.fromisoformat(day)  # ghalat date par error
    conn = db()
    cur = conn.execute(
        "INSERT INTO fitness(activity, minutes, distance_km, day, created) "
        "VALUES (?, ?, ?, ?, ?)",
        (activity, float(minutes), float(distance_km or 0), day, now_iso()))
    conn.commit()
    return {"id": cur.lastrowid, "activity": activity,
            "minutes": float(minutes), "distance_km": float(distance_km or 0),
            "day": day}


def fitness_summary(days=30):
    """Strava badal: local fitness summary, GPS/social dawa nahi."""
    since = (dt.date.today() - dt.timedelta(days=int(days))).isoformat()
    conn = db()
    rows = conn.execute(
        "SELECT activity, COUNT(*), SUM(minutes), SUM(distance_km) "
        "FROM fitness WHERE day >= ? GROUP BY activity ORDER BY activity",
        (since,)).fetchall()
    by_activity = [{"activity": r[0], "sessions": r[1],
                    "minutes": r[2] or 0, "distance_km": r[3] or 0}
                   for r in rows]
    return {"since": since, "days": int(days),
            "total_sessions": sum(r["sessions"] for r in by_activity),
            "total_minutes": sum(r["minutes"] for r in by_activity),
            "total_distance_km": sum(r["distance_km"] for r in by_activity),
            "by_activity": by_activity,
            "note": "Strava ka muft badal sirf local log hai; GPS tracking, "
                    "segments aur social feed is mein nahi."}


def image_search(query, max_results=5):
    """Unsplash badal: Openverse public API, baghair key (rate limit ho sakti hai)."""
    url = ("https://api.openverse.org/v1/images/?q="
           + urllib.parse.quote(query)
           + f"&page_size={max(1, min(20, int(max_results)))}"
           + "&license_type=all")
    try:
        data = json.loads(_fetch(url, limit=500_000))
    except Exception as exc:  # noqa: BLE001
        # Openverse anonymous rate-limit par Wikimedia Commons fallback
        try:
            params = urllib.parse.urlencode({
                "action": "query", "format": "json", "generator": "search",
                "gsrsearch": query, "gsrnamespace": 6,
                "gsrlimit": max(1, min(20, int(max_results))),
                "prop": "imageinfo", "iiprop": "url|extmetadata"})
            wiki_url = "https://commons.wikimedia.org/w/api.php?" + params
            wiki = json.loads(_fetch(wiki_url, limit=500_000))
            if "error" in wiki:  # search busy ho to ek dafa dobara
                import time
                time.sleep(2)
                wiki = json.loads(_fetch(wiki_url, limit=500_000))
            results = []
            for page in wiki.get("query", {}).get("pages", {}).values():
                info = (page.get("imageinfo") or [{}])[0]
                meta = info.get("extmetadata", {})
                results.append({
                    "title": page.get("title", ""),
                    "url": info.get("url", ""),
                    "landing_page": info.get("descriptionurl", ""),
                    "license": (meta.get("LicenseShortName", {})
                                .get("value", "")),
                    "creator": _clean_text(
                        meta.get("Artist", {}).get("value", ""))})
            return {"query": query, "count": len(results),
                    "source": "Wikimedia Commons", "results": results,
                    "note": "Unsplash ka muft badal open-licensed tasveerein "
                            "hain; license istemal se pehle check karo."}
        except Exception:
            return {"query": query, "results": [],
                    "error": str(exc)[:160],
                    "note": "Open image raasta abhi nahi chala; "
                            "local_image_search istemal karo."}
    results = [{"title": r.get("title") or "",
                "url": r.get("url") or "",
                "landing_page": r.get("foreign_landing_url") or "",
                "license": r.get("license") or "",
                "creator": r.get("creator") or ""}
               for r in data.get("results", [])]
    return {"query": query, "count": len(results), "results": results,
            "note": "Unsplash ka muft badal Openverse ki open-licensed "
                    "tasveerein hain; har tasveer ka license istemal se "
                    "pehle check karo."}


def local_image_search(folder, query=""):
    """Unsplash badal (offline): apni local image library filename search."""
    root = os.path.abspath(os.path.expanduser(str(folder)))
    if not os.path.isdir(root):
        raise ValueError("Folder nahi mila")
    needle = str(query).lower()
    exts = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".svg")
    results = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for name in sorted(filenames):
            if name.lower().endswith(exts) and needle in name.lower():
                path = os.path.join(dirpath, name)
                results.append({"file": os.path.relpath(path, root),
                                "size_bytes": os.path.getsize(path)})
                if len(results) >= 50:
                    return {"folder": root, "query": query, "results": results}
    return {"folder": root, "query": query, "results": results}


# ---------- sab AI ke aam paid kaam ke muft badal ----------
def budget_planner(income, expenses=None):
    """Financial data/CRM paid tools badal: local budget hisaab."""
    income=float(income); expenses=expenses or {}
    if isinstance(expenses,str): expenses=json.loads(expenses)
    total=sum(float(v) for v in expenses.values())
    return {"income":income,"expenses":expenses,"total_expenses":round(total,2),
            "remaining":round(income-total,2),
            "savings_percent":round((income-total)/income*100,2) if income else 0,
            "note":"Local budget planner hai; bank/market/credit data ka dawa nahi."}

def social_post_planner(topic, days=7, platforms=None):
    """Hootsuite/Buffer badal: social content calendar plan, auto-post nahi."""
    platforms=platforms or ["Facebook","Instagram","TikTok","WhatsApp Status"]
    if isinstance(platforms,str): platforms=[p.strip() for p in platforms.split(",") if p.strip()]
    kinds=["Masla aur hal","Asal product dikhao","Customer sawal ka jawab","Peeche ka kaam/process","Rate/quality wazahat","Review ya saboot","Offer aur action"]
    return {"topic":topic,"days":int(days),"platforms":platforms,
      "calendar":[{"day":i+1,"idea":kinds[i%len(kinds)],"caption_hook":f"{topic}: {kinds[i%len(kinds)]}",
                   "checklist":["Asal tasveer/video","Saaf caption","Ek action: message/call"]} for i in range(int(days))],
      "note":"Sirf plan hai; kisi account mein auto-post nahi hota."}

def invoice_calculate(items, tax_percent=0, discount=0):
    """Xero/QuickBooks badal: local invoice hisaab."""
    if isinstance(items,str): items=json.loads(items)
    lines=[]
    for it in items:
        qty=float(it.get("qty",1)); price=float(it.get("price",0))
        lines.append({"name":it.get("name","item"),"qty":qty,"price":price,"amount":round(qty*price,2)})
    subtotal=round(sum(x["amount"] for x in lines),2)
    tax=round((subtotal-float(discount))*float(tax_percent)/100,2)
    return {"items":lines,"subtotal":subtotal,"discount":float(discount),"tax":tax,
            "total":round(subtotal-float(discount)+tax,2),
            "note":"Local hisaab hai; accounting/tax filing ka badal nahi."}

_UNITS={("km","mile"):0.621371,("mile","km"):1.60934,("kg","lb"):2.20462,("lb","kg"):0.453592,
("inch","cm"):2.54,("cm","inch"):0.393701,("feet","meter"):0.3048,("meter","feet"):3.28084,
("liter","gallon"):0.264172,("gallon","liter"):3.78541}
def unit_convert(value, from_unit, to_unit):
    """Paid calculator/converter badal."""
    f=str(from_unit).lower(); t=str(to_unit).lower(); v=float(value)
    if f==t: result=v
    elif (f,t) in _UNITS: result=v*_UNITS[(f,t)]
    elif f in ("celsius","c") and t in ("fahrenheit","f"): result=v*9/5+32
    elif f in ("fahrenheit","f") and t in ("celsius","c"): result=(v-32)*5/9
    else: raise ValueError("Ye conversion support nahi: km/mile, kg/lb, inch/cm, feet/meter, liter/gallon, celsius/fahrenheit")
    return {"value":v,"from":f,"to":t,"result":round(result,6)}


# ---------- Canva badal: design planner + local SVG ----------
_DESIGN_PRESETS = {
    "social_post": {"width": 1080, "height": 1080, "label": "Social post (1:1)"},
    "story": {"width": 1080, "height": 1920, "label": "Story/Reel cover (9:16)"},
    "poster": {"width": 1240, "height": 1748, "label": "Poster A4 print"},
    "logo": {"width": 1024, "height": 1024, "label": "Logo square"},
    "presentation": {"width": 1920, "height": 1080, "label": "Presentation 16:9"},
    "banner": {"width": 1640, "height": 924, "label": "Banner/cover"},
}
_PALETTES = {
    "professional": ["#0F2A43", "#1B7F79", "#F2B705", "#FFFFFF", "#EAF2F8"],
    "warm": ["#5C2E0E", "#C96F2B", "#F2C14E", "#FFF7E8", "#2E1A0F"],
    "fresh": ["#0B3D2E", "#2FA84F", "#B7E4C7", "#FFFFFF", "#F4FFF7"],
    "bold": ["#111111", "#E63946", "#FFD166", "#FFFFFF", "#F1FAEE"],
    "calm": ["#243B53", "#627D98", "#BCCCDC", "#FFFFFF", "#F0F4F8"],
}

def design_planner(title, preset="social_post", mood="professional", subtitle="", call_to_action=""):
    """Canva badal: design brief, size, palette, layout, export checklist.
    Account/MFA/paid plan nahi chahiye. Asal Canva connect ka dawa nahi."""
    p = _DESIGN_PRESETS.get(str(preset).lower())
    if not p:
        raise ValueError("Preset ye hain: " + ", ".join(sorted(_DESIGN_PRESETS)))
    palette = _PALETTES.get(str(mood).lower(), _PALETTES["professional"])
    w, h = p["width"], p["height"]
    return {"title": title, "subtitle": subtitle, "call_to_action": call_to_action,
            "preset": preset, "size": p,
            "color_palette": {"background": palette[0], "primary": palette[1],
                              "accent": palette[2], "text": palette[3],
                              "soft": palette[4]},
            "text_layout": [
                {"zone": "top", "content": "Logo/brand chhota, saaf margin ke saath",
                 "y_percent": 8},
                {"zone": "center", "content": "Bara title, 2 line se zyada nahi",
                 "y_percent": 42, "font_size_px": round(w * 0.075)},
                {"zone": "below_title", "content": "Subtitle ek line mein",
                 "y_percent": 58, "font_size_px": round(w * 0.032)},
                {"zone": "bottom", "content": "Call to action button/patti",
                 "y_percent": 86, "font_size_px": round(w * 0.03)}],
            "safe_margin_px": round(min(w, h) * 0.06),
            "export_checklist": [
                "Title spelling aur number dobara check karo",
                "Asal tasveer/chehra change nahi karna",
                "Contrast check: halka text gehre background par",
                "Social ke liye PNG, print ke liye PDF/SVG",
                "File naam saaf rakho, final version alag save karo"],
            "note": "Canva ka muft badal design planner hai; asal Canva/Mistral "
                    "connect MFA QR par hai, ye tool baghair account design "
                    "brief aur local SVG bana deta hai."}

def design_svg(title, preset="social_post", mood="professional", subtitle="", call_to_action="", output_path=""):
    """Canva badal: local SVG design file banao, baghair account."""
    plan = design_planner(title, preset, mood, subtitle, call_to_action)
    w, h = plan["size"]["width"], plan["size"]["height"]
    c = plan["color_palette"]
    def esc(t):
        return html.escape(str(t), quote=True)
    # Title ko 2 line mein toro
    words = str(title).split()
    mid = (len(words) + 1) // 2
    line1, line2 = " ".join(words[:mid]), " ".join(words[mid:])
    title_fs = round(w * 0.075)
    sub_fs = round(w * 0.032)
    cta = ""
    if call_to_action:
        cta = (f'<rect x="{w*0.22:.0f}" y="{h*0.82:.0f}" width="{w*0.56:.0f}" '
               f'height="{h*0.07:.0f}" rx="{h*0.035:.0f}" fill="{c["accent"]}"/>'
               f'<text x="{w/2:.0f}" y="{h*0.865:.0f}" font-family="Arial, sans-serif" '
               f'font-size="{round(w*0.03)}" font-weight="bold" fill="{c["background"]}" '
               f'text-anchor="middle">{esc(call_to_action)}</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
           f'viewBox="0 0 {w} {h}">'
           f'<rect width="{w}" height="{h}" fill="{c["background"]}"/>'
           f'<rect x="0" y="{h*0.68:.0f}" width="{w}" height="{h*0.02:.0f}" fill="{c["primary"]}"/>'
           f'<circle cx="{w*0.88:.0f}" cy="{h*0.12:.0f}" r="{min(w,h)*0.09:.0f}" fill="{c["accent"]}" opacity="0.85"/>'
           f'<text x="{w/2:.0f}" y="{h*0.38:.0f}" font-family="Arial, sans-serif" '
           f'font-size="{title_fs}" font-weight="bold" fill="{c["text"]}" '
           f'text-anchor="middle">{esc(line1)}</text>'
           + (f'<text x="{w/2:.0f}" y="{h*0.38 + title_fs*1.25:.0f}" font-family="Arial, sans-serif" '
              f'font-size="{title_fs}" font-weight="bold" fill="{c["text"]}" '
              f'text-anchor="middle">{esc(line2)}</text>' if line2 else "")
           + (f'<text x="{w/2:.0f}" y="{h*0.60:.0f}" font-family="Arial, sans-serif" '
              f'font-size="{sub_fs}" fill="{c["soft"]}" text-anchor="middle">{esc(subtitle)}</text>'
              if subtitle else "")
           + cta + "</svg>")
    saved = ""
    if output_path:
        path = os.path.abspath(os.path.expanduser(str(output_path)))
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(svg)
        saved = path
    return {"preset": preset, "width": w, "height": h, "saved_to": saved,
            "svg": svg if not saved else "",
            "note": "Local SVG design ban gaya, baghair Canva account/MFA. "
                    "Browser mein kholo ya PNG/PDF export ke liye istemal karo."}


# ---------- registry / agents ----------
def registry():
    with open(REGISTRY_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def agents_list(limit=20):
    """Claude Code agents registry ka faida: sirf gintee/naam, chalana nahi.
    Agents asal mein tab chalte hain jab Claude Code sign-in/plan ho."""
    if not os.path.isdir(AGENTS_DIR):
        return {"count": 0, "agents": [], "note": "Agents folder nahi mila"}
    names = sorted(f[:-3] for f in os.listdir(AGENTS_DIR) if f.endswith(".md"))
    return {"count": len(names), "agents": names[:int(limit)],
            "note": "Ye sirf registry hai; agents ka chalna Claude Code "
                    "sign-in/plan par hai, yahan se run nahi hote"}


TOOLS = {
    "task_add": (task_add, "Local task add karo", ["title"]),
    "task_list": (task_list, "Local tasks ki list", []),
    "task_done": (task_done, "Task complete mark karo", ["task_id"]),
    "note_add": (note_add, "Local note save karo", ["title", "body"]),
    "note_search": (note_search, "Notes search karo", []),
    "calculate": (calculate, "Safe calculator (+ - * / // % **)", ["expression"]),
    "datetime_now": (datetime_now, "Abhi ka waqt (default Asia/Karachi)", []),
    "date_add": (date_add, "Date mein din jodo/ghatayo", ["date_str", "days"]),
    "date_diff": (date_diff, "Do dates ka farq dinon mein", ["start", "end"]),
    "text_stats": (text_stats, "Words/sentences/reading time", ["text"]),
    "slugify": (slugify, "Text ko URL slug banao", ["text"]),
    "summarize": (summarize, "Extractive summary (local, muft)", ["text"]),
    "web_fetch": (web_fetch, "Public web page ka saaf text, baghair key", ["url"]),
    "web_search": (web_search, "Web search, baghair key/account", ["query"]),
    "registry": (registry, "Paid connector categories aur un ke free badal", []),
    "agents_list": (agents_list, "Claude Code agents registry gintee/naam", []),
    "seo_check": (seo_check, "Ahrefs badal: public page SEO check", ["url"]),
    "docs_search": (docs_search, "Context7 badal: local docs search",
                    ["folder", "query"]),
    "voice_script_planner": (voice_script_planner,
                             "Speko badal: voice script/TTS plan", ["text"]),
    "tiktok_ad_planner": (tiktok_ad_planner,
                          "TikTok for Business badal: ad campaign planner",
                          ["product"]),
    "recording_organizer": (recording_organizer,
                            "Plaud badal: local recording/transcript organizer",
                            ["folder"]),
    "fitness_log_add": (fitness_log_add, "Strava badal: fitness log add",
                        ["activity", "minutes"]),
    "fitness_summary": (fitness_summary, "Strava badal: fitness summary", []),
    "image_search": (image_search, "Unsplash badal: open image search",
                     ["query"]),
    "local_image_search": (local_image_search,
                           "Unsplash badal: local image library search",
                           ["folder"]),
    "budget_planner": (budget_planner, "Financial paid tools badal: budget hisaab", ["income"]),
    "social_post_planner": (social_post_planner, "Hootsuite badal: social calendar plan", ["topic"]),
    "invoice_calculate": (invoice_calculate, "Xero badal: invoice hisaab", ["items"]),
    "unit_convert": (unit_convert, "Paid converter badal: unit conversion", ["value","from_unit","to_unit"]),
    "design_planner": (design_planner, "Canva badal: design brief/size/palette/layout/export checklist", ["title"]),
    "design_svg": (design_svg, "Canva badal: local SVG design file banao", ["title"]),
}


def call_tool(name, arguments):
    fn = TOOLS[name][0]
    return fn(**(arguments or {}))


# ---------- MCP server (stdio JSON-RPC) ----------
def serve_mcp():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        method, mid = msg.get("method"), msg.get("id")
        if mid is None:
            continue
        try:
            if method == "initialize":
                result = {"protocolVersion": "2024-11-05",
                          "capabilities": {"tools": {}},
                          "serverInfo": {"name": "ftvip-free-connector-hub",
                                         "version": "1.3.0"}}
            elif method == "tools/list":
                result = {"tools": [
                    {"name": n, "description": d,
                     "inputSchema": {"type": "object",
                                     "properties": {p: {"type": "string"}
                                                    for p in props},
                                     "required": props}}
                    for n, (_, d, props) in TOOLS.items()]}
            elif method == "tools/call":
                params = msg.get("params", {})
                out = call_tool(params["name"], params.get("arguments"))
                result = {"content": [{"type": "text",
                                       "text": json.dumps(out, ensure_ascii=False)}]}
            elif method == "ping":
                result = {}
            else:
                raise ValueError(f"Unknown method: {method}")
            resp = {"jsonrpc": "2.0", "id": mid, "result": result}
        except Exception as exc:  # noqa: BLE001
            resp = {"jsonrpc": "2.0", "id": mid,
                    "error": {"code": -32000, "message": str(exc)}}
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "call":
        # CLI: python3 hub.py call calculate '{"expression":"2+3*4"}'
        print(json.dumps(call_tool(sys.argv[2],
                                   json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}),
                         ensure_ascii=False, indent=2))
    elif len(sys.argv) > 1 and sys.argv[1] == "tools":
        print("\n".join(sorted(TOOLS)))
    else:
        serve_mcp()
