"""Real, free footage from Coverr (free for commercial use, no attribution when downloaded from the site: https://coverr.co/license).
python tools/coverr.py list <tag> [<tag>..]     real clips only: drops AI-generated, premium and sponsored (numeric ids = Shutterstock/iStock, NOT free)
python tools/coverr.py info <slug>              title, flags, preview url. Without both flags read = do not use.
python tools/coverr.py find <word> [<word>..]   slugs of the public sitemap with those words;  python tools/coverr.py get <slug> <dir>   free 1080p file, only if real and free
Tags are pages like /stock-video-footage/mother. robots.txt forbids ?q= searches: never use them. One request every 3 s."""
import sys,os,re,subprocess,json,time,html,urllib.request
def get(u):
    time.sleep(3); return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=40).read().decode("utf8","ignore")
def flags(t):   # slug -> (premium, ai), from the page's own data
    o={}
    for m in re.finditer(r'"isPremium":(true|false)[^{}]{0,120}?"isAiGenerated":(true|false),"slug":"([^"]+)"',t): o[m[3]]=(m[1]=="true",m[2]=="true")
    return o
def one(slug):   # the clip's own record
    t=get(f"https://coverr.co/videos/{slug}"); i=t.find(f'"video:{slug}":'); return json.JSONDecoder().raw_decode(t[i+len(slug)+9:])[0] if i>=0 else None
if __name__=="__main__":
    if sys.argv[1]=="find":
        S=sorted(set(re.findall(r"coverr\.co/videos/([a-z0-9-]+)<",get("https://coverr.co/sitemap/sitemap_videos.xml")))); print("\n".join(s for s in S if any(re.search(rf"(^|-){w}",s) for w in sys.argv[2:])))
    elif sys.argv[1]=="get":
        d=one(sys.argv[2])
        if not d or d["isPremium"] or d["isAiGenerated"]: sys.exit("NOT usable: premium, AI-generated or unknown")
        os.makedirs(sys.argv[3],exist_ok=True); p=f"{sys.argv[3]}/{sys.argv[2]}.mp4"; time.sleep(3); subprocess.run(["curl","-sSf","-m","300","-o",p,d["urls"]["mp4"]],check=True); print("saved",p,os.path.getsize(p),d["title"],d["duration"])
    elif sys.argv[1]=="list":
        for tag in sys.argv[2:]:
            try: t=get(f"https://coverr.co/stock-video-footage/{tag}")
            except Exception as e: print("#",tag,"no such tag",e); continue
            f=flags(t); n=0
            for s in sorted(set(re.findall(r'href="/videos/([a-z0-9-]+)"',t))):
                if s.isdigit(): continue
                k=f.get(s); n+=1
                if k and (k[0] or k[1]): continue
                print(tag,s,"real+free" if k else "flags unknown: run info")
            print("#",tag,n,"non-sponsored links")
    else:
        for s in sys.argv[2:]:
            t=get(f"https://coverr.co/videos/{s}"); ld=[json.loads(x) for x in re.findall(r'<script class="structured-data-video"[^>]*>(.*?)</script>',t,re.S)]
            print(s,"flags",flags(t).get(s),"badge AI" if re.search(r'(?i)entity-details[^<]{0,400}AI.generated',t) else "", json.dumps({k:v for d in ld for k,v in d.items() if k in("name","contentUrl","duration","uploadDate","license","width","height","thumbnailUrl")},ensure_ascii=False)[:600])
