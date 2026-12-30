#!/usr/bin/env python3
"""Halka local voice-assistant shell (apna code, MIT).
Kaam: wake-word (openWakeWord), awaaz->text (whisper.cpp), text->awaaz (Piper),
notes/reminders (SQLite), system status, calculator, file search, waqt/tareekh.
Sab local hai; koi data bahar nahi jata. Bara LLM is mein nahi hai.
Paths env vars se aate hain: PIPER_BIN, PIPER_VOICE, WHISPER_BIN, WHISPER_MODEL.
"""
import argparse, ast, datetime, operator, os, re, sqlite3, subprocess, sys, wave
from pathlib import Path

BASE = Path(__file__).resolve().parent
DB = BASE / "memory.sqlite"
PIPER = os.environ.get("PIPER_BIN", "piper")
URDU_VOICE = os.environ.get("PIPER_VOICE", "")
WHISPER = os.environ.get("WHISPER_BIN", "whisper-cli")
WHISPER_MODEL = os.environ.get("WHISPER_MODEL", "")

def db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, text TEXT, ts TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS reminders(id INTEGER PRIMARY KEY, text TEXT, due TEXT, done INTEGER DEFAULT 0)")
    return con

def system_status():
    try:
        import psutil
        vm, du = psutil.virtual_memory(), psutil.disk_usage(str(Path.home()))
        return (f"CPU {psutil.cpu_percent(interval=0.3):.0f}%, RAM available {vm.available/1e9:.1f}GB "
                f"(kul {vm.total/1e9:.1f}GB), disk khaali {du.free/1e9:.0f}GB, "
                f"uptime {datetime.timedelta(seconds=int(datetime.datetime.now().timestamp()-psutil.boot_time()))}")
    except Exception as e:
        return f"system status nahi mila: {e}"

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod, ast.USub: operator.neg}
def calc(expr):
    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            a, b = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Pow) and (abs(b) > 1000 or abs(a) > 1e6):
                raise ValueError("power bohat bari hai")
            r = OPS[type(n.op)](a, b)
            if isinstance(r, (int, float)) and abs(r) > 1e308:
                raise ValueError("jawab bohat bara hai")
            return r
        if isinstance(n, ast.UnaryOp) and type(n.op) in OPS: return OPS[type(n.op)](ev(n.operand))
        raise ValueError("sirf number aur + - * / ** % chalega")
    return ev(ast.parse(expr, mode="eval").body)

def handle(text):
    t = text.strip(); low = t.lower()
    try:
        from zoneinfo import ZoneInfo
        now = datetime.datetime.now(ZoneInfo(os.environ.get("ASSISTANT_TZ", "UTC")))
    except Exception:
        now = datetime.datetime.now()
    if any(k in low for k in ["waqt", "time", "baje"]):
        return f"Abhi {now:%I:%M %p} hain, {now:%A %d %B %Y}."
    if any(k in low for k in ["tareekh", "date", "aaj kya din"]):
        return f"Aaj {now:%A, %d %B %Y} hai."
    if any(k in low for k in ["system", "ram", "cpu", "status", "computer kaisa"]):
        return system_status()
    m = re.search(r"(?:yaad rakho|note karo|remember)[:\s]+(.+)", t, re.I)
    if m:
        con = db(); con.execute("INSERT INTO notes(text,ts) VALUES(?,?)", (m.group(1), now.isoformat())); con.commit()
        return f"Yaad rakh liya: {m.group(1)}"
    if any(k in low for k in ["meri yaadein", "notes dikhao", "kya yaad hai"]):
        rows = db().execute("SELECT text,ts FROM notes ORDER BY id DESC LIMIT 20").fetchall()
        return "Yaadein:\n" + "\n".join(f"- {r[0]} ({r[1][:16]})" for r in rows) if rows else "Abhi koi yaad save nahi."
    if "reminders" in low or "reminder dikhao" in low or "reminder list" in low:
        rows = db().execute("SELECT text,due FROM reminders WHERE done=0 ORDER BY id").fetchall()
        return "Reminders:\n" + "\n".join(f"- {r[0]} {r[1]}" for r in rows) if rows else "Koi reminder nahi."
    m = re.search(r"(?:reminder|yaad dilao)[:\s]+(.+?)(?:\s+(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}))?$", t, re.I)
    if m:
        due = m.group(2) or ""
        con = db(); con.execute("INSERT INTO reminders(text,due) VALUES(?,?)", (m.group(1), due)); con.commit()
        return f"Reminder laga diya: {m.group(1)}" + (f" ({due})" if due else "")
    m = re.search(r"(?:hisab|calculate|calc)[:\s]+([\d\s\.\+\-\*/%\(\)]+)", low)
    if m:
        try: return f"Jawab: {calc(m.group(1).strip())}"
        except Exception as e: return f"Hisab nahi hua: {e}"
    m = re.search(r"(?:file dhoondo|search file|find)[:\s]+(.+)", t, re.I)
    if m:
        q = m.group(1).strip().lower(); hits = []
        for root, dirs, files in os.walk(os.environ.get("ASSISTANT_SEARCH_DIR", str(Path.cwd()))):
            dirs[:] = [d for d in dirs if d not in ("node_modules", "venv", ".git")]
            for f in files:
                if q in f.lower(): hits.append(str(Path(root) / f))
            if len(hits) >= 20: break
        return "Files mili:\n" + "\n".join(hits[:20]) if hits else "Koi file nahi mili."
    if any(k in low for k in ["salam", "hello", "hey jarvis"]):
        return "Wa alaikum assalam, main hazir hoon. Waqt, system, yaad, reminder, hisab ya file — bolo kya karoon?"
    if "shukriya" in low or "thanks" in low:
        return "Koi baat nahi, hamesha hazir hoon."
    return ("Ye sawal mere chhote local dimagh se bara hai. "
            "Main waqt, system, yaad, reminder, hisab aur file search kar sakta hoon.")

