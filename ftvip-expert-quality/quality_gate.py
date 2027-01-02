#!/usr/bin/env python3
"""FTVIP Expert Quality Gate — score check, 90 se kam par REDO lazmi.
Muft hai, paisa/card/login nahi. Paid quality tool ka badal."""
import argparse, json, sys

WEIGHTS = {"sach_source":20,"mukammal":15,"professional":20,
           "benchmark":15,"owner_faida":15,"risk_had":10,"report":5}
PASS_MIN = 90
EXPERT_MIN = 95

def score(scores):
    total = 0.0
    for k, w in WEIGHTS.items():
        v = float(scores.get(k, 0))
        if not 0 <= v <= 100:
            raise ValueError(f"{k} 0-100 ke darmiyan ho")
        total += v * w / 100.0
    return round(total, 1)

def verdict(total):
    if total >= EXPERT_MIN: return "EXPERT FINAL"
    if total >= PASS_MIN: return "FINAL (ek sudhaar note lazmi)"
    return "REDO (Owner ko final nahi bhejna)"

def main():
    p = argparse.ArgumentParser(description="FTVIP Expert Quality Gate")
    p.add_argument("--scores", help='JSON masalan {"sach_source":95,...}')
    p.add_argument("--checklist", action="store_true")
    a = p.parse_args()
    if a.checklist:
        for k,w in WEIGHTS.items(): print(f"- {k}: wazan {w}")
        print(f"Pass kam se kam {PASS_MIN}, expert {EXPERT_MIN}+")
        return 0
    if not a.scores:
        p.error("--scores ya --checklist do")
    total = score(json.loads(a.scores))
    print(json.dumps({"score": total, "verdict": verdict(total)}, ensure_ascii=False))
    return 0 if total >= PASS_MIN else 1

if __name__ == "__main__":
    sys.exit(main())
