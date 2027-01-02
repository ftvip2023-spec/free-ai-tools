#!/usr/bin/env python3
"""FTVIP Kinetic Video — muft local template engine (ffmpeg + Pillow).
Masked title, har shot par bara kinetic word, beat cuts, zoom/pan,
confetti outro. Koi paid tool, card ya login nahi. Copyrighted gana,
lyrics ya doosron ki footage istemal nahi hoti — sirf apni media daalo.
Owner: Abdul Mannan Hamza (Ftvip). CEO: Janu. Brand: FTVIP.
"""
import argparse, os, random, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
ACCENT = (255, 90, 31)  # orange accent, reference style jaisa

def font(size):
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def fit_font(draw, text, max_w, start):
    size = start
    while size > 20:
        f = font(size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 8
    return font(20)

def cover(img, w, h):
    img = img.convert("RGB")
    s = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * s) + 1, int(img.height * s) + 1), Image.LANCZOS)
    x = (img.width - w) // 2; y = (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))

def enhance(img):
    """Professional quality: halka autocontrast, rang, tezgi. Chehra/shakal change nahi."""
    img = ImageOps.autocontrast(img.convert("RGB"), cutoff=0.5)
    img = ImageEnhance.Color(img).enhance(1.12)
    img = ImageEnhance.Contrast(img).enhance(1.06)
    img = ImageEnhance.Brightness(img).enhance(1.02)
    img = img.filter(ImageFilter.UnsharpMask(radius=2.2, percent=135, threshold=2))
    return img

def spaced(text):
    return " ".join(list(text.replace(" ", "  ")))

