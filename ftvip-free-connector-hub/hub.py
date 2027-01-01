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


def web_search(query, max_results=5):
    """DuckDuckGo ka public HTML raasta — koi key/account nahi chahiye."""
    url = "https://lite.duckduckgo.com/lite/?q=" + urllib.parse.quote(query)
    page = _fetch(url)
    results = []
    for m in re.finditer(
            r'<a[^>]*href="([^"]+)"[^>]*class=[\'"]result-link[\'"][^>]*>(.*?)</a>',
            page):
        link = html.unescape(m.group(1))
        if "uddg=" in link:
            link = urllib.parse.unquote(link.split("uddg=", 1)[1].split("&")[0])
        title = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        results.append({"title": title, "url": link})
        if len(results) >= int(max_results):
            break
    return {"query": query, "results": results}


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
                                         "version": "1.0.0"}}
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
