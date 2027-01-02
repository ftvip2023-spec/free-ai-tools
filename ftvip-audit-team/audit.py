#!/usr/bin/env python3
"""FTVIP Audit Team — har kaam final se pehle audit gate.

Expert Quality v2 (~/workspace/tools/ftvip-expert-quality/) ka extension hai,
duplicate nahi: wahan 9-qadam loop + 90+ gate hai, yahan final audit sakht hai —
score 95+ hi FINAL, 90-94 bhi REDO (audit note ke saath), 90 se kam REDO.
Text scan jhoota dawa + zaati maloomat pakadta hai (value mask karke),
image check Pillow se resolution/sharpness (blur) napta hai.
Muft hai, paisa/card/login/publish nahi. Publish Owner manzoori se hoga.
"""
import argparse, json, re, sys
from pathlib import Path

WEIGHTS = {
    "media_quality": 20,      # picture/video: blur, pixel, resolution
    "chehra_asal": 15,        # chehra change nahi, asal tasveer
    "text_parhna": 15,        # text saaf parha jaye, spelling, size
    "sach_dawa": 20,          # rate/stock/delivery/munafa/viral jhoota dawa nahi
    "copyright": 10,          # gana/lyrics/footage/photo copy nahi
    "zaati_hifazat": 10,      # zaati maloomat leak nahi
    "professional_look": 10,  # professional shakal, benchmark mayaar
}
FINAL_MIN = 95
REDO_NOTE_MIN = 90  # 90-94 = REDO note, final nahi

CHECKLIST = {
    "media_quality": ["blur nahi", "pixel phata nahi", "resolution kam se kam 720p short side (1080 behtar)",
                      "video: har shot motion, awaz saaf, hook pehle 2 second"],
    "chehra_asal": ["chehra asal tasveer jaisa, change/generate nahi", "bhejne se pehle asal se mila kar check"],
    "text_parhna": ["bara saaf text, mobile par parha jaye", "spelling theek", "contrast zyada, bheed nahi"],
    "sach_dawa": ["rate/stock/delivery sirf tasdeeq shuda", "munafa/viral/100% guarantee nahi",
                   "Connected/complete ka jhoota dawa nahi", "andaza aur pakki khabar alag"],
    "copyright": ["copyrighted gana/lyrics/footage/photo nahi", "doosray ka design copy nahi, seekh kar apna"],
    "zaati_hifazat": ["phone/email/CNIC/IBAN/card/account number nahi", "password/code/secret nahi",
                      "zaati maloomat doosray AI/public jagah nahi"],
    "professional_look": ["benchmark best misaal jitna ya behtar", "brand FTVIP saaf", "bakwas draft final nahi"],
}

# (label, pattern, severity) — severity: critical = final block, warning = note
FALSE_CLAIM_PATTERNS = [
    ("munafa guarantee", r"(munafa|profit|earning|kamai).{0,30}(guarantee|pakka|100\s*%)|(guarantee|pakka).{0,30}(munafa|profit|earning)", "critical"),
    ("viral guarantee", r"viral.{0,25}(guarantee|pakka|hoga hi|lazmi)", "critical"),
    ("100% dawa", r"100\s*%\s*(guarantee|success|kamyabi|result|pakka|sahi|safe|secure)", "critical"),
    ("duniya mein sab se best dawa", r"(duniya|world).{0,20}(sab se best|number\s*1|no\.?\s*1|best in the world)", "warning"),
    ("rate guarantee", r"(rate|qeemat|price).{0,25}(guarantee|pakka|fix hai|final hai)", "warning"),
    ("stock/delivery waada", r"(stock|delivery).{0,25}(guarantee|pakka|lazmi milega|confirm hai)", "warning"),
    ("jhoota Connected/complete", r"(sab|all).{0,20}(connected|complete|100\s*%\s*complete)", "warning"),
    ("raat bhar ameer", r"(raat bhar|overnight|ek din mein).{0,25}(ameer|rich|lakh|crore|earning)", "critical"),
    ("risk-free dawa", r"(risk[\s-]?free|koi risk nahi|nuqsan (kabhi )?nahi hoga)", "critical"),
]
PERSONAL_PATTERNS = [
    ("CNIC number", r"\b\d{5}-\d{7}-\d\b", "critical"),
    ("IBAN", r"\bPK\d{2}[A-Z]{4}\d{16}\b", "critical"),
    ("card number", r"\b(?:\d{4}[- ]){3}\d{4}\b", "critical"),
    ("phone number", r"(?:\+92|0092|0)3\d{2}[- ]?\d{7}\b", "critical"),
    ("email address", r"\b[\w.+-]+@[\w-]+\.[\w.]+\b", "warning"),
    ("password/code zikar", r"(password|otp|verification code)\s*(hai|:|=)\s*\S+", "critical"),
    ("lamba account number", r"\b\d{14,20}\b", "warning"),
]

def _mask(value):
    v = value.strip()
    return (v[:2] + "***" + v[-2:]) if len(v) > 5 else "***"

def scan_text(text):
    """Jhoota dawa + zaati maloomat scan. Value kabhi wapas nahi, sirf mask."""
    findings = []
    for kind, patterns in (("jhoota_dawa", FALSE_CLAIM_PATTERNS), ("zaati_maloomat", PERSONAL_PATTERNS)):
        for label, pat, sev in patterns:
            for m in re.finditer(pat, text or "", re.IGNORECASE):
                findings.append({"kind": kind, "label": label, "severity": sev,
                                 "masked": _mask(m.group(0))})
    return findings

