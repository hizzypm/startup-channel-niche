"""Find and download real footage, photos and app icons, with the credit logged.
  source.py search "office at night" [--type video|photo] [--n 8]
  source.py apps "duolingo"                         app icon + store screenshots
  source.py get <episode> <url> --as name.mp4 --credit "Author" --license "CC BY 4.0" --page <url> [--start 30 --len 12]
  source.py youtube <episode> <url> --as name.mp4 --start 62 --len 6 --why "..."   short credited excerpt; see references/sourcing.md
Pexels and Pixabay are used when PEXELS_API_KEY / PIXABAY_API_KEY are set (both free)."""
import argparse,json,os,pathlib,re,subprocess,sys,time,urllib.error,urllib.parse as U,urllib.request as R
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'startup-channel-niche/1.0 (video research tool)'}
def fetch(u,h={},timeout=60):
    """Open a link; when a site says 'too many requests', wait as long as it asks, then try again."""
    n=U.urlsplit(u).netloc
    for i in range(3):
        try:return R.urlopen(R.Request(u,headers={**UA,**h}),timeout=timeout)
        except urllib.error.HTTPError as e:
            if e.code!=429:raise
            w=e.headers.get('Retry-After','');w=int(w) if w.isdigit() else 4*3**i
            if w>30 or i==2:raise RuntimeError(f'{n} is rate limiting us. Try again in about {max(1,w//60)} min, one download at a time, or use another source')
            print(f'({n} asked us to slow down, waiting {w}s)',file=sys.stderr);time.sleep(w+1)
def J(u,h={}):return json.load(fetch(u,h,25))
q=lambda s:U.quote(s)
strip=lambda s:re.sub('<[^>]+>','',s or '').strip()[:80]
def pexels(s,t,n):
    k=os.environ.get('PEXELS_API_KEY')
    if not k:return []
    if t=='video':
        o=[]
        for v in J(f'https://api.pexels.com/videos/search?query={q(s)}&per_page={n}&orientation=landscape',{'Authorization':k})['videos']:
            f=max((f for f in v['video_files'] if (f['width'] or 0)<=1920),key=lambda f:f['width'] or 0);o.append(('Pexels',f"{v['duration']}s {f['width']}x{f['height']}",f['link'],v['user']['name'],'Pexels License',v['url']))
        return o
    return [('Pexels',p['alt'][:60],p['src']['large2x'],p['photographer'],'Pexels License',p['url']) for p in J(f'https://api.pexels.com/v1/search?query={q(s)}&per_page={n}',{'Authorization':k})['photos']]
def pixabay(s,t,n):
    k=os.environ.get('PIXABAY_API_KEY')
    if not k:return []
    n=max(3,n);d=J(f"https://pixabay.com/api/{'videos/' if t=='video' else ''}?key={k}&q={q(s)}&per_page={n}")['hits']
    return [('Pixabay',h['tags'][:60],h['videos']['large']['url'] or h['videos']['medium']['url'],h['user'],'Pixabay License',h['pageURL']) if t=='video' else ('Pixabay',h['tags'][:60],h['largeImageURL'],h['user'],'Pixabay License',h['pageURL']) for h in d]
def commons(s,t,n):
    d={}
    for x in (s,' '.join(s.split()[:2]),s.split()[0]):   # Commons needs every word to match, so widen until something is found
        d=J(f"https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit={n}&gsrsearch={q(x+(' filetype:video' if t=='video' else ' filetype:bitmap'))}&prop=imageinfo&iiprop=url|extmetadata|size&iiurlwidth=1920").get('query',{}).get('pages',{})
        if len(d)>=3:break
    o=[]
    for p in d.values():
        i=p['imageinfo'][0];m=i['extmetadata'];o.append(('Commons',f"{p['title'][5:65]} {i.get('width')}x{i.get('height')} {str(round(i['duration']))+'s' if i.get('duration') else ''}",i['url'] if t=='video' else i.get('thumburl') or i['url'],strip(m.get('Artist',{}).get('value')),m.get('LicenseShortName',{}).get('value','?'),i['descriptionurl']))
    return o
def archive(s,t,n):
    if t!='video':return []
    w=' AND '.join(f'title:{x}' for x in re.findall(r'\w+',s)[:2]);D=J(f"https://archive.org/advancedsearch.php?q={q(w+' AND mediatype:movies AND licenseurl:* AND NOT licenseurl:*nc* AND NOT licenseurl:*nd*')}&fl[]=identifier&fl[]=title&fl[]=creator&fl[]=licenseurl&rows={min(n,5)}&output=json")['response']['docs'];o=[]
    for x in D:
        f=[f for f in J(f"https://archive.org/metadata/{x['identifier']}/files").get('result',[]) if f['name'].lower().endswith('.mp4')]
        if f:f=min(f,key=lambda f:int(f.get('size',1e12)));o.append(('Archive',f"{str(x['title'])[:60]} {int(f.get('size',0))//10**6}MB",f"https://archive.org/download/{x['identifier']}/{q(f['name'])}",str(x.get('creator','?'))[:50],x['licenseurl'],f"https://archive.org/details/{x['identifier']}"))
    return o
