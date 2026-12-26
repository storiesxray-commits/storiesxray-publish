"""sprites -> assets: trim, X-ray twin of every sprite (mint rim from the real normals), extra pictures"""
import cv2, numpy as np, json, os, sys, glob
S = "/home/claude/spr"; O = sys.argv[1]; os.makedirs(O, exist_ok=True); J = json.load(open(f"{S}/sprites.json")); PI = dict(pizza2=38, pizza=38, board=38, bacon1=38, pepper=50, top=89.9, phone=62, handset=22)
out = {}
G_ = np.linspace(0, 6, 60001); TV = np.clip(G_*(2.51*G_+.03)/(G_*(2.43*G_+.59)+.14), 0, 1)**(1/2.2); BG = np.array([.37, .35, .34], np.float32)   # BGR of the constant environment
def cut(a, n, name):
    """alpha from the real normals (the film counts the environment as a hit), environment light taken back out of the edge pixels"""
    k = np.linalg.norm(np.load(f"{S}/{n}_n.npy").astype(np.float32), axis=-1); sol = (k > .45).astype(np.uint8); core = cv2.erode(sol, np.ones((5, 5))); al = np.where(core > 0, 1, np.clip(k*1.04, 0, 1)); al[al < .02] = 0
    L = np.interp(a[..., :3].astype(np.float32)/255, TV[:40000], G_[:40000]); f = np.clip((L-BG*(1-al[..., None]))/np.maximum(al, .08)[..., None], 0, 6); c = np.interp(f, G_, TV)
    return np.dstack([c*255, al*255]).astype(np.uint8)
for n, m in J.items():
    a = cv2.imread(f"{S}/{n}.png", -1)
    if n == "top": cv2.imwrite(f"{O}/top.jpg", cv2.resize(a[..., :3], (1080, 1920)), [1, 94]); continue
    a = cut(a, n, n)
    if n == "pepper":   # the rim lamp peeks into this steeper view
        nl, lb, st_, _ = cv2.connectedComponentsWithStats((a[..., 3] > 8).astype(np.uint8)); a[..., 3][lb != 1+np.argmax(st_[1:, 4])] = 0
    ys, xs = np.where(a[..., 3] > 3); x0, x1, y0, y1 = max(0, xs.min()-3), xs.max()+4, max(0, ys.min()-3), ys.max()+4; c = a[y0:y1, x0:x1]; cv2.imwrite(f"{O}/{n}.png", c)
    out[n] = dict(w=int(c.shape[1]), h=int(c.shape[0]), ox=float(m["w"]/2-x0), oy=float(m["oy"]-y0), px=m["px"])
    if n in ("counter", "board"): continue
    p = np.radians(PI.get(n, 13)); N = np.load(f"{S}/{n}_n.npy").astype(np.float32)[y0:y1, x0:x1]; al = c[..., 3].astype(np.float32)/255; N = cv2.GaussianBlur(N, (0, 0), 1.1); nd = np.abs(N @ np.array([0, np.sin(p), np.cos(p)], np.float32))/(np.linalg.norm(N, axis=-1)+1e-4)
    g = cv2.cvtColor(c[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32)/255; det = np.clip(np.abs(g-cv2.GaussianBlur(g, (0, 0), 5))*3.2, 0, .6); e = cv2.morphologyEx((al > .5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((5, 5))).astype(np.float32); e = cv2.GaussianBlur(e, (0, 0), 1.6)
    I = np.clip(.10+.62*(1-np.clip(nd, 0, 1))**1.7+det+.9*e, 0, 1.15)*np.maximum(al, np.clip(e, 0, 1)); mint = np.array([219, 232, 134], np.float32); white = np.array([255, 255, 240], np.float32); k = np.clip((I-.75)/.4, 0, 1)[..., None]
    x = np.dstack([mint*(1-k)+white*k, np.clip(I, 0, 1)*255]); cv2.imwrite(f"{O}/{n}_x.png", x.astype(np.uint8))
json.dump(out, open(f"{O}/spr.json", "w")); open(f"{O}/spr.js", "w").write("window.SPR="+json.dumps(out)+";"); print(len(out))
