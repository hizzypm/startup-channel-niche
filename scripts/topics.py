"""Suggest topics from what is working now.  topics.py [--niche "extra search" ...] [--n 20]
Reads YouTube search results, Hacker News and the App Store charts. No keys needed. Prints evidence; Claude picks and pitches with references/topics.md."""
import argparse,json,subprocess,sys,time,urllib.parse as U,urllib.request as R
from concurrent.futures import ThreadPoolExecutor
a=argparse.ArgumentParser();a.add_argument('--niche',action='append',default=[]);a.add_argument('--n',type=int,default=20);a=a.parse_args()
Q=['how this app makes money founder story','solo founder startup sold for millions','why this startup failed breakdown','teenager built million dollar app','business model explained free app billions']+a.niche
def J(u):return json.load(R.urlopen(R.Request(u,headers={'User-Agent':'startup-channel-niche/1.0'}),timeout=25))
def yt(q):
    r=subprocess.run([sys.executable,'-m','yt_dlp','--flat-playlist','--no-warnings','-j',f'ytsearch25:{q}'],capture_output=True,text=True,timeout=90);return [json.loads(l) for l in r.stdout.splitlines()]
def hn():
    t=int(time.time())-120*86400;return [h for q in('acquired','bootstrapped','shut down startup','revenue') for h in J(f'https://hn.algolia.com/api/v1/search?query={U.quote(q)}&tags=story&numericFilters=points%3E150,created_at_i%3E{t}&hitsPerPage=8')['hits']]
def charts():
    return [(k,x) for k in('top-free','top-paid') for x in J(f'https://rss.marketingtools.apple.com/api/v2/us/apps/{k}/25/apps.json')['feed']['results']]
def safe(f,*x):
    try:return f(*x)
    except Exception as e:print(f'({f.__name__} unavailable: {str(e)[:90]})',file=sys.stderr);return []
with ThreadPoolExecutor(6) as x:
    y=[x.submit(safe,yt,q) for q in Q];h=x.submit(safe,hn);c=x.submit(safe,charts);V={v['id']:v for f in y for v in f.result() if 240<=(v.get('duration') or 0)<1500};h=h.result();c=c.result()
print('## YouTube, 4-25 minutes, by views')
for v in sorted(V.values(),key=lambda v:-(v.get('view_count') or 0))[:a.n]:print(f"{v.get('view_count') or 0:>11,} | {int(v['duration'])//60:>2} min | {(v.get('channel') or '')[:24]:24} | {v['title']} | youtu.be/{v['id']}")
print('\n## Hacker News, last 120 days, 150+ points')
for i in sorted({i['objectID']:i for i in h}.values(),key=lambda i:-i['points'])[:a.n]:print(f"{i['points']:>5} | {i['created_at'][:10]} | {i['title']} | {i.get('url') or ''}")
print('\n## US App Store charts')
for k in('top-free','top-paid'):print(k+':',', '.join(x['name'] for q,x in c if q==k))