def openverse(s,t,n):
    if t=='video':return []
    return [('Openverse',(x['title'] or '')[:60],x['url'],x.get('creator') or '?',('' if x['license'] in('cc0','pdm') else 'CC ')+f"{x['license'].upper()} {x.get('license_version') or ''}".strip(),x['foreign_landing_url']) for x in J(f'https://api.openverse.org/v1/images/?q={q(s)}&page_size={n}&license_type=commercial,modification')['results']]
def log(ep,e):
    f=ep/'credits.json';c=json.loads(f.read_text()) if f.exists() else [];c=[x for x in c if x['file']!=e['file']]+[e];f.write_text(json.dumps(c,indent=1,ensure_ascii=False))
a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);s=a.add_subparsers(dest='c',required=True)
p=s.add_parser('search');p.add_argument('q');p.add_argument('--type',default='video',choices=['video','photo']);p.add_argument('--n',type=int,default=8)
p=s.add_parser('apps');p.add_argument('q')
for c in('get','youtube'):
    p=s.add_parser(c);p.add_argument('ep');p.add_argument('url');p.add_argument('--as',dest='name',required=True)
    if c=='get':p.add_argument('--credit',required=True);p.add_argument('--license',required=True);p.add_argument('--page',default='');p.add_argument('--start',type=float);p.add_argument('--len',type=float,default=12)
    else:p.add_argument('--start',type=float,default=0);p.add_argument('--len',type=float,default=6);p.add_argument('--why',required=True)
a=a.parse_args()
if a.c=='search':
    def run(f):
        try:return f(a.q,a.type,a.n)
        except Exception as e:print(f'({f.__name__} unavailable: {e})',file=sys.stderr);return []
    with ThreadPoolExecutor() as x:res=[r for l in x.map(run,[pexels,pixabay,commons,archive,openverse]) for r in l]
    for r in res:print(f'[{r[0]}] {r[1]}\n   file: {r[2]}\n   by {r[3]} | {r[4]} | {r[5]}')
    print(len(res),'results')
elif a.c=='apps':
    for x in J(f'https://itunes.apple.com/search?term={q(a.q)}&entity=software&limit=5')['results']:print(f"{x['trackName']} by {x['sellerName']} | {x.get('formattedPrice')} | {x.get('userRatingCount',0):,} ratings | since {x['releaseDate'][:10]}\n   icon: {x['artworkUrl512']}\n   screens: {' '.join(x.get('screenshotUrls',[])[:3])}\n   page: {x['trackViewUrl']}")
else:
  try:
    ep=pathlib.Path(a.ep).resolve();o=(ep/'assets'/a.name).resolve()
    if ep/'assets' not in o.parents:raise SystemExit('--as must stay inside assets/')
    o.parent.mkdir(parents=True,exist_ok=True);rel=str(o.relative_to(ep))
    if a.c=='get':
        if not a.url.startswith('https://'):raise SystemExit('https links only')
        if re.search(r'\bNC\b|\bND\b',a.license):print('WARN non-commercial / no-derivatives licence: not for a monetised video')
        if a.start is not None:   # keep only the part needed. Whole file first when it is small enough: several archives break remote seeking
            import tempfile,shutil
            with tempfile.TemporaryDirectory() as td:
                src=a.url;r=fetch(a.url);z=int(r.headers.get('Content-Length') or 0)
                if 0<z<400e6:
                    src=td+'/src'
                    with open(src,'wb') as f:shutil.copyfileobj(r,f,1<<20)
                r.close();subprocess.run(['ffmpeg','-v','error','-y',*(['-user_agent',UA['User-Agent']] if src==a.url else []),'-ss',str(a.start),'-i',src,'-t',str(a.len),'-vf',"scale='min(1920,iw)':-2",'-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac',str(o)])
            if not o.exists():o.touch()
        else:o.write_bytes(fetch(a.url,timeout=180).read())
        E={'file':rel,'credit':a.credit,'license':a.license,'page':a.page or a.url}
    else:
        if a.len>10:raise SystemExit('Keep borrowed excerpts to 10 seconds or less')
        i=json.loads(subprocess.run([sys.executable,'-m','yt_dlp','-J','--no-warnings',a.url],capture_output=True,text=True,check=True).stdout)
        subprocess.run([sys.executable,'-m','yt_dlp','-q','--no-warnings','-f','bv*[height<=1080]+ba/b[height<=1080]','--download-sections',f'*{a.start}-{a.start+a.len}','--force-keyframes-at-cuts','--merge-output-format','mp4','--force-overwrites','-o',str(o),a.url],check=True);E={'file':rel,'credit':i.get('channel'),'license':'excerpt, not licensed: '+a.why,'page':i['webpage_url'],'start':a.start}
    r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height:format=duration','-of','json',str(o)],capture_output=True,text=True);d=json.loads(r.stdout or '{}');v=(d.get('streams') or [{}])[0]
    if not v.get('width') and o.suffix!='.svg':o.unlink();raise SystemExit(f'{rel}: nothing usable came down, so it was not kept or credited. Try another --start or another source.')
    log(ep,E);print(rel,f"{v.get('width')}x{v.get('height')}",(d.get('format',{}).get('duration','') or '')[:6],f'{o.stat().st_size//1024} KB')
    if o.suffix=='.mp4' and v['width']<1000:print('WARN low resolution: use it only small, inside a phone or a clip box, never full screen')
  except (RuntimeError,urllib.error.URLError) as e:raise SystemExit(str(e))
