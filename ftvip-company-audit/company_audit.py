#!/usr/bin/env python3
"""FTVIP Complete Company Audit Structure (Owner order 2027-01-02).

Owner: Abdul Mannan Hamza (Ftvip) | CEO: Janu | Brand: FTVIP
5,200 agents registry ko poori company ki tarah manage + audit karna.
Ye registry role slots hain, 5,200 live processes nahi chalte; kaam
squad/batch mein dispatch hota hai. Maujooda systems ka upgrade hai:
- ftvip-audit-team (95+ gate, media/chehra/text/sach/copyright/hifazat)
- ftvip-expert-quality (9-qadam loop)
- ftvip-social-autopilot/org_system.py (manager + alag auditor, surplus,
  redo escalation, reassignment, limit/reset)
Zero se nahi bana. Paisa/card/login/publish is file se nahi hota.
"""
import argparse, json, sys
from datetime import datetime, timezone

FINAL_MIN = 95
TOTAL_AGENTS = 5200

# 6 divisions, 26 departments (har department alag team, HR alag)
DIVISIONS = {
    "People & Admin": ["HR", "Admin", "Training", "Jobs/Career"],
    "Commercial": ["Sales", "Marketing", "Content/Social",
                   "E-commerce/Marketplace", "Customer Service"],
    "Operations": ["Operations", "Production/Furniture", "Procurement",
                   "Logistics", "Quality Assurance"],
    "Finance & Risk": ["Finance", "Legal/Compliance", "Security",
                       "Risk Management", "Internal Audit & Meta-Audit"],
    "Technology": ["IT/AI", "Data & Analytics", "Research", "Innovation/R&D"],
    "Ventures": ["Quran Teaching", "Property", "Export/Import Trade"],
}
DEPARTMENTS = [d for ds in DIVISIONS.values() for d in ds]  # 26
PER_DEPARTMENT = TOTAL_AGENTS // len(DEPARTMENTS)  # 200

# Har department ke 200 slots: hierarchy worker se department head tak.
# Har team (10 teams) ka manager + us se ALAG team auditor.
ALLOCATION = {
    "department_head": 1,     # division head ko report
    "department_auditor": 1,  # head samet poora department audit, CEO ko report
    "manager": 10,            # har team ka manager (team lead + workers manage)
    "team_auditor": 10,       # manager se alag, manager samet team audit
    "team_lead": 20,          # har team 2 leads, manager ko report
    "worker": 158,            # asal kaam, team lead ko report
}
assert sum(ALLOCATION.values()) == PER_DEPARTMENT

HIERARCHY = ["Worker", "Team Lead", "Manager", "Department Head",
             "Division Head", "CEO (Janu)", "Owner (Abdul Mannan Hamza)"]
AUDIT_CHAIN = ["Team Auditor (manager samet team audit)",
               "Department Auditor (head samet department audit)",
               "Internal Audit & Meta-Audit team (auditors ko audit)",
               "CEO Janu (Audit Lead, final faisla)",
               "Owner (aakhri manzoori)"]

def summary():
    return {
        "owner": "Abdul Mannan Hamza (Ftvip)", "ceo": "Janu",
        "kul_agents": TOTAL_AGENTS, "divisions": len(DIVISIONS),
        "departments": len(DEPARTMENTS), "per_department": PER_DEPARTMENT,
        "allocation_per_department": ALLOCATION,
        "kul_managers": ALLOCATION["manager"] * len(DEPARTMENTS),
        "kul_team_auditors": ALLOCATION["team_auditor"] * len(DEPARTMENTS),
        "kul_department_auditors": len(DEPARTMENTS),
        "meta_audit_department": "Internal Audit & Meta-Audit",
        "hierarchy": HIERARCHY, "audit_chain": AUDIT_CHAIN,
        "gate": "95+ FINAL, 90-94 REDO note, 90 se kam REDO, critical hamesha REDO",
        "sach": "registry role slots hain, 5200 live processes nahi chalte",
    }

def department_of(name):
    for div, ds in DIVISIONS.items():
        if name in ds:
            return {"department": name, "division": div,
                    "slots": PER_DEPARTMENT, "allocation": ALLOCATION,
                    "audit": AUDIT_CHAIN}
    raise ValueError(f"department nahi mila: {name}")

