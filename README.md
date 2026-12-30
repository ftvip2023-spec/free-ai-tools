# Free AI Tools — Paid Tools ke Free Badal

Ye ek saaf, muft aur open-source list/setup hai. Is mein koi zaati maloomat,
password, code ya account detail nahi hai. Kisi paid service ki nakal nahi ki
gayi; sirf un ke kaam ke liye pehle se maujood free/open-source tools joray
gaye hain, aur ek chhota apna assistant shell likha gaya hai.

## Naam aur kaam

| Paid tool | Kaam | Free badal | License |
|---|---|---|---|
| ElevenLabs | Text se awaaz | Piper TTS | GPL-3.0 |
| remove.bg / Clipdrop | Tasveer ka background hatana | rembg (u2netp model) | MIT |
| Grammarly Pro (style hissa) | English style check | proselint | BSD-3 |
| Firecrawl | Website se saaf text | trafilatura | Apache-2.0 |
| Adobe Acrobat (buniyadi) | PDF banana/parhna/jodna | pypdf | BSD |
| Tavily / Exa (search hissa) | Web search | ddgs | MIT |
| Zapier / Make | Automation | n8n | Sustainable Use / fair-code |
| Descript / Otter (transcription) | Awaaz se text | whisper.cpp | MIT |
| Stonic / Jarvis type | Desktop voice assistant | `assistant.py` + `hud.html` + openWakeWord + Piper + whisper.cpp | MIT (apna code) |
| Freshdesk / Zendesk | Customer support tickets | `support_desk.py` (local, koi account nahi) | MIT (apna code) |
| Hootsuite / WoopSocial / Sentworth | Social post schedule, YouTube | Postiz/BulkPublish + YouTube Studio khud | — |
| Salesforce | CRM | EspoCRM / SuiteCRM | GPL/AGPL |
| Manifest | Inventory record | Google Sheets / local list | — |

Poori tafseel, har paid cheez kya karti hai aur paisay kyun mangti hai,
`PAID-ALTERNATIVES.md` mein hai.

## Engineering

- **Zuban:** Python 3.12, ek HTML file (koi CDN nahi, offline chalta hai).
- **Assistant shell (`assistant.py`):** command samajhta hai — waqt/tareekh,
  system status (psutil), notes/reminders (SQLite, sirf local), hisab
  (safe AST calculator, `eval` nahi), file search, salaam/jawab.
- **Awaaz sunna:** whisper.cpp (local binary), Urdu/English.
- **Awaaz bolna:** Piper TTS (local), Urdu/English voice model alag se
  download hota hai, repo mein model file nahi rakhi gayi.
- **Wake-word:** openWakeWord ka `hey_jarvis` model, 16kHz mono wav par score.
- **HUD (`hud.html`):** sci-fi orb wali local screen, koi bahar ki request nahi.
- **Data:** sab local hai. Notes/reminders `memory.sqlite` mein rehtay hain,
  jo `.gitignore` mein hai taake galti se upload na ho.
- **Paths:** koi hard-coded zaati path nahi. Env vars se badlay ja sakte hain:
  `PIPER_BIN`, `PIPER_VOICE`, `WHISPER_BIN`, `WHISPER_MODEL`, `ASSISTANT_TZ`
  (default `UTC`; apna timezone chahiye to masalan `ASSISTANT_TZ=Europe/London`
  ki jagah apna IANA timezone likhein).

## Support desk (Freshdesk ka muft badal)

Koi account, business email ya paisa nahi chahiye. Sirf Python chahiye:

```bash
python3 support_desk.py add "Customer naam" "Masla kya hai" --priority high
python3 support_desk.py list --status open
python3 support_desk.py reply 1 "Jawab ka text"
python3 support_desk.py close 1
python3 support_desk.py search lafz
python3 support_desk.py export tickets.csv
python3 support_desk.py stats
```

Data local `support_desk.sqlite` file mein rehta hai, bahar nahi jata.

## Chalana

```bash
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
./venv/bin/python assistant.py "waqt kya hai"
./venv/bin/python assistant.py "system status"
./venv/bin/python assistant.py "yaad rakho: test note"
./venv/bin/python assistant.py "hisab 1250*40"
./venv/bin/python assistant.py "reminder dikhao"
```

Awaaz ke liye Piper aur whisper.cpp alag se install karke env vars set karein:

```bash
export PIPER_BIN=/path/to/piper
export PIPER_VOICE=/path/to/ur_PK-fasih-medium.onnx
export WHISPER_BIN=/path/to/whisper-cli
export WHISPER_MODEL=/path/to/ggml-base-q5_1.bin
./venv/bin/python assistant.py --listen awaaz16k.wav
./venv/bin/python assistant.py --speak jawab.wav "salam"
./venv/bin/python assistant.py --wake awaaz16k.wav
```

## Hadain (saaf baat)

- Local bara LLM (ChatGPT Plus/Claude Pro jaisa) is package mein nahi hai;
  us ke liye zyada RAM/GPU ya API key chahiye.
- Tasveer/video banana (Midjourney/Runway jaisa) bhi nahi hai; GPU chahiye.
- ddgs search query DuckDuckGo ko jati hai; zaati data us se na bhejen.
- Har tool ka apna license hai; istemal se pehle us ki sharaait parh lein.

## License

Apna code (`assistant.py`, `hud.html`, ye README) MIT license mein hai.
Baaki tools apne apne license ke tehat hain, un ka code yahan nahi rakha gaya.
