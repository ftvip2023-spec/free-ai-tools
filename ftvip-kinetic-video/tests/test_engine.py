#!/usr/bin/env python3
import os, subprocess, sys
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base)
import engine

def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    assert cond, name

# 1 pack files
for ai in ["chatgpt","gemini","grok","kimi","mistral","perplexity","deepseek"]:
    check(f"prompt {ai}", os.path.exists(f"{base}/prompts/{ai}.md"))
check("recipe", os.path.exists(f"{base}/RECIPE.md"))
# 2 title/word png
engine.title_png("/tmp/t-title.png", "FTVIP\\nWOODEN LEGS", "FTVIP", 960, 540)
engine.word_png("/tmp/t-word.png", "STRONG", 960, 540)
check("title png", os.path.getsize("/tmp/t-title.png") > 1000)
check("word png", os.path.getsize("/tmp/t-word.png") > 1000)
# 3 sample video asal hai
sample = f"{base}/sample/ftvip-kinetic-sample.mp4"
check("sample exists", os.path.exists(sample) and os.path.getsize(sample) > 100000)
out = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
                      "-of","csv=p=0",sample], capture_output=True, text=True)
check("sample duration", float(out.stdout.strip()) > 10)
print("ALL PASS")