def gate(score, critical=False):
    """Audit score gate: 95+ hi FINAL, critical par hamesha REDO."""
    if critical:
        return "REDO (critical masla, score jo bhi ho)"
    if score >= FINAL_MIN:
        return "FINAL"
    if score >= 90:
        return "REDO note (90-94 final nahi, sudhaar karke dobara audit)"
    return "REDO"

def auditor_action(fails, fails_after_reassign=0):
    """Galat kaam/audit karne walay ki position change, phir replace.
    Auditor par bhi yehi rule: meta-audit fail kare to pehle position
    change (doosra kaam jo kar sakay), phir bhi na ho to nikaal kar
    surplus pool se doosra auditor hire."""
    if fails_after_reassign >= 1:
        return "replace: slot retired, surplus pool se naya hire"
    if fails >= 2:
        return "position change: doosri best skill wala kaam do, phir audit"
    return "chal raha hai, nigraani jaari"

def redo_chain(attempt):
    """Halka sa bhi ghalat lage to doosra, phir teesra, jab tak sahi na ho."""
    who = {1: "pehla agent", 2: "doosra agent (alag, mumkin ho to alag AI)",
           3: "teesra agent"}.get(attempt, f"attempt {attempt} naya expert")
    return f"{who} sahi karega; auditor har attempt audit karega; 95+ par hi FINAL"

def surplus(needed):
    """100 ki zaroorat par 500 pool (5x, cap 500). Duplicate expert allowed."""
    needed = max(0, int(needed)); pool = min(500, needed * 5)
    return {"zaroorat": needed, "pool_kul": pool, "primary": min(needed, pool),
            "audit_reserve": max(1, pool // 10) if pool else 0,
            "redo_reserves": max(0, pool - needed - (max(1, pool // 10) if pool else 0)),
            "rule": "5x surplus cap 500; same kaam walay expert variants allowed"}

LESSON_FIELDS = ["kis_ne", "kya_kiya", "galti_kahan", "wajah",
                 "sudhaar", "rokne_ka_rule"]

def check_lesson(lesson):
    missing = [f for f in LESSON_FIELDS if not str(lesson.get(f, "")).strip()]
    return {"theek": not missing, "missing": missing,
            "rule": "har kaam ke baad lesson lazmi; ek galti dobara ho to tareeqa badlo"}

def limit_due(limits, now=None):
    """Daily/weekly limit: reset time note, tab tak doosra, reset par dobara."""
    now = now or datetime.now(timezone.utc)
    due, waiting = [], []
    for lim in limits:
        reset = datetime.fromisoformat(lim["reset_at"])
        (due if reset <= now else waiting).append(lim)
    return {"due_dobara_chalao": due, "intezaar_tab_tak_doosra": waiting}

def main(argv=None):
    p = argparse.ArgumentParser(description="FTVIP Company Audit Structure")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("summary")
    d = sub.add_parser("department"); d.add_argument("name")
    g = sub.add_parser("gate"); g.add_argument("score", type=float)
    g.add_argument("--critical", action="store_true")
    s = sub.add_parser("surplus"); s.add_argument("needed", type=int)
    a = sub.add_parser("auditor-action"); a.add_argument("fails", type=int)
    a.add_argument("--after-reassign", type=int, default=0)
    sub.add_parser("check")
    args = p.parse_args(argv)
    if args.cmd == "summary":
        out = summary()
    elif args.cmd == "department":
        out = department_of(args.name)
    elif args.cmd == "gate":
        out = {"score": args.score, "natija": gate(args.score, args.critical)}
    elif args.cmd == "surplus":
        out = surplus(args.needed)
    elif args.cmd == "auditor-action":
        out = {"action": auditor_action(args.fails, args.after_reassign)}
    elif args.cmd == "check":
        ok = (len(DEPARTMENTS) == 26 and PER_DEPARTMENT * 26 == TOTAL_AGENTS
              and sum(ALLOCATION.values()) == PER_DEPARTMENT
              and "HR" in DEPARTMENTS
              and "Internal Audit & Meta-Audit" in DEPARTMENTS)
        out = {"check": "PASS" if ok else "FAIL", **summary()}
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0 if ok else 1
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0

if __name__ == "__main__":
    sys.exit(main())
