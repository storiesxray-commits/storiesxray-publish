"""Handoff: the single step added at the end of the pipeline (after build.py).
Writes publish/<id>/xr_payload.json = everything Make's XR-01 needs that can be measured here:
SHA-256, size, duration, resolution, codecs, fps, bitrate and the editorial fields from meta.json.
Owner rule (15/11/2026): no prior approval. It sets metadata status to `ready` unless it is `hold`,
and to `hold` if any check fails, so a broken package is never published.
Usage: python tools/handoff.py <video-id>"""
import glob, hashlib, json, os, random, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = sys.argv[1]; P = f"{ROOT}/publish/{VID}"; mp4 = f"{P}/video.mp4"
meta = json.load(open(f"{P}/metadata.json"))
h = hashlib.sha256(); f = open(mp4, "rb")
for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
pr = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", mp4]))
v = next(s for s in pr["streams"] if s["codec_type"] == "video"); a = next((s for s in pr["streams"] if s["codec_type"] == "audio"), {})
num, den = map(int, v["avg_frame_rate"].split("/")); fps = round(num / den, 3)
with open(mp4, "rb") as fh: head = fh.read(4096)
faststart = head.find(b"moov") != -1 and (head.find(b"mdat") == -1 or head.find(b"moov") < head.find(b"mdat"))
num_id = VID.split("-")[0].replace("xr", "")
errs = []
vbr = int(v.get("bit_rate") or 0)
if v["codec_name"] != "h264": errs.append("video_codec_not_h264")
if a.get("codec_name") != "aac": errs.append("audio_missing_or_not_aac")
if (int(v["width"]), int(v["height"])) != (1080, 1920): errs.append("not_1080x1920")
import re as _re; _n = _re.match(r"xr(\d+)", VID)
_q2 = bool(_n) and int(_n.group(1)) >= 53   # QUALITY 2.0 (owner 14/12/2026)
if vbr > (13_500_000 if _q2 else 5_000_000): errs.append("video_bitrate_over_limit")
if not faststart: errs.append("moov_not_at_start")
if float(pr["format"]["duration"]) > 125: errs.append("duration_over_125s")      # owner 24/12/2026: up to 2 minutes
thumb = f"{P}/thumb.jpg"
if not os.path.exists(thumb): errs.append("thumbnail_missing")
else:
    from PIL import Image
    tw, tht = Image.open(thumb).size
    if (tw, tht) != (1080, 1920): errs.append("thumbnail_not_1080x1920")
    if os.path.getsize(thumb) >= 2_000_000: errs.append("thumbnail_over_2mb")
    th = meta.get("thumbnail") or {}
    if not th: errs.append("thumbnail_not_custom")
    # hyper-viral thumbnail gate (QUALITY.md §5b): subject protected, 3 hooks, >= 3 variants compared,
    # and the published file must be exactly the one tools/thumbnail.py checked (thumb_report.json).
    if th and not th.get("protect"): errs.append("thumbnail_no_protect_box")
    if th and th.get("badge") is not False and not th.get("badge"): errs.append("thumbnail_no_badge")
    if th and len(th.get("variants") or []) < 3: errs.append("thumbnail_fewer_than_3_variants")
    rep = f"{ROOT}/out/{VID}/thumb_report.json"
    if not os.path.exists(rep): errs.append("thumbnail_report_missing_run_thumbnail_py")
    else:
        tsha = hashlib.sha256(open(thumb, "rb").read()).hexdigest()
        if json.load(open(rep)).get("sha256") != tsha: errs.append("thumbnail_not_the_checked_one")
    # Owner 21/11/2026: YouTube only (Facebook and Instagram dropped) -> no video_social.mp4 / cover_social.jpg required.
# Owner rule 20/11/2026 (+22/11/2026): only the "cartoon" engine or, since 22/11, the "hyperframes" engine (half and half),
# and nothing goes out without the full audit (voice, picture, text) of tools/qa.py, including the visual sign-off, for this exact file.
if meta.get("render_style") not in ("cartoon", "hyperframes"): errs.append("render_style_not_cartoon_or_hyperframes")
qrep = f"{ROOT}/out/{VID}/qa_report.json"
if not os.path.exists(qrep): errs.append("qa_report_missing_run_tools_qa_py")
else:
    q = json.load(open(qrep))
    if q.get("sha256") != h.hexdigest(): errs.append("qa_report_is_for_another_file")
    elif not q.get("pass"): errs.append("qa_failed:" + ",".join(q.get("errors") or ["visual_signoff_pending"])[:200])
# Owner 28/11/2026: THE MIRROR is declared fiction -> no sources; YouTube only -> no Instagram caption.
_mirror = meta.get("series") == "THE MIRROR" and meta.get("fiction") is True
for k in ("title", "description", "series") + (() if _mirror else ("caption_instagram", "sources")):
    if not meta.get(k): errs.append(f"{k}_missing")
for s in meta.get("sources", []):
    if not str(s.get("url", "")).startswith("https://"): errs.append("source_url_not_https")
    elif s["url"] not in meta.get("description", ""): errs.append("source_url_not_in_description")
