#!/usr/bin/env python3
"""Paylaşım kartı: assets/img/og.jpg (1200x630, bütün dillerde aynı). Kullanım: python3 _src/og/make_og.py
Uygulama ikonları assets/img içinden okunur; ikon değişince yeniden çalıştır ve build.py içindeki og.jpg?v= sayısını artır.
Yazı tipi için internet ister."""
import os, subprocess, tempfile
IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "img")
IMG = os.path.realpath(IMG)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# ikon: (zemin, karo içindeki genişlik %)
T = {"kuafix": ("#fff", 74), "turnuvolt": ("linear-gradient(#20262f,#0c0f14)", 84), "pinkorblue": ("linear-gradient(#fff,#f1ecfb)", 80),
     "namaztogether": ("#0A1331", 100), "nobetcozucu": ("#fff", 100), "nobetformal": ("#171f3d", 100), "nothesaplayici": ("#eef", 100),
     "sence": ("#fff", 100), "weddinginvite": ("linear-gradient(#f7f1e6,#e6dccb)", 86)}
# sütunlar soldan sağa, yukarıdan aşağıya
K = [["sence", "turnuvolt", "nothesaplayici", "nobetformal", "kuafix", "sence"],
     ["nobetformal", "pinkorblue", "kuafix", "namaztogether", "pinkorblue", "nobetcozucu"],
     ["namaztogether", "nobetcozucu", "sence", "turnuvolt", "weddinginvite", "nothesaplayici"],
     ["kuafix", "weddinginvite", "nothesaplayici", "nobetcozucu", "nobetformal", "namaztogether"],
     ["turnuvolt", "nobetformal", "pinkorblue", "kuafix", "sence", "turnuvolt"]]
UST = [0, -84, -28, -108, -56]
kolon = "".join(f'<div class="k" style="margin-top:{u}px">' + "".join(
    f'<div class="i" style="background:{T[a][0]}"><img src="file://{IMG}/{a}.png" style="width:{T[a][1]}%"></div>' for a in c) + "</div>" for u, c in zip(UST, K))
HTML = f'''<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Outfit:wght@600&display=swap" rel="stylesheet">
<style>body{{margin:0;width:1200px;height:630px;overflow:hidden;position:relative;background:radial-gradient(60% 90% at 12% 45%,#1b2140,transparent 70%),radial-gradient(60% 80% at 100% 100%,#2a1646,transparent 70%),#07080d}}
.d{{position:absolute;inset:0;-webkit-mask-image:linear-gradient(90deg,transparent 43%,#0006 53%,#000 63%)}}
.w{{position:absolute;left:580px;top:-150px;display:flex;gap:24px;transform:rotate(14deg)}}
.k{{display:flex;flex-direction:column;gap:24px}}
.i{{width:146px;height:146px;border-radius:34px;overflow:hidden;display:flex;align-items:center;justify-content:center;box-shadow:0 18px 40px #000a,inset 0 0 0 1px #ffffff1c}}.i img{{display:block}}
.t{{position:absolute;left:76px;top:0;height:630px;display:flex;flex-direction:column;justify-content:center;gap:34px}}
.t img{{width:170px}}.t b{{font:600 92px/1 Outfit;letter-spacing:-.025em;color:#F6F3EA}}.t i{{font-style:normal;color:#E6B24E}}</style>
<div class="d"><div class="w">{kolon}</div></div>
<div class="t"><img src="file://{IMG}/logo-mark.png"><b>Anber<i>Tech</i></b></div>'''
with tempfile.TemporaryDirectory() as d:
    open(d + "/k.html", "w", encoding="utf-8").write(HTML)
    subprocess.run([CHROME, "--headless=new", f"--user-data-dir={d}/c", "--hide-scrollbars", "--force-device-scale-factor=1", "--window-size=1200,630",
                    "--virtual-time-budget=8000", "--allow-file-access-from-files", f"--screenshot={d}/k.png", f"file://{d}/k.html"], capture_output=True)
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "90", d + "/k.png", "--out", IMG + "/og.jpg"], capture_output=True, check=True)
print("og.jpg", os.path.getsize(IMG + "/og.jpg"))
