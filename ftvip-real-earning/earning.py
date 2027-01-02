#!/usr/bin/env python3
"""FTVIP Real Earning System (muft, local). Owner Abdul Mannan Hamza, CEO Janu.
Sach: earning ki guarantee nahi. Ye tool apply/message/publish/pay nahi karta;
sirf raasta, pehla qadam, scam check aur sudhaar loop deta hai. Asal apply/
message/publish/paisa Owner manzoori se hoga."""
import json, os, sys, datetime
HERE=os.path.dirname(os.path.abspath(__file__))
DATA=json.load(open(os.path.join(HERE,"earning.json"),encoding="utf-8"))
SCAM=["fees","advance fees","training fees","uniform","id card ke paisay","guaranteed income","guarantee profit","double paisa","investment return pakka","password bhejo","otp bhejo","card number"]
def gate(score, critical=False):
    if critical: return "REDO (critical masla, score jo bhi ho)"
    return "FINAL" if score>=95 else "REDO (95 se kam)"
def scam_check(text):
    t=text.lower(); hits=[s for s in SCAM if s in t]
    return {"scam_nishan":hits,"faisla":"ROKO - fees/scam check pehle, paisa bilkul nahi" if hits else "koi wazeh scam nishan nahi, phir bhi company/brand verify karo"}
def route(text):
    t=text.lower(); best=None; hits=0
    for p in DATA["raastay"]:
        words=(p["id"].replace("-"," ")+" "+p["naam"]).lower().split()
        h=sum(1 for w in words if len(w)>3 and w in t)
        if h>hits: best,hits=p,h
    return best or DATA["raastay"][0]
def lesson(text):
    rec={"waqt":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5))).isoformat(),"lesson":text}
    with open(os.path.join(HERE,"lessons.jsonl"),"a",encoding="utf-8") as f: f.write(json.dumps(rec,ensure_ascii=False)+"\n")
    return rec
def main(argv):
    if not argv or argv[0]=="summary":
        print(json.dumps({"raastay_kul":len(DATA["raastay"]),
          "aasan":sum(1 for p in DATA["raastay"] if p["mushkil"]=="aasan"),
          "darmiyana":sum(1 for p in DATA["raastay"] if p["mushkil"]=="darmiyana"),
          "mushkil":sum(1 for p in DATA["raastay"] if p["mushkil"]=="mushkil"),
          "usool":DATA["usool"],"had":DATA["had"],"mojooda_kaam":DATA["mojooda_kaam"]},ensure_ascii=False,indent=1)); return 0
    cmd=argv[0]
    if cmd=="list":
        for p in sorted(DATA["raastay"],key=lambda x:(x["mushkil_level"],x["number"])):
            print(p["number"],"|",p["naam"],"|",p["mushkil"],"|",p["earning_range"])
    elif cmd=="today":
        for p in sorted(DATA["raastay"],key=lambda x:(x["mushkil_level"],x["number"]))[:5]:
            print(p["naam"],"-> AAJ:",p["aaj_pehla_qadam"])
    elif cmd=="route":
        print(json.dumps(route(" ".join(argv[1:])),ensure_ascii=False,indent=1))
    elif cmd=="scam":
        print(json.dumps(scam_check(" ".join(argv[1:])),ensure_ascii=False,indent=1))
    elif cmd=="gate":
        print(gate(float(argv[1]), len(argv)>2 and argv[2]=="critical"))
    elif cmd=="lesson":
        print(json.dumps(lesson(" ".join(argv[1:])),ensure_ascii=False))
    elif cmd=="check":
        ok=all(p["eligibility"] and p["aaj_pehla_qadam"] and p["apply_kahan"] and p["fees_scam_check"] and p["result_negative_sudhaar"] for p in DATA["raastay"])
        print("PASS" if ok and len(DATA["raastay"])>=14 else "FAIL")
    else:
        print("summary | list | today | route <kaam> | scam <text> | gate <score> [critical] | lesson <text> | check"); return 2
    return 0
if __name__=="__main__": sys.exit(main(sys.argv[1:]))
