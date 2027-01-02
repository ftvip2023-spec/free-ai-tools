# FTVIP Janu Voice Bridge — Alexa + Siri

Owner: **Abdul Mannan Hamza (Ftvip)** | CEO: **Janu** | Brand: **FTVIP**

Ye muft bridge Janu ko Amazon Alexa aur Apple Siri se jodne ke liye tayyar hai.
Abhi **Connected nahi hai** — asal connect Owner ke Amazon/Apple account aur
device se hoga, neeche exact qadam diye hain. Koi paisa, card, login ya publish
is package se nahi hua, aur koi secret is mein nahi hai.

## Kya tayyar hai
- `alexa/interaction-model-en-US.json` — invocation "janu ftvip", intents:
  Status, CreateTask (slot: task), Sensitive, Help/Stop/Cancel/Fallback.
  Commands Roman Urdu/English mix: "Alexa, open janu ftvip",
  "Alexa, ask janu ftvip status batao",
  "Alexa, ask janu ftvip task note karo kal ki report tayyar karna".
- `alexa/skill.json` — skill manifest template (endpoint placeholder).
- `alexa/account-linking.md` — OAuth 2.0 account-linking design, secret baghair.
- `server/bridge.py` — mehfooz local handler: Alexa request + Siri Shortcut
  payload, applicationId check, token gate, approval queue (`queue.jsonl`).
- `siri/shortcuts-spec.json` — 3 Shortcuts ki tayyar spec: Janu Status,
  Janu Task, Janu Daily Report (Get Contents of URL → Speak Text).
- `siri/JanuFTVIPIntent.swift` — App Intents + App Shortcuts sample code.
- `tests/test_bridge.py` — tests.

## Approval gate (lazmi)
Publish, message, paisa/payment, card, login/password voice se **kabhi nahi**
hoga. Aisi command queue mein `pending_owner_approval` banegi; Owner Janu
chat mein manzoori dega tab hi aagay barhega.

## Alexa asal connect — Owner ka ek qadam
Amazon Developer account (muft) se Alexa developer console mein Custom skill
"Janu FTVIP" banao, `interaction-model-en-US.json` JSON Editor mein daal kar
Build karo, endpoint par is bridge ka HTTPS/Lambda address lagao, phir Test
tab ya apne Echo/Alexa app (usi Amazon account) se "Alexa, open janu ftvip"
bolo. Skill publish karna alag manzoori se hoga; development test ke liye
publish lazmi nahi. Routines mein skill tab aayegi jab skill device par
enable ho; custom task/routine action ke liye skill certified/published
chahiye hoti hai.

## Siri asal connect — Owner ka ek qadam
iPhone/iPad/Mac par Shortcuts app mein `siri/shortcuts-spec.json` ke mutabiq
3 shortcuts banao, bridge ka HTTPS address aur token (secure vault se) lagao,
phir Siri ko shortcut ka naam bolo: "Hey Siri, Janu Status". Importable
`.shortcut` file Apple device par Shortcuts app se hi export/share hoti hai
(iCloud link ya file), is liye yahan jhooti file nahi banayi gayi.
App Intents wala asal app Xcode/Mac se banega; free Apple Account se apne
device par test mumkin hai, lekin distribution aur Siri jaisi capabilities
ke liye paid Apple Developer Program ($99/saal) chahiye — paisa Owner ki
khaas manzoori ke baghair nahi lagega.

## Chalana / test
```
python3 -m unittest discover -s tests -v
echo '{"command":"status report"}' | python3 server/bridge.py
```

## Official sources
- Alexa custom skill banana/test: https://developer.amazon.com/en-US/docs/alexa/alexa-skills-kit-sdk-for-nodejs/develop-your-first-skill.html
- Alexa account linking requirements: https://developer.amazon.com/docs/alexaplus/account-linking/requirements-account-linking
- Alexa routines/custom task: https://developer.amazon.com/en-US/docs/alexa/custom-skills/integrate-custom-task-with-alexa-routines.html
- Siri Shortcuts voice se chalana: https://support.apple.com/en-au/guide/shortcuts/apd07c25bb38/ios
- Shortcuts share/export: https://support.apple.com/en-gb/guide/shortcuts-mac/apdf01f8c054/mac
- App Intents / Siri: https://developer.apple.com/documentation/AppIntents/bringing-custom-actions-and-content-to-siri
- Apple Developer Program / free account haden: https://developer.apple.com/support/compare-memberships/

## GitHub free publish
Package MIT license ke sath sab ke liye free hai, koi secret/zaati
maloomat nahi. Ye `ftvip2023-spec/free-ai-tools` repo mein
`ftvip-voice-bridge/` folder ke naam se publish hai.
