#!/usr/bin/env python3
"""FTVIP Best Posting Time scheduler — agla best slot (Asia/Karachi).
Publish NAHI karta. Sirf schedule suggestion deta hai; publish reviews +
Audit 95+ + Owner manzoori ke baad hi hoga."""
import argparse, datetime, json, pathlib
try:
    from zoneinfo import ZoneInfo
    TZ = ZoneInfo("Asia/Karachi")
except Exception:
    TZ = datetime.timezone(datetime.timedelta(hours=5))
BASE = pathlib.Path(__file__).parent
DATA = json.loads((BASE / "best-times-2027.json").read_text(encoding="utf-8"))
DAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]

def next_slots(platform, after=None, count=3):
    if platform not in DATA["platforms"]:
        raise ValueError(f"Platform nahi mila: {platform}. Mojood: {sorted(DATA['platforms'])}")
    after = after or datetime.datetime.now(TZ)
    if after.tzinfo is None: after = after.replace(tzinfo=TZ)
    out = []
    for add in range(0, 21):
        day = (after + datetime.timedelta(days=add)).date()
        for wd, hm, label in DATA["platforms"][platform]["slots"]:
            if day.weekday() != wd: continue
            h, m = map(int, hm.split(":"))
            dt = datetime.datetime(day.year, day.month, day.day, h, m, tzinfo=TZ)
            if dt > after: out.append({"platform": platform, "when_pkt": dt.isoformat(timespec="minutes"),
                "day": DAYS[wd], "time_pkt": hm, "label": label})
        if len(out) >= count: break
    return sorted(out, key=lambda x: x["when_pkt"])[:count]

def learn(rows):
    """48h scoreboard rows [{platform, day, time_pkt, views, replies}] se
    har platform ka sab se acha slot nikalo. 4 haftay se kam data = andaza."""
    best = {}
    for r in rows:
        score = (r.get("views") or 0) + 50 * (r.get("replies") or 0) + 20 * (r.get("shares") or 0)
        k = r["platform"]
        if k not in best or score > best[k]["score"]:
            best[k] = {"platform": k, "day": r.get("day"), "time_pkt": r.get("time_pkt"), "score": score}
    return {"best_slots": list(best.values()),
            "note": "4 haftay ke data ke baad hi table badlo; ek post par faisla nahi."}

def main():
    ap = argparse.ArgumentParser(description="FTVIP best posting time (publish nahi karta)")
    ap.add_argument("platform", nargs="?"); ap.add_argument("--all", action="store_true")
    ap.add_argument("--learn"); a = ap.parse_args()
    if a.learn:
        print(json.dumps(learn(json.loads(pathlib.Path(a.learn).read_text())), ensure_ascii=False, indent=2)); return
    plats = list(DATA["platforms"]) if a.all or not a.platform else [a.platform]
    print(json.dumps({p: next_slots(p) for p in plats}, ensure_ascii=False, indent=2))
    print("Publish abhi nahi: reviews + Audit 95+ + Owner manzoori lazmi hai.")

if __name__ == "__main__": main()
