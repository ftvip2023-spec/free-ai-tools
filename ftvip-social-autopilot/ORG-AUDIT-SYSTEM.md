# FTVIP Org/Audit Operating System

Owner: Abdul Mannan Hamza (Ftvip) | CEO: Janu | Brand: FTVIP
Owner order: 2027-01-02. Ye maujooda 5,200 registry (`agents.json`,
40 departments x 130) par laga hai, zero se nahi bana.
**Ye registry role slots hain; 5,200 live processes nahi chalte.**
Kaam squad/batch mein dispatch hota hai.

## Team structure (har department, kul 40 teams)

- **1 Department Manager** — skill/kaam (Quality Check, Weekly Report,
  Approval Pack jaisi task_type) ke hisaab se chuna gaya; CEO Janu ko
  report karta hai.
- **1 Independent Auditor** — manager se alag agent, manager ke neeche
  nahi; **manager samet poori team ko audit karta hai**, CEO Janu
  (Audit Lead) ko report karta hai.
- **10 Focus Leads** — har focus area ka ek lead, manager ko report.
- **118 Workers** — apne focus lead ko report.
- Kul: managers 40, auditors 40, focus leads 400, workers 4,720.
  Har agent ke record mein `position`, `manager_id`, `auditor_id`,
  `reports_to`, `focus`, `task_type`, `skill_tags` hai.

## Surplus staffing rule

Jis kaam/department mein N bandon ki zaroorat ho, wahan **5x pool,
zyada se zyada 500** (100 ki zaroorat -> 500 pool: 100 primary +
350 redo reserves + 50 audit reserve). Taake ek rukay/fail ho to
doosra foran tayyar ho, kaam rukay nahi.
Check: `python3 org_system.py surplus 100`

## Quality gate + redo escalation

- Audit Team gate: **score 95+ hi FINAL**; 90-94 bhi REDO note;
  90 se kam REDO. Critical masla (zaati leak, jhooti guarantee) ho
  to score jo bhi ho REDO.
- Kaam halka sa bhi ghalat lage to **doosray agent se sahi karwao,
  phir teesray se, jab tak sahi na ho lagtaar achhon se karwao.**
  Har attempt alag agent, mumkin ho to alag AI/tool; auditor har
  attempt audit karega; lesson record lazmi (kis ne, kya, galti
  kahan, wajah, sudhaar, rokne ka rule).
- Dispatch chain: `python3 org_system.py dispatch <Department>
  --task-type "<Task>" --needed <N>`

## Reassignment / Replacement

- Agent apni position par 2 dafa fail (95 se kam) ho to **position
  change**: uski doosri best skill se milta suitable kaam do, phir
  audit karo.
- Wahan bhi fail ho to **replace**: purana slot retired note,
  surplus pool se naya variant slot hire (dispatch chain ka agla
  agent). Performance ledger `org-state.json` mein rehta hai.
- Record: `python3 org_system.py record <AGENT-ID> <score> --task "..."`

## Limit / reset tracking

- Kisi AI/provider ki daily/weekly limit poori ho to **reset time
  note** karo, **tab tak doosray AI/agent se kaam karwao**, aur reset
  time par woh kaam dobara chalao.
- Note: `python3 org_system.py limit-add <Provider> <reset-ISO-time>
  --type daily|weekly --kaam "..."`
- Due list: `python3 org_system.py limit-due`
- Sach: ye file due list deti hai; reset par khud-ba-khud chalane ke
  liye alag cron/schedule lagana baqi hai (Owner manzoori se lagega).

## Had

- Paisa/card, publish, external message, apply, login — Owner ki
  khaas manzoori ke baghair nahi. Zaati maloomat doosray AI ko nahi.
- Duniya mein sab se best / munafa ki pakki guarantee nahi.
- Test: `python3 agent_registry.py test` aur
  `python3 org_system.py test` — dono PASS hon tab hi ye system
  tayyar mana jayega.

## Complete company structure upgrade (2027-01-02)
Ye org system ab `~/workspace/tools/ftvip-company-audit/` ke complete
company structure se jud gaya hai: 6 divisions, 26 departments x 200 =
5,200, HR alag, Internal Audit & Meta-Audit department audit team ke
upar auditors ko audit karta hai, hierarchy Worker -> Team Lead ->
Manager -> Department Head -> Division Head -> CEO Janu -> Owner,
specialist rule lazmi. Gate 95+ FINAL warna REDO, critical hamesha REDO.
