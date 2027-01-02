# FTVIP Best Posting Time 2027 (free)

Har platform ka best posting time Karachi/PKT aur worldwide, 2026 ke baray
studies (Buffer 52M posts, Sprout ~2B engagements, Metricool) + Pakistan
pattern par. Paisa/card/login nahi. Publish nahi karta, sirf schedule deta hai.

- `BEST-TIME-2027.md` — training standard + table + sources
- `best-times-2027.json` — machine-readable slots
- `scheduler.py` — agla best slot ginna: `python3 scheduler.py TikTok`
  ya sab: `python3 scheduler.py --all` ; scoreboard seekhna:
  `python3 scheduler.py --learn scoreboard.json`
- `prompts/` — ChatGPT/Claude/Gemini/Grok/Kimi/Mistral/Perplexity/DeepSeek
- Tests: `python3 -m pytest tests/ -q` ya `python3 tests/test_scheduler.py`

Sach: starting slots hain, guarantee nahi. Asal best time 48 ghantay
scoreboard aur 4 haftay ke apnay data se banta hai.
