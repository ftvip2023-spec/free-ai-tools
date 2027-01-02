#!/usr/bin/env python3
"""FTVIP World Earning Expansion (muft local). Owner Abdul Mannan Hamza, CEO Janu.
Duniya ke har qanooni shobay kamayi raastay. Guarantee nahi, apply/pay/publish nahi karta."""
import json,os,sys,datetime
HERE=os.path.dirname(os.path.abspath(__file__))
DATA=json.load(open(os.path.join(HERE,"world-earning.json"),encoding="utf-8"))
SCAM=["fees pehle","advance fees","training fees","security deposit","guaranteed income","double paisa","otp","password bhejo","card number"]
def gate(s,critical=False):
    return "REDO (critical)" if critical else ("FINAL" if s>=95 else "REDO (95 se kam)")
def main(a):
    if not a or a[0]=="summary":
        print(json.dumps({"categories_kul":len(DATA["categories"]),"raastay_kul":len(DATA["raastay"]),
        "aasan":sum(1 for p in DATA["raastay"] if p["mushkil"]=="aasan"),
        "darmiyana":sum(1 for p in DATA["raastay"] if p["mushkil"]=="darmiyana"),
        "mushkil":sum(1 for p in DATA["raastay"] if p["mushkil"]=="mushkil"),
        "usool":DATA["usool"],"had":DATA["had"]},ensure_ascii=False,indent=1));return 0
    c=a[0]
    if c=="list":
        for p in DATA["raastay"]: print(p["number"],"|",p["category_naam"],"|",p["naam"],"|",p["mushkil"])
    elif c=="category":
        q=" ".join(a[1:]).lower()
        for p in DATA["raastay"]:
            if q in p["category"] or q in p["category_naam"].lower(): print(json.dumps(p,ensure_ascii=False,indent=1))
    elif c=="route":
        q=" ".join(a[1:]).lower(); best=max(DATA["raastay"],key=lambda p:sum(1 for w in q.split() if len(w)>3 and w in (p["naam"]+" "+p["category_naam"]).lower()))
        print(json.dumps(best,ensure_ascii=False,indent=1))
    elif c=="scam":
        t=" ".join(a[1:]).lower(); h=[s for s in SCAM if s in t]
        print(json.dumps({"scam_nishan":h,"faisla":"ROKO paisa nahi" if h else "wazeh nishan nahi, phir bhi verify karo"},ensure_ascii=False))
    elif c=="gate": print(gate(float(a[1]),len(a)>2 and a[2]=="critical"))
    elif c=="lesson":
        r={"waqt":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5))).isoformat(),"lesson":" ".join(a[1:])}
        open(os.path.join(HERE,"lessons.jsonl"),"a",encoding="utf-8").write(json.dumps(r,ensure_ascii=False)+"\n");print(json.dumps(r,ensure_ascii=False))
    elif c=="check":
        ok=len(DATA["categories"])==24 and len(DATA["raastay"])==72 and all(p["pehla_qadam"] and p["seekhna"] and p["fees_lena"] and p["scam_check"] and p["negative_loop"] for p in DATA["raastay"])
        print("PASS" if ok else "FAIL")
    else: print("summary|list|category <naam>|route <kaam>|scam <text>|gate <score> [critical]|lesson <text>|check");return 2
    return 0
if __name__=="__main__": sys.exit(main(sys.argv[1:]))
