"""Sleep clips filmed from her other side (flipped), so her face shows while she sleeps.
Falling asleep turns the camera from the idle-matching angle (135, flipped = idle's 225) to 80;
sleeping stays at 80; waking turns back. Same blink timing as render_one.py."""
import sys, math, os, io, base64
sys.path.insert(0, os.path.dirname(__file__))
from drive import *
from PIL import Image, ImageOps
R, OUT = sys.argv[1], sys.argv[2]; FPS = 30
os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(os.path.dirname(__file__), "render_one.py")).read()
ns = {}; exec(src[src.index("def blink_shape"):src.index("with sync_playwright")], ns); blink = ns["blink"]
def smooth(u): u = min(1, max(0, u)); return u*u*(3-2*u)
MATCH, FACE = 135, 80
jobs = [("SLEEP_ENTER","sleep_enter",True, lambda u: MATCH + (FACE-MATCH)*smooth((u-0.45)/0.5)),
        ("SLEEP_LOOP","sleep_loop",False, lambda u: FACE),
        ("WAKE","wake",True, lambda u: FACE + (MATCH-FACE)*smooth(u/0.4))]
with sync_playwright() as p:
    b, pg = open_page(p, 1200, 780)
    for name, tag, oneshot, az in jobs:
        d = pg.evaluate(f'clipDur("{name}")'); k = round(d*FPS)
        times = [i*d/k for i in range(k)] + ([d] if oneshot else [])
        for i, t in enumerate(times):
            pg.evaluate(f"setCam({math.radians(az(t/d))},{math.radians(12)},0.9,0,0.06,0.07,28)")
            im = Image.open(io.BytesIO(base64.b64decode(pg.evaluate(f'pose("{name}",{t},{blink(name,t,d):.4f})').split(",",1)[1])))
            ImageOps.mirror(im).save(f"{OUT}/{tag}_{i:03d}.png")
        print(name, len(times), "frames")
    b.close()
