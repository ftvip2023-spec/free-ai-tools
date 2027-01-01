# FTVIP Free Connector Hub — GitBook Guide

## Usool

Jo cheez paisay, card ya login mangay: pehle dekho woh kis kaam ke liye hai
aur kya kya kar sakti hai. Phir wohi kaam karne wala muft badal banao, test
karke apply karo, apne paas connect/add karo, aur dusron ke liye GitHub par
free chhor do. Paisay/card bilkul nahi.

## Paid naam aur muft badal

| Paid naam | Kaam | Muft badal |
|---|---|---|
| Perplexity connectors | Computer mein connectors add karna | Pura hub (25 tools) |
| Ahrefs | SEO audit/backlinks | `seo_check` (public page basic SEO) |
| Context7 | Library docs | `docs_search` (local docs) |
| Exa | AI web search | `web_search` + `web_fetch` |
| Speko | Voice AI agents | `voice_script_planner` (script plan) |
| TikTok for Business | TikTok ads | `tiktok_ad_planner` (plan/checklist) |
| Plaud | Device recordings/transcription | `recording_organizer` (local files) |
| Strava | GPS fitness tracking | `fitness_log_add` + `fitness_summary` |
| Unsplash | Stock tasveerein | `image_search` + `local_image_search` |

## Chalana

```bash
python3 hub.py            # MCP server (stdio)
python3 hub.py tools      # tools ki list
python3 hub.py call seo_check '{"url": "https://example.com/"}'
python3 hub.py call docs_search '{"folder": "~/docs", "query": "install"}'
python3 -m unittest test_hub -v
```

Sirf Python 3.10+ chahiye, koi package, key, account ya card nahi.

## Saaf had

Ye asal paid services ke andar ka bypass nahi hai aur un ke andar connect
nahi hota. Muft badal alag se local chaltay hain aur har tool ki had README
aur `registry.json` mein saaf likhi hai. License MIT hai — sab ke liye free.

## Sab AI ke liye (v1.2.0)

Claude, Claude Code, Kimi, Grok, Gemini, ChatGPT, DeepSeek, Perplexity,
Mistral, Copilot, Poe, Character.AI — sab ki paid/card registry
`registry.json` ke `ai_platforms` mein hai: paisay kyun, kaam kya, muft
badal kya, had kya. Naye tools: `budget_planner`, `social_post_planner`,
`invoice_calculate`, `unit_convert`. Kul 29 tools, MIT, sab ke liye free.
Asal paid gate bypass nahi hota; badal alag local chalta hai.