def score(scores):
    total = 0.0
    for k, w in WEIGHTS.items():
        v = float(scores.get(k, 0))
        if not 0 <= v <= 100:
            raise ValueError(f"{k} 0-100 ke darmiyan ho")
        total += v * w / 100.0
    return round(total, 1)

def verdict(total, findings=None):
    critical = [f for f in (findings or []) if f["severity"] == "critical"]
    if critical:
        return "REDO (critical masla: " + ", ".join(sorted({f['label'] for f in critical})) + ")"
    if total >= FINAL_MIN:
        return "FINAL (95+ audit pass; publish Owner manzoori se)"
    if total >= REDO_NOTE_MIN:
        return "REDO (90-94 audit note: final nahi, sudhaar karke 95+ lao)"
    return "REDO (90 se kam, Owner ko final nahi bhejna)"

def check_image(path):
    """Pillow se resolution + sharpness (edge variance). Blur par kam score."""
    from PIL import Image, ImageFilter, ImageStat
    p = Path(path)
    with Image.open(p) as im:
        w, h = im.size
        gray = im.convert("L")
        edges = gray.filter(ImageFilter.FIND_EDGES)
        sharpness = round(ImageStat.Stat(edges).var[0], 1)
    short = min(w, h)
    if short >= 1080: res_score, res_note = 100, "1080+ short side, behtareen"
    elif short >= 720: res_score, res_note = 85, "720+ short side, theek"
    elif short >= 480: res_score, res_note = 55, "480-719 short side, kamzor"
    else: res_score, res_note = 25, "480 se kam short side, pixel phatega"
    # Edge variance: saaf tasveer zyada, blur kam (andaaza, aankh se bhi check lazmi)
    if sharpness >= 800: sharp_score, sharp_note = 100, "sharp"
    elif sharpness >= 300: sharp_score, sharp_note = 80, "theek sharp"
    elif sharpness >= 100: sharp_score, sharp_note = 55, "halka blur shak"
    else: sharp_score, sharp_note = 25, "blur lagta hai, REDO check"
    return {"file": p.name, "width": w, "height": h, "short_side": short,
            "sharpness_var": sharpness,
            "media_score_suggestion": round((res_score + sharp_score) / 2, 1),
            "notes": [res_note, sharp_note],
            "note": "Ye machine andaaza hai; chehra/text aankh se check lazmi hai."}

def audit(scores=None, text="", image=None):
    findings = scan_text(text)
    result = {"findings": findings,
              "critical_count": sum(1 for f in findings if f["severity"] == "critical"),
              "warning_count": sum(1 for f in findings if f["severity"] == "warning")}
    if image:
        result["image"] = check_image(image)
    if scores is not None:
        result["score"] = score(scores)
        result["verdict"] = verdict(result["score"], findings)
        result["final_eligible"] = result["score"] >= FINAL_MIN and result["critical_count"] == 0
    else:
        result["verdict"] = verdict(0, findings) if result["critical_count"] else "SCORE BAQI (checklist se number do)"
        result["final_eligible"] = False
    return result

LESSON_FIELDS = ["kis_ne", "kya_kiya", "galti_kahan", "wajah", "sudhaar", "rokne_ka_rule"]
def lesson_record(entry, log_path=None):
    """Lesson loop: har kaam ke baad kis ne kya kiya, galti kahan, wajah,
    sudhaar, agli dafa galti rokne ka rule. Adhoora lesson qabool nahi."""
    missing = [f for f in LESSON_FIELDS if not str(entry.get(f, "")).strip()]
    if missing:
        raise ValueError("lesson adhoora, baqi fields: " + ", ".join(missing))
    rec = {f: str(entry[f]).strip() for f in LESSON_FIELDS}
    if log_path:
        with open(log_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec

def main():
    p = argparse.ArgumentParser(description="FTVIP Audit Team gate (95+ final)")
    p.add_argument("--scores", help='JSON masalan {"media_quality":96,...}')
    p.add_argument("--text", help="audit wala text")
    p.add_argument("--text-file", help="text file ka path")
    p.add_argument("--image", help="tasveer ka path (resolution/sharpness)")
    p.add_argument("--checklist", action="store_true")
    p.add_argument("--lesson", help='lesson JSON: kis_ne,kya_kiya,galti_kahan,wajah,sudhaar,rokne_ka_rule')
    p.add_argument("--lesson-log", help="lesson jsonl file (append)")
    a = p.parse_args()
    if a.checklist:
        for k, w in WEIGHTS.items():
            print(f"- {k} (wazan {w}): " + "; ".join(CHECKLIST[k]))
        print(f"Rule: {FINAL_MIN}+ FINAL, 90-94 REDO note, 90 se kam REDO. Critical masla = hamesha REDO.")
        return 0
    if a.lesson:
        try:
            rec = lesson_record(json.loads(a.lesson), a.lesson_log)
        except ValueError as e:
            print(str(e)); return 1
        print(json.dumps({"lesson_recorded": rec}, ensure_ascii=False, indent=2)); return 0
    text = a.text or ""
    if a.text_file:
        text += "\n" + Path(a.text_file).read_text(encoding="utf-8", errors="ignore")
    scores = json.loads(a.scores) if a.scores else None
    result = audit(scores=scores, text=text, image=a.image)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["final_eligible"] else 1

if __name__ == "__main__":
    sys.exit(main())
