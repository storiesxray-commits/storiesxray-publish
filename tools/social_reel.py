"""Instagram Reel version of a finished video (owner 24/12/2026: every video also goes to Instagram @storiesxrayok).
Works only from publish/<id>/ (video.mp4 + thumb.jpg), so it needs no out/ folder.
- cover_social.jpg: thumb.jpg moved down (default 100 px) so the title stays inside the 3:4 crop of the IG profile grid (rows 240..1680).
  Tune with "social_cover_shift" in publish/<id>/metadata.json. LOOK at the file before pushing.
- video_social.mp4: that cover as frame 0 (33 ms) + the video, 30 fps, <= 4.8 Mbps, AAC 128k 48 kHz, faststart, no edit list
  (Instagram API limits: 5 Mbps, 128 kbps). XR-03 posts it with thumb_offset 0.
Usage: python tools/social_reel.py <video-id>"""
import sys, os, subprocess, json
import cv2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = f"{ROOT}/publish/{sys.argv[1]}"
src, cover, dst = f"{P}/video.mp4", f"{P}/cover_social.jpg", f"{P}/video_social.mp4"
s = int(json.load(open(f"{P}/metadata.json")).get("social_cover_shift", 100))
im = cv2.resize(cv2.imread(f"{P}/thumb.jpg"), (1080, 1920), interpolation=cv2.INTER_AREA)
if s > 0:   # "social_cover_fill": "edge" stretches the first row instead of mirroring what hangs at the top
    fill = json.load(open(f"{P}/metadata.json")).get("social_cover_fill")
    im = cv2.copyMakeBorder(im, s, 0, 0, 0, cv2.BORDER_REPLICATE if fill == "edge" else cv2.BORDER_REFLECT_101)[:1920]
cv2.imwrite(cover, im, [cv2.IMWRITE_JPEG_QUALITY, 93])
def probe(f, what, sel="v"):
    return subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", sel, "-show_entries", what, "-of", "csv=p=0", f]).decode().strip().strip(",")
fc = ("[0:v]scale=1080:1920,format=yuv420p,setsar=1,fps=30,trim=end_frame=1,setpts=PTS-STARTPTS[c];"
      "[1:v]fps=30,scale=1080:1920,format=yuv420p,setsar=1,setpts=PTS-STARTPTS[m];[c][m]concat=n=2:v=1:a=0[v];[1:a]adelay=33|33[a]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-t", "1", "-i", cover, "-i", src, "-filter_complex", fc,
    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "4700k", "-bufsize", "4700k",
    "-r", "30", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-movflags", "+faststart", "-use_editlist", "0", dst], check=True)
a, b = float(probe(src, "format=duration")), float(probe(dst, "format=duration"))
vbr = int(probe(dst, "stream=bit_rate"))
if abs(b - a) > 0.15: sys.exit(f"social video lasts {b:.2f}s, source {a:.2f}s")
if vbr > 5_000_000: sys.exit(f"social video bitrate {vbr} > 5 Mbps")
print(f"OK {dst} {b:.2f}s {vbr/1e6:.2f} Mbps {os.path.getsize(dst)/1e6:.0f} MB; cover = frame 0")