def title_png(path, title, subtitle, w, h, mask_img=None):
    """Masked title: title ke haroof ke andar media dikhta hai.
    Aakhri token accent rang mein. mask_img na ho to solid safed."""
    img = Image.new("RGB", (w, h), (0, 0, 0))
    lines = [l.strip() for l in title.replace("\\n", "\n").split("\n") if l.strip()]
    d = ImageDraw.Draw(img)
    max_w = int(w * 0.86)
    fonts = [fit_font(d, l, max_w, int(h * 0.30)) for l in lines]
    heights = [f.size for f in fonts]
    total = sum(heights) + int(h * 0.04) * (len(lines) - 1)
    y = (h - total) // 2 - int(h * 0.04)
    for line, f in zip(lines, fonts):
        words = line.split()
        mask = Image.new("L", (w, h), 0)
        md = ImageDraw.Draw(mask)
        tw = md.textlength(line, font=f)
        x = (w - tw) // 2
        if len(words) > 1:
            main = " ".join(words[:-1]) + " "
            md.text((x, y), main, font=f, fill=255)
            accent_x = x + md.textlength(main, font=f)
        else:
            md.text((x, y), line, font=f, fill=255)
            accent_x = None
        if mask_img is not None:
            fill = cover(ImageEnhance.Brightness(enhance(Image.open(mask_img))).enhance(1.45), w, h)
            img.paste(fill, (0, 0), mask)
        else:
            img.paste((255, 255, 255), (0, 0), mask)
        d = ImageDraw.Draw(img)
        if accent_x is not None:
            d.text((accent_x, y), words[-1], font=f, fill=ACCENT)
        y += f.size + int(h * 0.04)
    if subtitle:
        sf = font(max(20, int(h * 0.035)))
        st = spaced(subtitle.upper())
        d.text(((w - d.textlength(st, font=sf)) // 2, y + int(h * 0.03)),
               st, font=sf, fill=(255, 255, 255))
    img.save(path)

def word_png(path, word, w, h):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = fit_font(d, word.upper(), int(w * 0.88), int(h * 0.24))
    tw = d.textlength(word.upper(), font=f)
    x = (w - tw) // 2; y = int(h * 0.70)  # lower-third, chehra/product dhakta nahi
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.text((x + 6, y + 8), word.upper(), font=f, fill=(0, 0, 0, 200))
    img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    d.text((x, y), word.upper(), font=f, fill=(255, 255, 255, 255),
           stroke_width=max(2, f.size // 40), stroke_fill=(0, 0, 0, 160))
    img.save(path)

def confetti_frames(folder, base_png, w, h, frames=72, seed=7):
    random.seed(seed)
    base = Image.open(base_png).convert("RGB")
    colors = [(255,90,31),(255,255,255),(255,200,40),(80,200,255),(255,90,160)]
    parts = [(random.uniform(0,w), random.uniform(-h,0), random.uniform(2,5),
              random.uniform(-1.5,1.5), random.uniform(6,16), random.choice(colors))
             for _ in range(220)]
    os.makedirs(folder, exist_ok=True)
    for i in range(frames):
        img = base.copy(); d = ImageDraw.Draw(img)
        for (x,y,vy,vx,s,c) in parts:
            yy = y + vy * i * 2.2; xx = x + vx * i
            if 0 <= yy <= h:
                d.rectangle([xx, yy, xx + s, yy + s * 0.45], fill=c)
        img.save(os.path.join(folder, f"c{i:03d}.png"))

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffmpeg fail:\n" + " ".join(cmd) + "\n" + r.stderr[-2000:])

def segment(media, overlay, out, w, h, dur, zoom_in=True):
    is_video = os.path.splitext(media)[1].lower() in (".mp4",".mov",".mkv",".webm")
    frames = int(dur * 30)
    if is_video:
        vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,"
              f"crop={w}:{h},fps=30,unsharp=5:5:0.7:5:5:0.0,eq=saturation=1.10:contrast=1.04")
        inp = ["-i", media]
    else:
        z = "min(zoom+0.0016,1.18)" if zoom_in else "if(eq(on,1),1.18,max(zoom-0.0016,1.0))"
        enh = out + ".enh.png"
        im = enhance(Image.open(media))
        s2 = max((w*1.4)/im.width, (h*1.4)/im.height)
        im.resize((int(im.width*s2)+1, int(im.height*s2)+1), Image.LANCZOS).save(enh)
        vf = (f"scale={int(w*1.2)}:{int(h*1.2)}:force_original_aspect_ratio=increase:flags=lanczos,crop={int(w*1.2)}:{int(h*1.2)},"
              f"zoompan=z='{z}':d={frames}:s={w}x{h}:fps=30,"
              f"unsharp=5:5:0.7:5:5:0.0,eq=saturation=1.10:contrast=1.04")
        inp = ["-loop", "1", "-i", enh]
    fc = (f"[0:v]{vf}[bg];[1:v]format=yuva420p,fade=t=in:st=0:d=0.12:alpha=1,"
          f"fade=t=out:st={max(dur-0.15,0):.2f}:d=0.15:alpha=1[ov];"
          f"[bg][ov]overlay=0:0,format=yuv420p[v]")
    run(["ffmpeg","-v","error","-y",*inp,"-loop","1","-i",overlay,
         "-filter_complex",fc,"-map","[v]","-t",str(dur),"-r","30",
         "-c:v","libx264","-crf","16","-preset","veryfast","-profile:v","high","-level","4.2",out])

def still_segment(png, out, w, h, dur):
    frames = int(dur * 30)
    vf = (f"scale={int(w*1.2)}:{int(h*1.2)},zoompan=z='min(zoom+0.0012,1.12)':d={frames}:"
          f"s={w}x{h}:fps=30,format=yuv420p")
    run(["ffmpeg","-v","error","-y","-loop","1","-i",png,"-vf",vf,
         "-t",str(dur),"-r","30","-c:v","libx264","-crf","16","-preset","veryfast","-profile:v","high","-level","4.2",out])

def main():
    ap = argparse.ArgumentParser(description="FTVIP Kinetic Video engine")
    ap.add_argument("--media", nargs="+", required=True, help="apni photos/videos")
    ap.add_argument("--words", required=True, help="comma se alag kinetic words")
    ap.add_argument("--title", default="FTVIP\\nMASTER 5.0")
    ap.add_argument("--subtitle", default="FTVIP")
    ap.add_argument("--out", required=True)
    ap.add_argument("--vertical", action="store_true", help="1080x1920, warna 1920x1080")
    ap.add_argument("--shot", type=float, default=0.65, help="har shot second (beat cut)")
    ap.add_argument("--music", default=None, help="apna/license wala gana; na ho to generated beat")
    a = ap.parse_args()
    for m in a.media:
        if not os.path.exists(m):
            sys.exit(f"media nahi mili: {m}")
    w, h = (1080, 1920) if a.vertical else (1920, 1080)
    words = [x.strip() for x in a.words.split(",") if x.strip()]
    if not words:
        sys.exit("words khaali hain")
    tmp = tempfile.mkdtemp(prefix="ftvip-kinetic-")
    segs = []
    # 1) Masked title opening
    tp = os.path.join(tmp, "title.png")
    first_img = next((m for m in a.media if not m.lower().endswith((".mp4",".mov",".mkv",".webm"))), None)
    title_png(tp, a.title, a.subtitle, w, h, mask_img=first_img)
    s = os.path.join(tmp, "seg-title.mp4"); still_segment(tp, s, w, h, 2.2); segs.append(s)
    # 2) Beat-cut shots, har shot par ek kinetic word
    for i, media in enumerate(a.media):
        wp = os.path.join(tmp, f"word{i}.png")
        word_png(wp, words[i % len(words)], w, h)
        s = os.path.join(tmp, f"seg{i}.mp4")
        segment(media, wp, s, w, h, a.shot, zoom_in=(i % 2 == 0))
        segs.append(s)
    # 3) Confetti outro, solid title
    op = os.path.join(tmp, "outro.png")
    title_png(op, a.title, a.subtitle, w, h, mask_img=None)
    cf = os.path.join(tmp, "confetti"); confetti_frames(cf, op, w, h)
    s = os.path.join(tmp, "seg-outro.mp4")
    run(["ffmpeg","-v","error","-y","-framerate","30","-i",os.path.join(cf,"c%03d.png"),
         "-c:v","libx264","-crf","16","-preset","veryfast","-profile:v","high","-level","4.2","-pix_fmt","yuv420p",s])
    segs.append(s)
    # Concat + audio
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        for s in segs:
            f.write(f"file '{s}'\n")
    total = 2.2 + a.shot * len(a.media) + 2.4
    silent = os.path.join(tmp, "silent.mp4")
    run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",lst,
         "-c","copy",silent])
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    if a.music:
        run(["ffmpeg","-v","error","-y","-i",silent,"-i",a.music,
             "-map","0:v","-map","1:a","-t",str(total),
             "-af",f"afade=t=out:st={max(total-1.5,0):.2f}:d=1.5,loudnorm",
             "-c:v","copy","-c:a","aac","-shortest",a.out])
    else:
        beat = (f"aevalsrc='sin(2*PI*55*t)*exp(-mod(t,{a.shot})*14)"
                f"+0.25*sin(2*PI*880*t)*exp(-mod(t,{a.shot/2})*45)':d={total}:s=44100")
        run(["ffmpeg","-v","error","-y","-i",silent,"-f","lavfi","-i",beat,
             "-map","0:v","-map","1:a","-af","loudnorm",
             "-c:v","copy","-c:a","aac","-shortest",a.out])
    print(f"OK {a.out} takreeban {total:.1f}s {w}x{h} shots={len(a.media)}")

if __name__ == "__main__":
    main()
