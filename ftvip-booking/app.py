#!/usr/bin/env python3
"""FTVIP Booking - Arketa ka muft local badal.
Sirf Python standard library + sqlite. Internet/paisa nahi chahiye.
Chalana: python3 app.py  phir browser mein http://127.0.0.1:8765
"""
import html
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "booking.db")
PORT = int(os.environ.get("PORT", "8765"))


def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    con = db()
    con.executescript(
        """
        CREATE TABLE IF NOT EXISTS classes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, kind TEXT NOT NULL DEFAULT 'class',
            starts_at TEXT NOT NULL, capacity INTEGER NOT NULL DEFAULT 10,
            price REAL NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS clients(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, phone TEXT DEFAULT '', email TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS packages(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL REFERENCES clients(id),
            name TEXT NOT NULL, total_sessions INTEGER NOT NULL DEFAULT 1,
            used_sessions INTEGER NOT NULL DEFAULT 0,
            amount REAL NOT NULL DEFAULT 0, status TEXT NOT NULL DEFAULT 'active');
        CREATE TABLE IF NOT EXISTS bookings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER NOT NULL REFERENCES classes(id),
            client_id INTEGER NOT NULL REFERENCES clients(id),
            status TEXT NOT NULL DEFAULT 'booked',
            created_at TEXT NOT NULL DEFAULT (datetime('now')));
        CREATE TABLE IF NOT EXISTS payments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL REFERENCES clients(id),
            amount REAL NOT NULL, method TEXT NOT NULL DEFAULT 'cash',
            note TEXT DEFAULT '',
            created_at TEXT NOT NULL DEFAULT (datetime('now')));
        """
    )
    con.commit()
    con.close()


def esc(v):
    return html.escape(str(v if v is not None else ""))


NAV = """<nav>
<a href="/">Home</a> | <a href="/classes">Classes/Appointments</a> |
<a href="/clients">Clients</a> | <a href="/bookings">Bookings/Waitlist</a> |
<a href="/packages">Packages/Membership</a> | <a href="/payments">Payments</a>
</nav><hr>"""


def page(title, body):
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<title>{esc(title)} - FTVIP Booking</title>"
        "<style>body{font-family:sans-serif;max-width:900px;margin:20px auto;padding:0 12px}"
        "table{border-collapse:collapse;width:100%}td,th{border:1px solid #ccc;padding:6px;text-align:left}"
        "input,select{margin:2px;padding:6px}button{padding:6px 14px}</style></head><body>"
        f"<h1>FTVIP Booking</h1>{NAV}{body}</body></html>"
    )


def table(rows, cols):
    if not rows:
        return "<p>Abhi kuch nahi hai.</p>"
    head = "".join(f"<th>{esc(c)}</th>" for c in cols)
    body = ""
    for r in rows:
        body += "<tr>" + "".join(f"<td>{esc(r[c])}</td>" for c in cols) + "</tr>"
    return f"<table><tr>{head}</tr>{body}</table>"