if "<" in meta.get("title", "") or ">" in meta.get("title", "") or len(meta.get("title", "")) > 100: errs.append("title_invalid")
# YPP shield (owner 23/11/2026, topics/BLINDAJE_YPP.md): the "canal humano" audit is mandatory, not a reminder.
# Exit code 2 = at least one ROJO (no own angle, <2 sources, no promise_check, advice on a sensitive topic, near-identical thumbnail...).
_ah = subprocess.run([sys.executable, f"{ROOT}/tools/audit_human.py", "--id", VID], capture_output=True, text=True)
if _ah.returncode == 2: errs.append("audit_human_rojo_see_out_human_audit_md")
elif _ah.returncode != 0: errs.append("audit_human_crashed")
# Search positioning gate (owner request 18/11/2026, SEO.md): keyword, long-tail tags, alt titles, playlist, questions
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo as _seo
errs += _seo.check(meta)
if meta.get("status") != "hold":
    meta["status"] = "hold" if errs else "ready"
    if errs: meta["hold_reason"] = "handoff checks failed: " + ", ".join(errs)
    json.dump(meta, open(f"{P}/metadata.json", "w"), indent=2, ensure_ascii=False)
# Publish time (America/New_York): a different time every day, inside the windows where the
# highest-paying English-speaking audiences are on Shorts: US midday (= UK evening), US evening
# (= Australia/NZ next morning) and US late evening (= US West Coast evening, Australia midday).
WINDOWS = [((11, 40), (14, 20), 0.30), ((16, 10), (20, 50), 0.50), ((21, 0), (22, 40), 0.20)]
def _mins(t): return int(t[:2]) * 60 + int(t[3:])
def pick_time(avoid):
    rng = random.SystemRandom()
    for _ in range(200):
        (a, b, _w), = rng.choices(WINDOWS, weights=[w[2] for w in WINDOWS])
        m = rng.randint(a[0] * 60 + a[1], b[0] * 60 + b[1])
        # Owner rule (4/12/2026, 2 Shorts/day): >= 3 h from the previous video (the other one that day),
        # >= 45 min from the two before it, never on :00/:15/:30/:45.
        if m % 15 == 0 or any(abs(m - _mins(t)) < (180 if i == len(avoid) - 1 else 45) for i, t in enumerate(avoid)):
            continue
        return f"{m // 60:02d}:{m % 60:02d}"
    return "17:47"
recent = []
for f in sorted(glob.glob(f"{ROOT}/publish/*/xr_payload.json")):
    if f"/{VID}/" in f: continue
    t = json.load(open(f)).get("publish_time_local")
    if t: recent.append(t)
publish_time = meta.get("publish_time_local") if len(str(meta.get("publish_time_local", ""))) == 5 else pick_time(recent[-3:])
if meta.get("publish_time_local") != publish_time:
    meta["publish_time_local"] = publish_time
    json.dump(meta, open(f"{P}/metadata.json", "w"), indent=2, ensure_ascii=False)
# Owner rule (21/11/2026): from now on ONLY YouTube (Facebook and Instagram dropped; XR-03 stays off, fb/ig paused).
if meta.get("platforms") != ["youtube"]:
    meta["platforms"] = ["youtube"]
    json.dump(meta, open(f"{P}/metadata.json", "w"), indent=2, ensure_ascii=False)
# Owner 24/12/2026: Instagram text is its own piece (interactive, never the YouTube text, never the same opening or shape).
if not _mirror and int(num_id) >= 65:
    _cap = (meta.get("caption_instagram") or "").strip()
    _prev = []
    for _f in sorted(glob.glob(f"{ROOT}/publish/xr*/metadata.json"))[-8:]:
        if os.path.dirname(_f) != P: _prev.append((json.load(open(_f)).get("caption_instagram") or "").strip())
    _open = lambda c: " ".join(_re.findall(r"[a-z0-9']+", c.lower())[:2])
    if len(_cap) < 120 or "?" not in _cap: errs.append("instagram_caption_not_interactive")
    if _cap and _open(_cap) in [_open(c) for c in _prev if c]: errs.append("instagram_caption_same_opening_as_recent")
    if _cap.split("\n")[0] and _cap.split("\n")[0] in meta.get("description", ""): errs.append("instagram_caption_copies_youtube")
    if not 2 <= _cap.count("#") <= 5: errs.append("instagram_hashtags_2_to_5")
payload = {
    "content_id": f"xr-{num_id}", "repo_id": VID, "sha256": h.hexdigest(),
    "file_size_bytes": os.path.getsize(mp4), "duration_seconds": round(float(pr["format"]["duration"]), 3),
    "width": int(v["width"]), "height": int(v["height"]), "video_codec": v["codec_name"], "audio_codec": a.get("codec_name", ""),
    "fps": fps, "video_bit_rate": vbr, "faststart": faststart,
    "title_youtube": meta["title"], "description_youtube": meta["description"], "caption_instagram": meta.get("caption_instagram", ""),
    "tags": meta.get("tags", []), "series": meta.get("series", ""), "sources": meta.get("sources", []),
    "made_for_kids": bool(meta.get("made_for_kids", False)), "contains_synthetic_media": bool(meta.get("altered_or_synthetic_realistic", False)),
    "publishing_targets": meta["platforms"], "publish_time_local": publish_time, "checks_failed": errs,
}
json.dump(payload, open(f"{P}/xr_payload.json", "w"), indent=2, ensure_ascii=False)
# Owner 24/12/2026: every video also goes to Instagram @storiesxrayok (XR-03 posts publish/<id>/video_social.mp4). Never blocks YouTube.
if not errs and not _mirror:
    import subprocess
    if subprocess.run([sys.executable, f"{ROOT}/tools/social_reel.py", VID]).returncode:
        print("WARNING: Instagram version failed -> fix it and run: python tools/social_reel.py " + VID)
    else: print("LOOK at", f"{P}/cover_social.jpg", "(title inside rows 240..1680; tune with social_cover_shift) and commit video_social.mp4")
print(("OK" if not errs else "PROBLEMS: " + ", ".join(errs)), f"{P}/xr_payload.json", payload["sha256"][:16])
sys.exit(1 if errs else 0)
