#!/usr/bin/env python3
"""FTVIP Max AI orchestrator/router (muft, local).
Sach: 50 lakh registry SLOTS ka scalable design hai, 50 lakh live agents/
insaan nahi. Slot on-demand banta hai, squad dispatch hota hai. Kisi AI ki
copy nahi; capability registry + specialist routing + audit gate hai.
Human hire sirf Owner manzoori + paisa + contract se hoga, ye tool hire nahi karta.
"""
import json, os, sys, hashlib, datetime
HERE=os.path.dirname(os.path.abspath(__file__))
CAP=json.load(open(os.path.join(HERE,"capabilities.json"),encoding="utf-8"))
# 50 lakh slot design: 100 domains x 100 specialties x 50 roles x 10 lanes
DOMAINS, SPECIALTIES, ROLES, LANES = 100, 100, 50, 10
TOTAL_SLOTS = DOMAINS*SPECIALTIES*ROLES*LANES  # 5,000,000
ROLE_NAMES=["specialist","manager","team-auditor","checker","improver","meta-auditor","researcher","designer","writer","coder"]+[f"role-{i}" for i in range(11,51)]
def gate(score, critical=False):
    if critical: return "REDO (critical masla, score jo bhi ho)"
    return "FINAL" if score>=95 else "REDO (95 se kam)"
def slot(index):
    if not (0 <= index < TOTAL_SLOTS): raise ValueError("slot index 0..4999999")
    lane=index%LANES; r=(index//LANES)%ROLES; s=(index//(LANES*ROLES))%SPECIALTIES; d=index//(LANES*ROLES*SPECIALTIES)
    return {"slot_id":f"FTVIP-MAX-{index:07d}","domain":d+1,"specialty":s+1,"role":ROLE_NAMES[r],"lane":lane+1,
            "sach":"registry slot hai, live agent/insaan nahi; squad dispatch par activate hota hai"}
def route(task):
    t=task.lower(); best=None; hits=0
    for c in CAP["categories"]:
        h=sum(1 for k in c["keywords"] if k in t)
        if h>hits: best, hits = c, h
    if best is None: best=CAP["categories"][0]
    provs=[p for p in CAP["providers"] if best["id"] in p["categories"]]
    free_first=sorted(provs, key=lambda p: (0 if "muft" in (p["free"]+p["muft_badal"]).lower() or "free" in p["free"].lower() else 1))
    seed=int(hashlib.sha256(task.encode()).hexdigest()[:8],16)
    squad=[slot((seed+i*7919)%TOTAL_SLOTS) for i in range(7)]
    roles=["manager","specialist-1","specialist-2 (duplicate expert)","checker","auditor (alag)","meta-auditor","improver"]
    for s,r in zip(squad,roles): s["squad_role"]=r
    return {"task":task,"category":best["id"],"category_naam":best["naam"],
      "specialist_rule":"jo jis kaam mein expert hai usi se wohi kaam, best version",
      "providers_free_first":[{"naam":p["naam"],"haalat":p["haalat"],"paid":p["paid"],"free":p["free"],"kamzori":p["kamzori"],"muft_badal":p["muft_badal"]} for p in free_first],
      "squad":squad,
      "audit":"manager -> alag auditor -> meta-auditor -> CEO Janu -> Owner; 95+ FINAL warna REDO, critical hamesha REDO",
      "limit_rule":"limit poori ho to reset time note, tab tak doosra specialist/AI, reset par dobara",
      "paid_rule":"paisa/card mange to pehle wajah+faida check, phir muft badal banao/test/add/GitHub free; paisa Owner manzoori baghair nahi",
      "lesson_loop":"kis ne kya, galti kahan, wajah, sudhaar, rokne ka rule"}
def lesson(text):
    rec={"waqt":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5))).isoformat(),"lesson":text}
    with open(os.path.join(HERE,"lessons.jsonl"),"a",encoding="utf-8") as f: f.write(json.dumps(rec,ensure_ascii=False)+"\n")
    return rec
def main(argv):
    if not argv or argv[0]=="summary":
        print(json.dumps({"categories":len(CAP["categories"]),"providers":len(CAP["providers"]),
          "registry_slots":TOTAL_SLOTS,"slot_formula":"100 domains x 100 specialties x 50 roles x 10 lanes",
          "live_agents":0,"sach":"slots hain, live 50 lakh agents/insaan nahi; squad dispatch hota hai",
          "human_hire":"sirf Owner manzoori + paisa + contract se"},ensure_ascii=False,indent=1)); return 0
    cmd=argv[0]
    if cmd=="categories":
        for c in CAP["categories"]: print(c["id"],"|",c["naam"],"|",c["kaam"])
    elif cmd=="providers":
        cat=argv[1] if len(argv)>1 else None
        for p in CAP["providers"]:
            if cat and cat not in p["categories"]: continue
            print(p["naam"],"|",p["haalat"],"| paid:",p["paid"],"| free:",p["free"],"| kamzori:",p["kamzori"],"| muft badal:",p["muft_badal"])
    elif cmd=="route": print(json.dumps(route(" ".join(argv[1:])),ensure_ascii=False,indent=1))
    elif cmd=="gate": print(gate(float(argv[1]), "--critical" in argv))
    elif cmd=="slot": print(json.dumps(slot(int(argv[1])),ensure_ascii=False,indent=1))
    elif cmd=="lesson": print(json.dumps(lesson(" ".join(argv[1:])),ensure_ascii=False))
    elif cmd=="check":
        assert TOTAL_SLOTS==5000000 and len(CAP["categories"])>=16 and len(CAP["providers"])>=30
        assert gate(95)=="FINAL" and gate(94).startswith("REDO") and gate(100,True).startswith("REDO")
        assert slot(4999999)["slot_id"]=="FTVIP-MAX-4999999"
        print("PASS")
    else: print(__doc__); return 2
    return 0
if __name__=="__main__": sys.exit(main(sys.argv[1:]))
