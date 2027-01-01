# FTVIP Free Connector Hub — Paid Connector Gate ka Muft Badal

## Paisay kyun mangay jatay hain? (saaf wajah)

Perplexity jaisi services apne **Computer** feature mein connectors/plugins
add karne ki sahulat paid plans tak mehdood rakhti hain. Perplexity Free plan
par kisi naye connector par **Connect** dabane se dialog aata hai:
*"Upgrade to add connectors — Upgrade to Pro or Max"*
(Pro **$20/month**, Max **$200/month**), chaahay woh teesri service khud
muft hi kyun na ho. Ye un ke business model ki gate hai: connector chalane ka
compute, maintenance aur support ka kharcha paid plan se nikalta hai.

**Saaf baat:** ye hub Perplexity (ya kisi paid service) ke andar ka bypass
**nahi** hai. Paid gate wahan waisi ki waisi rehti hai. Ye hub wohi aam
connector walay kaam **alag se, local aur muft** deta hai, taake paisay diye
baghair kaam ho jaye. Sab ke liye free hai, MIT license ke saath.

## Paid/card/login walay naam aur un ke muft badal (v1.1.0)

Usool: jo cheez paisay/card/login mangay, pehle dekho woh kis kaam ke liye
hai aur kya kya kar sakti hai, phir wohi kaam karne wala muft badal banao,
test karo, apne paas add karo aur sab ke liye free chhor do. Paisay/card
bilkul nahi.

| Paid naam | Kya karta hai | Paisay/login kyun | Muft badal tool | Had |
|---|---|---|---|---|
| Ahrefs | SEO backlinks, keywords, site audit | Paid subscription + account | `seo_check` | Sirf public page basic SEO; backlink data nahi |
| Context7 (+ duplicate) | Library docs AI ko deta hai | Account login/OAuth | `docs_search` | Sirf local docs search |
| Exa | AI web search API | API key, credits ke baad paid | `web_search` + `web_fetch` | Public results; neural ranking nahi |
| Speko | Voice AI phone agents | Account + paid usage | `voice_script_planner` | Sirf script plan; asal call/awaaz nahi |
| TikTok for Business | TikTok ads aur reports | Ads account + budget/card | `tiktok_ad_planner` | Sirf plan/checklist; ads nahi chaltay |
| Plaud | Device recordings, transcription | Plaud device + account lazmi | `recording_organizer` | Sirf local files; device/cloud nahi |
| Strava | GPS fitness tracking, social | Account, kuch features subscription | `fitness_log_add` + `fitness_summary` | Sirf local log; GPS/social nahi |
| Unsplash | Stock tasveerein, API | API account/key; connector server error | `image_search` + `local_image_search` | Open-licensed tasveerein; license check karo |

**Saaf baat dobara:** in asal paid services ke andar connect **nahi** hua.
Muft badal alag se local/free chaltay hain, upar wali had ke saath.

## Kya milta hai (25 tools, baghair key/account)

| Tool | Kaam |
|---|---|
| `task_add` / `task_list` / `task_done` | Local tasks (SQLite, sirf apni machine par) |
| `note_add` / `note_search` | Local notes aur search |
| `calculate` | Safe calculator (`+ - * / // % **`, `eval` nahi) |
| `datetime_now` / `date_add` / `date_diff` | Waqt (default Asia/Karachi) aur date math |
| `text_stats` / `slugify` / `summarize` | Text gintee, slug, local extractive summary |
| `web_fetch` | Public web page ka saaf text, baghair API key |
| `web_search` | Web search (DuckDuckGo public HTML), baghair key/account |
| `registry` | Paid connector categories, paid services aur un ke free badal (`registry.json`) |
| `agents_list` | Claude Code agents registry ki gintee/naam (sirf registry; agents ka chalna Claude Code sign-in/plan par hai) |
| `seo_check` | Ahrefs badal: title/meta/headings/links/images/robots/sitemap check |
| `docs_search` | Context7 badal: local folder ki markdown/text docs search |
| `voice_script_planner` | Speko badal: voice script chunks, waqt andaza, checklist |
| `tiktok_ad_planner` | TikTok badal: budget split, campaign structure, creative checklist |
| `recording_organizer` | Plaud badal: local audio/transcript files ki list aur jori |
| `fitness_log_add` / `fitness_summary` | Strava badal: local fitness log aur summary |
| `image_search` | Unsplash badal: Openverse/Wikimedia open tasveerein, baghair key |
| `local_image_search` | Unsplash badal offline: apni image library filename search |

## Chalana

Sirf Python 3.10+ chahiye, koi package install nahi karna.

```bash
# MCP server (stdio) — Claude Code / kisi bhi MCP client ke liye
python3 hub.py

# CLI se seedha tool chalao
python3 hub.py call calculate '{"expression": "2+3*4"}'
python3 hub.py call task_add '{"title": "Pehla task"}'
python3 hub.py tools
```

MCP client config ki misaal:

```json
{
  "mcpServers": {
    "ftvip-free-connector-hub": {
      "command": "python3",
      "args": ["/path/to/ftvip-free-connector-hub/hub.py"]
    }
  }
}
```

## Test

```bash
python3 -m unittest test_hub -v
```

## Data aur hifazat

- Data sirf local `hub-data.sqlite` mein rehta hai (path `FTVIP_HUB_DB`
  environment variable se badal sakte ho).
- Is code/registry mein koi personal maloomat, email, phone, password ya
  token nahi hai.
- `web_fetch`/`web_search` sirf public web par jatay hain, koi login nahi.

## License

MIT — muft istemal karo, aagay baanto, behtar banao.

## Sab AI registry (v1.2.0)

`registry.json` ke `ai_platforms` mein Claude, Claude Code, Kimi, Grok,
Gemini, ChatGPT, DeepSeek, Perplexity, Mistral, Copilot, Poe aur
Character.AI — har ek ke paid/card walay mashhoor connectors, paisay ki
wajah, un ka kaam, muft badal tool aur had likhi hai. Naye tools:
`budget_planner` (financial data badal), `social_post_planner`
(Hootsuite/Buffer badal), `invoice_calculate` (Xero/QuickBooks badal),
`unit_convert` (paid converter badal). Kul **29 tools**.

Jahan kisi AI ke andar MCP/custom connector support ho wahan ye hub wahan
add ho sakta hai; jahan support nahi wahan ye alag local chalta hai. Kisi
asal paid service ke andar connect honay ya gate bypass ka dawa nahi hai.

## Canva badal (v1.3.0)

Canva account/MFA (authenticator QR) aur kuch paid features mangta hai, aur
Mistral mein Canva + Canva Custom MCP isi QR par rukay hain. Design ka kaam
rukay nahi, is liye muft badal add hai:

- `design_planner` — design brief: size presets (social post 1080x1080,
  story 1080x1920, poster A4, logo 1024x1024, presentation 1920x1080,
  banner), color palette (professional/warm/fresh/bold/calm), text layout
  zones aur export checklist.
- `design_svg` — wohi design local SVG file ki soorat mein bana deta hai,
  baghair account ke. Browser mein kholo ya PNG/PDF export ke liye istemal
  karo.

**Saaf had:** ye asal Canva/Mistral connect nahi hai. Canva templates,
brand kit aur Mistral 51/51 ab bhi MFA QR walay qadam par hain, jo sirf
account walay ke phone se hota hai. Lekin design ka roz ka kaam is muft
badal se abhi ho sakta hai. Kul **31 tools**.
