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

## Kya milta hai (16 tools, baghair key/account)

| Tool | Kaam |
|---|---|
| `task_add` / `task_list` / `task_done` | Local tasks (SQLite, sirf apni machine par) |
| `note_add` / `note_search` | Local notes aur search |
| `calculate` | Safe calculator (`+ - * / // % **`, `eval` nahi) |
| `datetime_now` / `date_add` / `date_diff` | Waqt (default Asia/Karachi) aur date math |
| `text_stats` / `slugify` / `summarize` | Text gintee, slug, local extractive summary |
| `web_fetch` | Public web page ka saaf text, baghair API key |
| `web_search` | Web search (DuckDuckGo public HTML), baghair key/account |
| `registry` | Paid connector categories aur un ke free badal (`registry.json`) |
| `agents_list` | Claude Code agents registry ki gintee/naam (sirf registry; agents ka chalna Claude Code sign-in/plan par hai) |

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