def options(rows, label):
    return "".join(
        f"<option value='{r['id']}'>{esc(r[label])} (#{r['id']})</option>" for r in rows
    )


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_html(self, body, code=200):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, path):
        self.send_response(303)
        self.send_header("Location", path)
        self.end_headers()

    def do_GET(self):
        path = urlparse(self.path).path
        con = db()
        try:
            if path == "/":
                counts = {
                    t: con.execute(f"SELECT COUNT(*) c FROM {t}").fetchone()["c"]
                    for t in ("classes", "clients", "bookings", "packages", "payments")
                }
                wait = con.execute(
                    "SELECT COUNT(*) c FROM bookings WHERE status='waitlist'"
                ).fetchone()["c"]
                total = con.execute(
                    "SELECT COALESCE(SUM(amount),0) s FROM payments"
                ).fetchone()["s"]
                body = (
                    "<h2>Home</h2><ul>"
                    f"<li>Classes/Appointments: {counts['classes']}</li>"
                    f"<li>Clients: {counts['clients']}</li>"
                    f"<li>Bookings: {counts['bookings']} (waitlist: {wait})</li>"
                    f"<li>Packages/Memberships: {counts['packages']}</li>"
                    f"<li>Payment records: {counts['payments']} (kul: {total})</li></ul>"
                    "<p>Ye Arketa ka muft local badal hai. Asal online payment nahi hota, "
                    "sirf payment ka record save hota hai.</p>"
                )
                return self.send_html(page("Home", body))

            if path == "/classes":
                rows = con.execute(
                    """SELECT c.id,c.name,c.kind,c.starts_at,c.capacity,c.price,
                       (SELECT COUNT(*) FROM bookings b WHERE b.class_id=c.id AND b.status='booked') booked,
                       (SELECT COUNT(*) FROM bookings b WHERE b.class_id=c.id AND b.status='waitlist') waitlist
                       FROM classes c ORDER BY c.starts_at"""
                ).fetchall()
                form = """<h2>Nayi Class / Appointment</h2>
                <form method="post" action="/classes">
                <input name="name" placeholder="Naam (maslan Quran Class)" required>
                <select name="kind"><option value="class">Class</option>
                <option value="appointment">Appointment</option></select>
                <input name="starts_at" placeholder="Waqt (2027-01-05 10:00)" required>
                <input name="capacity" type="number" min="1" value="10" title="Capacity">
                <input name="price" type="number" step="0.01" min="0" value="0" title="Price">
                <button>Banao</button></form>"""
                return self.send_html(page("Classes", form + "<h2>List</h2>" +
                    table(rows, ["id", "name", "kind", "starts_at", "capacity", "price", "booked", "waitlist"])))

            if path == "/clients":
                rows = con.execute("SELECT * FROM clients ORDER BY id").fetchall()
                form = """<h2>Naya Client</h2>
                <form method="post" action="/clients">
                <input name="name" placeholder="Naam" required>
                <input name="phone" placeholder="Phone">
                <input name="email" placeholder="Email">
                <button>Add karo</button></form>"""
                return self.send_html(page("Clients", form + "<h2>List</h2>" +
                    table(rows, ["id", "name", "phone", "email"])))

            if path == "/bookings":
                classes = con.execute("SELECT id,name FROM classes ORDER BY starts_at").fetchall()
                clients = con.execute("SELECT id,name FROM clients ORDER BY name").fetchall()
                rows = con.execute(
                    """SELECT b.id, c.name class_name, cl.name client_name, b.status, b.created_at
                       FROM bookings b JOIN classes c ON c.id=b.class_id
                       JOIN clients cl ON cl.id=b.client_id ORDER BY b.id"""
                ).fetchall()
                form = f"""<h2>Nayi Booking</h2>
                <form method="post" action="/bookings">
                <select name="class_id">{options(classes, 'name')}</select>
                <select name="client_id">{options(clients, 'name')}</select>
                <button>Book karo</button></form>
                <p>Class full ho to booking khud waitlist mein chali jayegi.</p>"""
                return self.send_html(page("Bookings", form + "<h2>List</h2>" +
                    table(rows, ["id", "class_name", "client_name", "status", "created_at"])))

            if path == "/packages":
                clients = con.execute("SELECT id,name FROM clients ORDER BY name").fetchall()
                rows = con.execute(
                    """SELECT p.id, cl.name client_name, p.name, p.total_sessions,
                       p.used_sessions, p.amount, p.status
                       FROM packages p JOIN clients cl ON cl.id=p.client_id ORDER BY p.id"""
                ).fetchall()
                form = f"""<h2>Naya Package / Membership</h2>
                <form method="post" action="/packages">
                <select name="client_id">{options(clients, 'name')}</select>
                <input name="name" placeholder="Package naam" required>
                <input name="total_sessions" type="number" min="1" value="10" title="Sessions">
                <input name="amount" type="number" step="0.01" min="0" value="0" title="Amount">
                <button>Banao</button></form>"""
                return self.send_html(page("Packages", form + "<h2>List</h2>" +
                    table(rows, ["id", "client_name", "name", "total_sessions", "used_sessions", "amount", "status"])))

            if path == "/payments":
                clients = con.execute("SELECT id,name FROM clients ORDER BY name").fetchall()
                rows = con.execute(
                    """SELECT p.id, cl.name client_name, p.amount, p.method, p.note, p.created_at
                       FROM payments p JOIN clients cl ON cl.id=p.client_id ORDER BY p.id"""
                ).fetchall()
                form = f"""<h2>Payment Record</h2>
                <form method="post" action="/payments">
                <select name="client_id">{options(clients, 'name')}</select>
                <input name="amount" type="number" step="0.01" min="0" required placeholder="Amount">
                <select name="method"><option>cash</option><option>bank</option>
                <option>raast</option><option>other</option></select>
                <input name="note" placeholder="Note">
                <button>Record karo</button></form>
                <p>Ye sirf record hai, asal online payment nahi hota.</p>"""
                return self.send_html(page("Payments", form + "<h2>List</h2>" +
                    table(rows, ["id", "client_name", "amount", "method", "note", "created_at"])))

            return self.send_html(page("404", "<p>Page nahi mila.</p>"), 404)
        finally:
            con.close()

    def do_POST(self):
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", "0"))
        data = parse_qs(self.rfile.read(length).decode("utf-8"))

        def get(k, default=""):
            return data.get(k, [default])[0].strip()

        con = db()
        try:
            if path == "/classes":
                con.execute(
                    "INSERT INTO classes(name,kind,starts_at,capacity,price) VALUES(?,?,?,?,?)",
                    (get("name"), get("kind", "class"), get("starts_at"),
                     max(1, int(get("capacity", "10") or 10)),
                     float(get("price", "0") or 0)),
                )
            elif path == "/clients":
                con.execute(
                    "INSERT INTO clients(name,phone,email) VALUES(?,?,?)",
                    (get("name"), get("phone"), get("email")),
                )
            elif path == "/bookings":
                class_id, client_id = int(get("class_id")), int(get("client_id"))
                cap = con.execute(
                    "SELECT capacity FROM classes WHERE id=?", (class_id,)
                ).fetchone()["capacity"]
                booked = con.execute(
                    "SELECT COUNT(*) c FROM bookings WHERE class_id=? AND status='booked'",
                    (class_id,),
                ).fetchone()["c"]
                status = "booked" if booked < cap else "waitlist"
                con.execute(
                    "INSERT INTO bookings(class_id,client_id,status) VALUES(?,?,?)",
                    (class_id, client_id, status),
                )
            elif path == "/packages":
                con.execute(
                    "INSERT INTO packages(client_id,name,total_sessions,amount) VALUES(?,?,?,?)",
                    (int(get("client_id")), get("name"),
                     max(1, int(get("total_sessions", "1") or 1)),
                     float(get("amount", "0") or 0)),
                )
            elif path == "/payments":
                con.execute(
                    "INSERT INTO payments(client_id,amount,method,note) VALUES(?,?,?,?)",
                    (int(get("client_id")), float(get("amount", "0") or 0),
                     get("method", "cash"), get("note")),
                )
            else:
                return self.send_html(page("404", "<p>Page nahi mila.</p>"), 404)
            con.commit()
        finally:
            con.close()
        return self.redirect(path)


if __name__ == "__main__":
    init_db()
    print(f"FTVIP Booking chal raha hai: http://127.0.0.1:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
