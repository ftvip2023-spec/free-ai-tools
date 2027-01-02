#!/usr/bin/env python3
"""FTVIP Janu Voice Bridge — Alexa custom skill + Siri Shortcuts ke liye muft local handler.

Owner: Abdul Mannan Hamza (Ftvip) | CEO: Janu | Brand: FTVIP
Koi secret code mein nahi. Production mein environment variables:
  FTVIP_ALEXA_SKILL_ID   Alexa skill id (applicationId check)
  FTVIP_BRIDGE_TOKEN     Siri Shortcut ke liye shared token (header X-FTVIP-Token)
Approval gate: publish/message/paisa/login voice se kabhi nahi hoga;
woh kaam queue mein "pending_owner_approval" banega, Owner Janu chat mein manzoori dega.
"""
import hmac
import json
import os
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
QUEUE = BASE / "queue.jsonl"
STATUS_FILE = BASE / "status.json"

BLOCKED_WORDS = ("publish", "post kar", "message bhej", "paisa", "payment", "card", "login", "password")


def _queue(entry):
    entry = dict(entry, ts=int(time.time()), status="pending_owner_approval")
    with QUEUE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def route_command(text, source="voice"):
    """Roman Urdu/English mix command ko mehfooz jawab/action mein badlo."""
    t = (text or "").strip().lower()
    if not t:
        return {"speech": "Jaan, command samajh nahi aayi. Dobara bolo.", "action": "none"}
    if any(w in t for w in BLOCKED_WORDS):
        _queue({"source": source, "command": text, "kind": "sensitive"})
        return {
            "speech": "Ye kaam voice se nahi hoga jaan. Maine approval queue mein daal diya hai, Owner ki manzoori Janu chat se milegi.",
            "action": "queued_sensitive",
        }
    if t.startswith(("task", "kaam", "note")) or "kar do" in t or "karna hai" in t:
        _queue({"source": source, "command": text, "kind": "task"})
        return {
            "speech": "Theek hai jaan, kaam note kar liya. Janu team ko de degi, hassas qadam par Owner manzoori lagegi.",
            "action": "queued_task",
        }
    if "status" in t or "report" in t or "kya ho raha" in t:
        status = {}
        if STATUS_FILE.exists():
            try:
                status = json.loads(STATUS_FILE.read_text(encoding="utf-8"))
            except (ValueError, OSError):
                status = {}
        summary = status.get("summary") or "Sab kaam jaari hai jaan. Tafseeli report Janu chat mein milegi."
        return {"speech": summary, "action": "status"}
    _queue({"source": source, "command": text, "kind": "general"})
    return {"speech": "Samajh gayi jaan, Janu ko bhej diya hai.", "action": "queued_general"}


def alexa_response(speech, end_session=False):
    return {
        "version": "1.0",
        "response": {
            "outputSpeech": {"type": "PlainText", "text": speech},
            "shouldEndSession": end_session,
        },
    }


def handle_alexa(event):
    """Alexa Skills Kit request JSON -> response JSON. Signature/cert check
    production endpoint par Amazon ki security requirements ke mutabiq lazmi hai;
    yahan applicationId aur timestamp check hai."""
    skill_id = os.environ.get("FTVIP_ALEXA_SKILL_ID", "")
    app_id = (
        event.get("context", {}).get("System", {}).get("application", {}).get("applicationId")
        or event.get("session", {}).get("application", {}).get("applicationId")
    )
    if skill_id and app_id != skill_id:
        return alexa_response("Ye skill is account ke liye nahi hai.", end_session=True)
    req = event.get("request", {})
    ts = req.get("timestamp", "")
    # timestamp lazmi hai; purani replay request rokne ke liye asal endpoint par
    # 150 second window check karein (Amazon requirement).
    if not ts:
        return alexa_response("Request theek nahi aayi, dobara bolo jaan.", end_session=True)
    rtype = req.get("type")
    if rtype == "LaunchRequest":
        return alexa_response("Assalam o alaikum jaan, main Janu hoon, FTVIP ki CEO. Bolo, kya kaam hai?")
    if rtype == "SessionEndedRequest":
        return alexa_response("", end_session=True)
    intent = req.get("intent", {})
    name = intent.get("name", "")
    slots = intent.get("slots", {}) or {}
    slot_val = ""
    for s in slots.values():
        if isinstance(s, dict) and s.get("value"):
            slot_val = s["value"]
            break
    if name in ("AMAZON.StopIntent", "AMAZON.CancelIntent"):
        return alexa_response("Theek hai jaan, Allah hafiz.", end_session=True)
    if name == "AMAZON.HelpIntent":
        return alexa_response("Bolo: status batao, ya task note karo, ya daily report sunao.")
    if name == "StatusIntent":
        return alexa_response(route_command("status report", "alexa")["speech"])
    if name == "CreateTaskIntent":
        return alexa_response(route_command("task " + slot_val, "alexa")["speech"])
    if name == "SensitiveIntent":
        return alexa_response(route_command(slot_val or "publish", "alexa")["speech"])
    return alexa_response(route_command(slot_val, "alexa")["speech"])


def handle_siri(payload, token_header=""):
    """Siri Shortcut 'Get Contents of URL' POST JSON: {"command": "..."}.
    Token env se milta hai; token set ho to header lazmi match kare."""
    expected = os.environ.get("FTVIP_BRIDGE_TOKEN", "")
    if expected and not hmac.compare_digest(token_header or "", expected):
        return {"ok": False, "speech": "Token theek nahi hai jaan."}
    result = route_command((payload or {}).get("command", ""), "siri")
    return {"ok": True, **result}


if __name__ == "__main__":
    import sys

    data = json.load(sys.stdin)
    if "request" in data:
        print(json.dumps(handle_alexa(data), ensure_ascii=False))
    else:
        print(json.dumps(handle_siri(data, os.environ.get("FTVIP_TOKEN_HEADER", "")), ensure_ascii=False))
