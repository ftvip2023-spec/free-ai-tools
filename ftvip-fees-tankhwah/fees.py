#!/usr/bin/env python3
"""FTVIP Fees Tankhwah Kharcha Mahina Calculation (muft, local).
Owner Abdul Mannan Hamza, CEO Janu. Planning hisaab hai: tankhwah registry
hai, asal live mulazim dawa nahi. Earning guarantee nahi. Ye tool paisa,
login, publish, message ya apply nahi karta."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "fees.json"), encoding="utf-8"))
SCAM = ["naukri fees", "training fees", "uniform ke paisay", "id card ke paisay",
        "guaranteed income", "double paisa", "otp bhejo", "card number bhejo"]

def base_kharcha():
    return sum(k["rakam"] for k in DATA["kharchay_mahina_pkr"])

def mahina_target():
    reserve = sum(DATA["reserve_percent"].values()) / 100.0
    return round(base_kharcha() / (1 - reserve))

def ghanta_rate():
    return round(mahina_target() / (DATA["kaam_ke_din_mahina"] * DATA["billable_ghantay_rozana"]))

def gate(score, critical=False):
    if critical:
        return "REDO (critical masla, score jo bhi ho)"
    return "FINAL" if score >= 95 else "REDO (95 se kam)"

def scam_check(text):
    t = text.lower()
    hits = [s for s in SCAM if s in t]
    return {"scam_nishan": hits,
            "faisla": "ROKO - naukri fees scam hai, paisa bilkul nahi" if hits else
                      "koi wazeh scam nishan nahi; apni service fees likhit invoice se lena jaiz hai"}

def fees_formula(ghantay, direct_kharcha, munafa_percent=30):
    base = ghantay * ghanta_rate() + direct_kharcha
    return round(base * (1 + munafa_percent / 100.0))

def service(text):
    t = text.lower()
    best, hits = None, 0
    for s in DATA["services"]:
        words = (s["id"].replace("-", " ") + " " + s["naam"]).lower().split()
        h = sum(1 for w in words if len(w) > 3 and w in t)
        if h > hits:
            best, hits = s, h
    return best or DATA["services"][0]

def main(argv):
    cmd = argv[0] if argv else "summary"
    if cmd == "summary":
        target = mahina_target()
        print(json.dumps({
            "base_kharcha_mahina": base_kharcha(),
            "reserve_percent": DATA["reserve_percent"],
            "mahina_target": target,
            "hafta_target": round(target / DATA["kaam_ke_din_mahina"] * 6),
            "rozana_target": round(target / DATA["kaam_ke_din_mahina"]),
            "ghanta_rate": ghanta_rate(),
            "services_kul": len(DATA["services"]),
            "tankhwah_roles_kul": len(DATA["tankhwah_registry"]),
            "usool": DATA["usool"], "had": DATA["had"]}, ensure_ascii=False, indent=1))
    elif cmd == "kharcha":
        for k in DATA["kharchay_mahina_pkr"]:
            print(k["naam"], "| PKR", f"{k['rakam']:,}", "|", k["note"])
        print("BASE TOTAL | PKR", f"{base_kharcha():,}")
        print("RESERVE", DATA["reserve_percent"], "| MAHINA TARGET PKR", f"{mahina_target():,}")
    elif cmd == "tankhwah":
        total = 0
        for r in DATA["tankhwah_registry"]:
            sub = r["mahina_pkr"] * r["registry_count"]
            total += sub
            print(r["role"], "| PKR", f"{r['mahina_pkr']:,}", "x", r["registry_count"], "=", f"{sub:,}")
        print("REGISTRY KUL (agar sab live hon) | PKR", f"{total:,}", "per mahina")
        print(DATA["tankhwah_note"])
        for p in DATA["hire_phase"]:
            print("-", p)
    elif cmd == "target":
        target = mahina_target()
        print("Mahina target PKR", f"{target:,}")
        print("Hafta target (6 din) PKR", f"{round(target / DATA['kaam_ke_din_mahina'] * 6):,}")
        print("Rozana target PKR", f"{round(target / DATA['kaam_ke_din_mahina']):,}")
        print("Ghanta rate PKR", f"{ghanta_rate():,}")
    elif cmd == "fees":
        if len(argv) > 1:
            print(json.dumps(service(" ".join(argv[1:])), ensure_ascii=False, indent=1))
        else:
            for s in DATA["services"]:
                print(s["naam"], "|", s["fees_range"], "| muft limit:", s["muft_sample_limit"])
    elif cmd == "formula":
        ghantay = float(argv[1]); kharcha = float(argv[2])
        munafa = float(argv[3]) if len(argv) > 3 else 30
        print("Fees PKR", f"{fees_formula(ghantay, kharcha, munafa):,}",
              f"({ghantay} ghantay x {ghanta_rate():,} + {kharcha:,.0f} kharcha + {munafa:.0f}% munafa)")
        print(DATA["fees_formula"])
    elif cmd == "scam":
        print(json.dumps(scam_check(" ".join(argv[1:])), ensure_ascii=False, indent=1))
        print(DATA["scam_farq"])
    elif cmd == "gate":
        print(gate(float(argv[1]), len(argv) > 2 and argv[2] == "critical"))
    elif cmd == "check":
        ok = (len(DATA["services"]) >= 9 and len(DATA["tankhwah_registry"]) >= 11
              and sum(r["registry_count"] for r in DATA["tankhwah_registry"]) == 5200
              and base_kharcha() > 0 and mahina_target() > base_kharcha()
              and all(s["fees_range"] and s["muft_sample_limit"] and s["refund"] for s in DATA["services"]))
        print("PASS" if ok else "FAIL")
        return 0 if ok else 1
    else:
        print("summary | kharcha | tankhwah | target | fees [service] | formula <ghantay> <kharcha> [munafa%] | scam <text> | gate <score> [critical] | check")
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
