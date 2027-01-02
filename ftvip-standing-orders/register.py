#!/usr/bin/env python3
import json,pathlib,sys
p=pathlib.Path(__file__).with_name("orders.json")
def load(): return json.loads(p.read_text())
def validate(d):
 ids=[o["id"] for o in d["orders"]]
 assert len(ids)==len(set(ids)), "duplicate id"
 for o in d["orders"]:
  assert all(o[k].strip() for k in ("id","title","scope","rule","status"))
 return True
def report(d):
 from collections import Counter
 c=Counter(o["status"] for o in d["orders"])
 print(f"Kul orders: {len(d['orders'])}")
 for k in sorted(c): print(f"{k}: {c[k]}")
 for o in d["orders"]: print(f"{o['id']} | {o['status']} | {o['title']} | {o['scope']}")
if __name__=="__main__":
 d=load(); validate(d); report(d)
