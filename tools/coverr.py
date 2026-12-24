"""Real, free footage from Coverr (free for commercial use, no attribution when downloaded from the site: https://coverr.co/license).
python tools/coverr.py list <tag> [<tag>..]     real clips only: drops AI-generated, premium and sponsored (numeric ids = Shutterstock/iStock, NOT free)
python tools/coverr.py info <slug>              title, flags, preview url. Without both flags read = do not use.
Tags are pages like /stock-video-footage/mother. robots.txt forbids ?q= searches: never use them. One request every 3 s."""
import sys,re,json,time,html,urllib.request
def get(u):
    time.sleep(3); return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=40).read().decode("utf8","ignore")
def flags(t):   # slug -> (premium, ai), from the page's own data
    o={}
    for m in re.finditer(r'"isPremium":(true|false)[^{}]{0,120}?"isAiGenerated":(true|false),"slug":"([^"]+)"',t): o[m[3]]=(m[1]=="true",m[2]=="true")
    return o
if __name__=="__main__":
    if sys.argv[1]=="list":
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
