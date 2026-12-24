"""Mixkit helper (owner 24/12/2026: free footage we may use commercially). One clip at a time, chosen by hand: Mixkit's terms forbid mass downloads.
  python3 tools/mixkit.py find "<words>" [page]      # candidates of one search page (title, id)
  python3 tools/mixkit.py info <page-url|slug>       # REAL licence of the clip + sizes; exit 2 if it may not be used on a monetised channel
  python3 tools/mixkit.py get  <page-url|slug> <dir> # thumbnail + best file, only when the licence is the Free one
The licence is read from the download button (data-license="videoFree"). The page's JSON-LD says videoFree even on Restricted clips: never trust it.
Restricted = personal use only, explicitly not for monetised YouTube videos."""
import sys, re, os, json, html, time, subprocess
B = "https://mixkit.co"
def cu(u, *a):
    time.sleep(6.0); r = subprocess.run(["curl", "-sL", "-m", "300", *a, u], capture_output=True)      # slow on purpose: ~30 quick page views already triggered their 429
    if b"cf-mitigated" in r.stdout[:3000] or b"<title>Just a moment" in r.stdout[:3000]: sys.exit("Mixkit asks us to slow down (429). Stop, wait at least an hour, do not work around it.")
    return r
def page(s): u = s if s.startswith("http") else f"{B}/free-stock-video/{s.strip('/')}/"; return u, cu(u).stdout.decode("utf8", "ignore")
def info(s):
    u, t = page(s); lic = set(re.findall(r'data-license="(\w+)"', t)); m = re.search(r'<title>(.*?)</title>', t, re.S)
    f = sorted(set(re.findall(r'https://assets\.mixkit\.co/[^"\\ ]+?-(?:360|480|720|1080|1440|2160)\.mp4', t)), key=lambda x: int(re.search(r'-(\d+)\.mp4', x)[1]))
    dl = [html.unescape(x) for x in re.findall(r'data-download--button-modal-url-value="([^"]+)"', t)]
    return dict(page=u, title=html.unescape(m[1]).split("|")[0].strip() if m else "", license="Mixkit Stock Video Free License" if lic == {"videoFree"} else "RESTRICTED", raw=sorted(lic), files=f, modal=dl[:1])
def best(r):
    """the free download offers up to the original size; try the larger names next to the published one"""
    if not r["files"]: return None
    for q in (2160, 1440, 1080, 720):
        u = re.sub(r"-(\d+)\.mp4$", f"-{q}.mp4", r["files"][-1]); h = subprocess.run(["curl", "-sIL", "-m", "20", "-o", "/dev/null", "-w", "%{http_code} %header{content-length}", u], capture_output=True, text=True).stdout.split()
        if h and h[0] == "200": return u, int(h[1]) if len(h) > 1 else 0
if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2]
    if c == "find":
        t = cu(f"{B}/free-stock-video/{re.sub(r'[^a-z0-9]+', '-', a.lower())}/" + (f"?page={sys.argv[3]}" if len(sys.argv) > 3 else "")).stdout.decode("utf8", "ignore"); seen = []
        for s in re.findall(r'/free-stock-video/([a-z0-9-]+-\d+)/', t):
            if s not in seen: seen.append(s)
        print("\n".join(seen))
    else:
        r = info(a); r["best"] = best(r); print(json.dumps(r, indent=1)); ok = r["license"].endswith("Free License")
        if c == "get" and ok and r["best"]:
            d = sys.argv[3]; os.makedirs(d, exist_ok=True); i = re.search(r"-(\d+)/?$", r["page"].rstrip("/"))[1]; p = f"{d}/{i}.mp4"; open(p, "wb").write(cu(r["best"][0]).stdout); print("saved", p, os.path.getsize(p))
        sys.exit(0 if ok else 2)