def speak(text, out):
    """Piper Urdu awaaz se wav banao (Urdu script behtar chalta hai)."""
    r = subprocess.run([str(PIPER), "-m", str(URDU_VOICE), "-f", str(out)],
                       input=text.encode(), capture_output=True)
    return r.returncode == 0 and Path(out).exists()

def transcribe(wav_path, lang="ur"):
    r = subprocess.run([str(WHISPER), "-m", str(WHISPER_MODEL), "-l", lang, "-f", str(wav_path), "-nt"],
                       capture_output=True, text=True)
    return r.stdout.strip()

def wake_check(wav_path):
    """16kHz mono wav mein hey_jarvis wake-word ka max score."""
    import numpy as np, openwakeword
    from openwakeword.model import Model
    with wave.open(str(wav_path)) as w:
        rate, ch = w.getframerate(), w.getnchannels()
        if w.getsampwidth() != 2:
            raise ValueError("sirf 16-bit wav chalega")
        audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    if ch > 1:
        audio = audio.reshape(-1, ch).mean(axis=1)
    if rate != 16000:  # Piper 22050Hz deta hai; linear resample karke 16kHz banao
        n_out = max(int(len(audio) * 16000 / rate), 1)
        audio = np.interp(np.linspace(0, len(audio) - 1, n_out), np.arange(len(audio)), audio)
    audio = np.clip(audio, -32768, 32767).astype(np.int16)
    m = Model(wakeword_model_paths=[openwakeword.models["hey_jarvis"]["model_path"]])
    best = 0.0
    for i in range(0, max(len(audio) - 1280, 1), 1280):
        best = max(best, float(list(m.predict(audio[i:i+1280]).values())[0]))
    return best

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("text", nargs="*", help="command text")
    ap.add_argument("--speak", metavar="WAV", help="jawab ki Urdu awaaz is wav mein banao")
    ap.add_argument("--listen", metavar="WAV", help="is wav ko sun kar text/command chalao")
    ap.add_argument("--wake", metavar="WAV", help="is wav mein hey_jarvis wake-word score check karo")
    a = ap.parse_args()
    if a.wake:
        print(f"wake score: {wake_check(a.wake):.3f}"); sys.exit()
    text = transcribe(a.listen) if a.listen else " ".join(a.text)
    if a.listen: print("Suna:", text)
    ans = handle(text or "salam")
    print(ans)
    if a.speak:
        print("Awaaz ban gayi:", a.speak if speak(ans, a.speak) else "NAHI bani")
