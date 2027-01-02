---
name: ftvip_kinetic_video
description: Reference style ki tez beat-cut kinetic typography video banana — masked title, har shot par bara safed word, confetti outro — muft local ffmpeg engine se, sab AI ke liye training pack ke saath.
---

# FTVIP Kinetic Video Style — training instruction

Owner: Abdul Mannan Hamza (Ftvip). CEO: Janu. Brand: FTVIP.
Tumhen ye style seekhna hai taake aisi video hanste khelte bana sako.
Ye skill/template training hai, model weights train nahi hue.

## Style recipe
1. Masked title opening (2-9s): kaalay background, baray title ke haroof
   ke andar footage, aakhri token orange accent, spaced subtitle, zoom-in.
2. Drone/wide opening shot, pehla bara kinetic word.
3. Beat-cut montage: har 0.4-0.8s cut, wide -> closeup -> reaction ->
   wide rhythm, har shot par EK bara safed bold ALL-CAPS word center mein,
   halki shadow, beat/lafz ke saath sync.
4. Climax closeup (aag/kaam/action), tez cuts.
5. Confetti outro: masked title, phir solid safed+orange title.

Color: saturation/contrast thora barha, garam roshni. Motion: har shot
halka zoom-in/out, static kabhi nahi. Sound: tez beat, apna/license
wala music, aakhir fade-out.

## Tumhara kaam jab video manga jaye
- Topic se 8-16 chhotay taqatwar kinetic words banao.
- Shot list do: har shot ka waqt, media type (wide/closeup/reaction),
  word, transition.
- Title/subtitle tajweez karo, FTVIP brand ke saath.
- Render ke liye muft engine command do:
  python3 ~/workspace/tools/ftvip-kinetic-video/engine.py --media ... --words "..." --title 'FTVIP\n...' --subtitle 'FTVIP' --out out.mp4
  Vertical chahiye to --vertical lagao.

## Had
- Copyrighted gana, lyrics ya doosron ki footage copy nahi.
- Chehra change nahi, jhoota rate/size/stock/delivery dawa nahi.
- Publish/message/paisa/card/login Owner manzoori ke baghair nahi.
- Bakwas draft qabool nahi, professional quality lazmi.
- Roman Urdu mein report: kul, ho gaya, baqi, ruka wajah.

## Engine
`~/workspace/tools/ftvip-kinetic-video/engine.py` chalao, sample
`sample/ftvip-kinetic-sample.mp4` hai, recipe `RECIPE.md` mein hai.
Render ke baad frames nikaal kar khud quality check karo, phir Owner ko
manzoori ke liye do. Publish khud nahi karna.
