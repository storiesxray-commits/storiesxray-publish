"""Three 16:9 thumbnails drawn with the video's own scenes (1920x1080 JPEG < 2 MB)."""
import base64, os, film
from playwright.sync_api import sync_playwright
D = os.path.join(film.HERE if hasattr(film, "HERE") else os.path.dirname(os.path.abspath(__file__)), "thumbs"); os.makedirs(D, exist_ok=True)
JS = """(v) => { const g = document.getElementById('c').getContext('2d'); const T = (at) => K.T(4, 22) + at, one = () => 1; const keep = [K.shots, K.eyes, K.over]; K.over = null;
 const go = (t, set, c, p, eyes) => { K.shots = [{ t0: t - 2, t1: t + 2, set, c0: c, c1: c, p: { hand: 0, ...p } }]; K.eyes = eyes; K.draw(g, t); g.setTransform(K.base); };
 const big = (s, x, y, z, col, rot = -0.035, al = 'center') => { g.save(); g.translate(x, y); g.rotate(rot); g.font = z + 'px AN'; g.textAlign = al; g.lineJoin = 'round'; g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 30; g.shadowOffsetY = 12; g.strokeStyle = '#080506'; g.lineWidth = z * 0.09; g.strokeText(s, 0, 0); g.shadowColor = 'transparent'; g.fillStyle = col; g.fillText(s, 0, 0); g.restore(); };
 if (v === 'A') { const t = K.T(5, 28) + 3; go(t, 'lava', [1.3, 1130, 480], { sun: () => 0.3 }, [{ t: t + 0.128, hold: 1, close: 0.26, open: 1 }]); big("DON'T", 520, 560, 270, '#ffffff'); big('BLINK', 540, 850, 310, '#86E8DB'); }
 if (v === 'B') { const t = K.T(3, 9) + 1.6; go(t, 'split', [1, 960, 540], {}, []); big('SAME', 420, 300, 250, '#ffffff'); big('TIME', 1530, 300, 250, '#86E8DB'); }
 if (v === 'C') { const t = K.Wd(3, 18, 31) + 1; go(t, 'sloth', [1.5, 1060, 380], { up: one, sx: 1080, ss: 1.3 }, []); big('SHE HAD', 470, 640, 200, '#ffffff'); big('NO IDEA', 490, 860, 220, '#86E8DB'); }
 [K.shots, K.eyes, K.over] = keep; return document.getElementById('c').toDataURL('image/jpeg', 0.9).slice(23); }"""
with sync_playwright() as p:
    b, pg = film.page(p, 1920)
    for v in "ABC": open(f"{D}/thumb_{v}.jpg", "wb").write(base64.b64decode(pg.evaluate(JS, v)))
    b.close()
from PIL import Image
S = Image.new("RGB", (1500, 1000), "#111")
for i, v in enumerate("ABC"): im = Image.open(f"{D}/thumb_{v}.jpg"); S.paste(im.resize((740, 416)), (5 + (i % 2) * 750, 5 + (i // 2) * 425)); S.paste(im.resize((168, 94)), (760 + i * 180, 460))
S.save("/tmp/th.jpg", quality=88)
