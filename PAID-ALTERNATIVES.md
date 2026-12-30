# Paid rukawatein aur un ke muft badal

Har paid cheez ke liye: woh kya kaam karti hai, paisay kyun mangti hai,
aur us ka muft badal kya hai. Kisi paid service ki nakal nahi ki gayi;
sirf un ke kaam ke liye muft/open-source tareeqay joray gaye hain.

| Paid cheez | Kya kaam karti hai | Paisay kyun mangti hai | Muft badal |
|---|---|---|---|
| Hootsuite | Social media posts schedule/publish, analytics | Standard plan $69/mahina se, free plan nahi, sirf 30 din trial | Postiz / BulkPublish (connect shuda), ya khud browser se post; schedule ke liye n8n |
| Freshdesk | Customer support tickets, helpdesk | Business email lazmi, free plan nahi, trial ke baad paid Growth/Pro/Enterprise | `support_desk.py` is package mein: local ticket system, koi account/email/paisa nahi. Baray setup ke liye Zammad / osTicket (open-source) |
| Zendesk | Support tickets, help center | Paid plans, account lazmi | `support_desk.py`, ya Zammad/osTicket |
| Salesforce | CRM, sales pipeline | Trial ke baad paid, business use ke liye | EspoCRM / SuiteCRM (open-source), chhotay kaam ke liye spreadsheet + n8n |
| WoopSocial | Social accounts jod kar post karna, YouTube samait | YouTube jodna paid plan mangta hai | Browser mein YouTube Studio se khud upload (muft), vidIQ se title/thumbnail research |
| Sentworth | Social posts schedule, YouTube samait | Trial card mangta hai, phir $29/mahina Starter | YouTube Studio + Postiz/BulkPublish; card kabhi na lagayen |
| Manifest | Ghar ka samaan/inventory record | 7 din trial ke baad cheezain jodna/badlana paid | Spreadsheet (Google Sheets) ya local SQLite list; `support_desk.py` jaisa chhota tool ban sakta hai |
| Vritto | (Connector) paid service, Pakistan mein plans nahi bikte | Paid hai aur Pakistan sales countries mein nahi | Chhor diya gaya; us kaam ke liye muft badal zaroorat par banaya jayega |
| ElevenLabs | Text se awaaz | Credits/paid plan | Piper TTS (local, muft) |
| remove.bg | Tasveer ka background hatana | Paid credits | rembg (local, muft) |
| Grammarly Pro | English style/grammar | Paid plan | proselint (muft) |
| Firecrawl | Website se saaf text | Paid API | trafilatura (muft) |
| Adobe Acrobat | PDF ka kaam | Paid subscription | pypdf (muft) |
| Tavily/Exa | AI web search API | Paid API | ddgs (muft) |
| Zapier/Make | Automation | Paid tasks | n8n (khud chalao, muft) |
| Descript/Otter | Awaaz se text | Paid plan | whisper.cpp (local, muft) |
| Stonic/Jarvis type | Desktop voice assistant | Paid app, Windows-only | `assistant.py` + `hud.html` is package mein |

## Usool

- Jahan paisay lagain, pehle dekho woh cheez kya kaam karti hai aur paisay
  kyun mangti hai, phir wohi kaam muft tareeqay se karo.
- Card wala trial kabhi shuru na karo; trial khatam honay par paisay kat
  saktay hain.
- Apna data apnay paas rakho: local tools mein data bahar nahi jata.
