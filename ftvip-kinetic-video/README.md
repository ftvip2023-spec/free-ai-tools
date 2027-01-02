# FTVIP Kinetic Video — sab AI ki training pack aur muft engine

Owner: Abdul Mannan Hamza (Ftvip). CEO: Janu. Brand: FTVIP.

Reference video (Denning MasterChef 5.0 style) se seekha gaya template:
masked title, drone opening, beat-synced tez cuts, har shot par bara
safed kinetic word, closeups, crowd/judges, confetti outro.
Ye model weights ki training nahi hai — ye skill/template/prompt
training hai, taake har AI yehi style hanste khelte bana sakay.
Copyrighted gana, lyrics ya asal footage copy nahi hoti.

## Muft engine (paid editor ka badal)
Sirf ffmpeg + Pillow, koi paisa/card/login nahi.

    python3 engine.py \
      --media photo1.jpg photo2.jpg clip1.mp4 \
      --words "THESE,DESIGNS,STRONG,STYLE,FTVIP" \
      --title 'FTVIP\nWOODEN LEGS' --subtitle 'FTVIP KARACHI' \
      --out sample/out.mp4

- `--vertical` se 1080x1920 (Reels/Shorts/TikTok), warna 1920x1080.
- `--shot 0.65` har cut ki lambai second mein (beat ke hisaab se badlo).
- `--music gana.mp3` apna/license wala gana; na do to generated beat.
- Sample: `sample/ftvip-kinetic-sample.mp4` (asal FTVIP product tasveeron se).

## Har AI ko kya mila
- Janu/Muse: custom skill `ftvip_kinetic_video`.
- Claude Code: agent + skill + command (FTVIP package mein bhi).
- ChatGPT, Gemini, Grok, Kimi, Mistral, Perplexity, DeepSeek:
  `prompts/` mein har ek ke liye tayyar instruction file — wahan paste
  karne se wohi style, shot list aur words bana dega.
- FTVIP Social Autopilot: Video Generator/Editing role mein ye workflow
  shamil hai; publish hamesha Owner manzoori ke baad.

## Had
- Chehra change nahi, jhoota rate/size/stock/delivery dawa nahi.
- Publish/message/paisa/login Owner manzoori ke baghair nahi.
- Bakwas draft qabool nahi; professional quality check lazmi.

## Quality audit rule (2027-01-02)
Asal bheji tasveer hi lagegi, screenshot/code wali tasveer kabhi nahi.
Source ratio ke hisaab se vertical/landscape chuno, portrait tasveer ko
landscape crop karke quality bakwas nahi karni. Engine enhance + Lanczos
upscale + unsharp + CRF15 karta hai, chehra change nahi hota. Text
lower-third par, chehray par kabhi nahi. Frames audit 95+ warna REDO.
