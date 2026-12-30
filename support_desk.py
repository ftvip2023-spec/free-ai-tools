#!/usr/bin/env python3
"""Muft support desk — Freshdesk/Zendesk type ticket kaam ke liye.

Koi account, business email ya paisa nahi chahiye. Sab data local SQLite
file mein rehta hai (default: support_desk.sqlite, SUPPORT_DESK_DB env se
badal sakte hain). Sirf Python standard library istemal hoti hai.

Istimal:
  python3 support_desk.py add "Customer naam" "Masla kya hai" [--priority high]
  python3 support_desk.py list [--status open]
  python3 support_desk.py show 1
  python3 support_desk.py reply 1 "Jawab ka text"
  python3 support_desk.py close 1
  python3 support_desk.py search lafz
  python3 support_desk.py export tickets.csv
  python3 support_desk.py stats
"""
import argparse, csv, os, sqlite3, sys
from datetime import datetime, timezone

DB = os.environ.get("SUPPORT_DESK_DB", "support_desk.sqlite")

def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS tickets(
        id INTEGER PRIMARY KEY AUTOINCREMENT, customer TEXT NOT NULL,
        issue TEXT NOT NULL, priority TEXT DEFAULT 'normal',
        status TEXT DEFAULT 'open', created TEXT NOT NULL, closed TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS replies(
        id INTEGER PRIMARY KEY AUTOINCREMENT, ticket_id INTEGER NOT NULL,
        text TEXT NOT NULL, created TEXT NOT NULL)""")
    return c

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def main():
    p = argparse.ArgumentParser(description="Muft local support desk")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add"); a.add_argument("customer"); a.add_argument("issue")
    a.add_argument("--priority", choices=["low", "normal", "high"], default="normal")
    l = sub.add_parser("list"); l.add_argument("--status", default=None)
    s = sub.add_parser("show"); s.add_argument("id", type=int)
    r = sub.add_parser("reply"); r.add_argument("id", type=int); r.add_argument("text")
    cl = sub.add_parser("close"); cl.add_argument("id", type=int)
    se = sub.add_parser("search"); se.add_argument("word")
    e = sub.add_parser("export"); e.add_argument("file")
    sub.add_parser("stats")
    args = p.parse_args()
    c = conn()
    if args.cmd == "add":
        cur = c.execute("INSERT INTO tickets(customer,issue,priority,created) VALUES(?,?,?,?)",
                        (args.customer, args.issue, args.priority, now()))
        c.commit(); print(f"Ticket #{cur.lastrowid} ban gaya: {args.customer} — {args.issue}")
    elif args.cmd == "list":
        q = "SELECT * FROM tickets"; params = ()
        if args.status:
            q += " WHERE status=?"; params = (args.status,)
        rows = c.execute(q + " ORDER BY id DESC", params).fetchall()
        if not rows: print("Koi ticket nahi.")
        for t in rows:
            print(f"#{t['id']} [{t['status']}/{t['priority']}] {t['customer']}: {t['issue']} ({t['created']})")
    elif args.cmd == "show":
        t = c.execute("SELECT * FROM tickets WHERE id=?", (args.id,)).fetchone()
        if not t: print("Ticket nahi mila."); sys.exit(1)
        print(f"#{t['id']} [{t['status']}/{t['priority']}] {t['customer']}\nMasla: {t['issue']}\nBanaya: {t['created']}")
        for r in c.execute("SELECT * FROM replies WHERE ticket_id=? ORDER BY id", (args.id,)):
            print(f"  Jawab ({r['created']}): {r['text']}")
    elif args.cmd == "reply":
        if not c.execute("SELECT 1 FROM tickets WHERE id=?", (args.id,)).fetchone():
            print("Ticket nahi mila."); sys.exit(1)
        c.execute("INSERT INTO replies(ticket_id,text,created) VALUES(?,?,?)", (args.id, args.text, now()))
        c.commit(); print(f"Ticket #{args.id} par jawab darj ho gaya.")
    elif args.cmd == "close":
        cur = c.execute("UPDATE tickets SET status='closed', closed=? WHERE id=?", (now(), args.id))
        c.commit()
        if not cur.rowcount: print("Ticket nahi mila."); sys.exit(1)
        print(f"Ticket #{args.id} band ho gaya.")
    elif args.cmd == "search":
        rows = c.execute("SELECT * FROM tickets WHERE customer LIKE ? OR issue LIKE ?",
                         (f"%{args.word}%", f"%{args.word}%")).fetchall()
        if not rows: print("Kuch nahi mila.")
        for t in rows:
            print(f"#{t['id']} [{t['status']}] {t['customer']}: {t['issue']}")
    elif args.cmd == "export":
        rows = c.execute("SELECT * FROM tickets ORDER BY id").fetchall()
        with open(args.file, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["id", "customer", "issue", "priority", "status", "created", "closed"])
            for t in rows: w.writerow([t[k] for k in ("id", "customer", "issue", "priority", "status", "created", "closed")])
        print(f"{len(rows)} tickets {args.file} mein export ho gaye.")
    elif args.cmd == "stats":
        for status in ("open", "closed"):
            n = c.execute("SELECT COUNT(*) FROM tickets WHERE status=?", (status,)).fetchone()[0]
            print(f"{status}: {n}")

if __name__ == "__main__":
    main()
