"""Rebuild the README images: before/after renders, the terminal demo GIF and the social preview.

    pip install cairosvg pillow && python docs/make_assets.py
Needs the DejaVu fonts (fonts-dejavu-core on Debian/Ubuntu).
"""
from __future__ import annotations

import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile

import cairosvg
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
EX = ROOT / "examples"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BG, FG, DIM = (22, 24, 29), (220, 223, 228), (130, 136, 146)
COL = {"ok": (110, 200, 120), "WARN": (230, 190, 80), "FAIL": (240, 95, 90), "fixed": (110, 200, 120),
       "PASS": (110, 200, 120), "skip": (130, 136, 146)}

sys.path.insert(0, str(ROOT / "src"))
from kerfkit import check_file  # noqa: E402


def render(svg_text, px_per_mm=8, marks=()):
    svg_text = re.sub(r'stroke-width="[^"]*"', 'stroke-width="0.35"', svg_text)
    m = re.search(r'viewBox="([^"]+)"', svg_text)
    vb = [float(v) for v in m.group(1).split()]
    w, h = int(vb[2] * px_per_mm), int(vb[3] * px_per_mm)
    png = cairosvg.svg2png(bytestring=svg_text.encode(), output_width=w, output_height=h, background_color="white")
    im = Image.open(io.BytesIO(png)).convert("RGB")
    pad = 40
    canvas = Image.new("RGB", (w + 2 * pad, h + 2 * pad), (246, 243, 236))
    canvas.paste(im, (pad, pad))
    d = ImageDraw.Draw(canvas)
    f = ImageFont.truetype(SANS_B, 22)
    for (x, y), label in marks:
        cx, cy = pad + x * px_per_mm, pad + y * px_per_mm
        d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], outline=(240, 95, 90), width=5)
        d.text((cx + 30, cy - 34), label, fill=(200, 40, 40), font=f)
    return canvas


def before_after():
    before = (EX / "messy-panel.svg").read_text()
    rep = check_file(EX / "messy-panel.svg")
    marks, seen = [], set()
    names = {"closed-paths": "open path", "no-duplicates": "double line", "tiny-strays": "stray node",
             "tiny-segments": "zero-length segment"}
    for c in rep["checks"]:
        if c["status"] in ("fail", "warn") and c["id"] in names:
            for it in c.get("items", [])[:2]:
                at = it.get("at")
                if at and tuple(at) not in seen and it.get("gap_mm", 0) < 50:
                    seen.add(tuple(at))
                    marks.append((at, names[c["id"]]))
    with tempfile.TemporaryDirectory() as td:
        out = pathlib.Path(td) / "fixed.svg"
        subprocess.run([sys.executable, "-m", "kerfkit.cli", "fix", str(EX / "messy-panel.svg"), "-o", str(out)],
                       check=True, capture_output=True, env={"PYTHONPATH": str(ROOT / "src")})
        after = out.read_text()
    (EX / "messy-panel.fixed.svg").write_text(after)
    a = render(before, marks=marks)
    b = render(after)
    a.save(OUT / "before.png")
    b.save(OUT / "after.png")
    return a, b


def run(cmd):
    p = subprocess.run([sys.executable, "-m", "kerfkit.cli", *cmd], capture_output=True, text=True, cwd=ROOT,
                       env={"PYTHONPATH": str(ROOT / "src"), "COLUMNS": "120"})
    return p.stdout.rstrip("\n").splitlines()


def term_frame(lines, title="kerfkit", size=(1480, 720)):
    im = Image.new("RGB", size, BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, size[0], 34], fill=(36, 39, 46))
    for i, c in enumerate([(240, 95, 90), (230, 190, 80), (110, 200, 120)]):
        d.ellipse([14 + i * 22, 11, 26 + i * 22, 23], fill=c)
    tf = ImageFont.truetype(SANS, 15)
    d.text((size[0] / 2 - 30, 9), title, fill=DIM, font=tf)
    f = ImageFont.truetype(MONO, 17)
    fb = ImageFont.truetype(MONO_B, 17)
    y = 48
    for ln in lines[-31:]:
        x = 18
        if ln.startswith("$ "):
            d.text((x, y), "$ ", fill=(110, 200, 120), font=fb)
            d.text((x + 22, y), ln[2:], fill=FG, font=fb)
        else:
            m = re.match(r"^(\s+)(ok  |WARN|FAIL|skip|fixed)(\s.*)$", ln)
            if m:
                d.text((x, y), m.group(1), fill=FG, font=f)
                x2 = x + f.getlength(m.group(1))
                d.text((x2, y), m.group(2), fill=COL[m.group(2).strip()], font=fb)
                d.text((x2 + f.getlength(m.group(2)), y), m.group(3)[:128], fill=FG, font=f)
            elif ln.startswith(("PASS", "FAIL")):
                d.text((x, y), ln[:134], fill=COL[ln[:4]], font=fb)
            else:
                d.text((x, y), ln[:136], fill=DIM if ln.startswith("    ") else FG, font=f)
        y += 21
    return im


def demo_gif():
    script = [
        ["check", "examples/messy-panel.svg"],
        ["fix", "examples/messy-panel.svg", "-o", "examples/messy-panel.fixed.svg"],
        ["check", "examples/messy-panel.fixed.svg"],
        ["slot", "--thickness", "3", "--kerf", "0.15", "--drawn", "3.0"],
    ]
    frames, durs = [], []
    for cmd in script:
        out = run(cmd)
        prompt = "$ kerfkit " + " ".join(cmd)
        for i in range(0, len(prompt) + 1, 4):
            frames.append(term_frame([prompt[:i]]))
            durs.append(40)
        frames.append(term_frame([prompt]))
        durs.append(400)
        step = max(1, len(out) // 6)
        for i in range(step, len(out) + step, step):
            frames.append(term_frame([prompt] + out[:i]))
            durs.append(120)
        durs[-1] = 3200
    frames[0].save(OUT / "demo.gif", save_all=True, append_images=frames[1:], duration=durs, loop=0, optimize=True)
    term_frame(["$ kerfkit check examples/messy-panel.svg"] + run(["check", "examples/messy-panel.svg"])).save(OUT / "check.png")


def social(a, b):
    W, H = 1280, 640
    im = Image.new("RGB", (W, H), (246, 243, 236))
    d = ImageDraw.Draw(im)
    d.text((60, 52), "kerfkit", fill=(30, 30, 30), font=ImageFont.truetype(SANS_B, 84))
    d.text((64, 160), "Check, fix and fit laser cutting files", fill=(60, 60, 60), font=ImageFont.truetype(SANS, 36))
    d.text((64, 210), "SVG / DXF · kerf & slots · CLI · Python · MCP · Claude plugin", fill=(110, 110, 110),
           font=ImageFont.truetype(SANS, 26))
    tw = (W - 3 * 60) // 2
    for i, (img, label, col) in enumerate(((a, "before: 4 fail", (200, 40, 40)), (b, "after kerfkit fix: pass", (40, 140, 60)))):
        t = img.copy()
        t.thumbnail((tw, 290))
        x = 60 + i * (tw + 60)
        im.paste(t, (x, 280))
        d.text((x, 280 + t.size[1] + 8), label, fill=col, font=ImageFont.truetype(SANS_B, 24))
    im.save(OUT / "social-preview.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    a, b = before_after()
    demo_gif()
    social(a, b)
    print(json.dumps(sorted(p.name for p in OUT.iterdir())))
