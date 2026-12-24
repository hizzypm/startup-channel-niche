"""Voice the script and find the time of every word.  voice.py <episode>
script.json voice.provider: edge (free) | elevenlabs (ELEVENLABS_API_KEY) | openai (OPENAI_API_KEY) | file (assets/voice/<id>.wav|mp3, or one voice.file)
Writes build/voice.wav and build/words.json. Unchanged lines are reused."""
import sys,json,pathlib,hashlib,subprocess,os,re,difflib,asyncio,base64,urllib.request
import numpy as np, soundfile as sf
ep=pathlib.Path(sys.argv[1]).resolve();S=json.loads((ep/'script.json').read_text());V=S.get('voice',{});prov=V.get('provider','edge');rate=float(V.get('rate',1.05))
B=ep/'build';C=B/'tts';C.mkdir(parents=True,exist_ok=True);SR=48000
norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
def wav(src,dst):subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-ac','1','-ar',str(SR),str(dst)],check=True)
def post(url,h,body):
    r=urllib.request.Request(url,json.dumps(body).encode(),{'Content-Type':'application/json',**h})
    try:return urllib.request.urlopen(r,timeout=120).read()
    except urllib.error.HTTPError as e:raise SystemExit(f'{prov} said {e.code}: {e.read()[:300]}')
def key(n):
    if not os.environ.get(n):raise SystemExit(f'Set {n} in your shell first (never in the repo).')
    return os.environ[n]
_w=None
def whisper(p):
    global _w
    from faster_whisper import WhisperModel
    _w=_w or WhisperModel('base.en',compute_type='int8');x,sr=sf.read(p,dtype='float32');n=int(len(x)*16000/sr);x=np.interp(np.arange(n)*sr/16000,np.arange(len(x)),x).astype('float32')
    return [(w.word,w.start,w.end) for s in _w.transcribe(x,word_timestamps=True)[0] for w in s.words]
def align(text,heard,dur):
    """Put heard word times on the script's own words; fill gaps by length."""
    T=text.split();t=[norm(x) for x in T];h=[norm(x[0]) for x in heard];out=[None]*len(T)
    for a,b,n in difflib.SequenceMatcher(None,t,h,autojunk=False).get_matching_blocks():
        for i in range(n):
            if t[a+i]:out[a+i]=(heard[b+i][1],heard[b+i][2])
    i=0
    while i<len(T):
        if out[i]:i+=1;continue
        j=i
        while j<len(T) and not out[j]:j+=1
        s=out[i-1][1] if i else (heard[0][1] if heard else 0);e=out[j][0] if j<len(T) else (max(heard[-1][2],s) if heard else dur);L=[len(x)+1 for x in T[i:j]];c=s
        for k,l in enumerate(L):d=(e-s)*l/sum(L);out[i+k]=(c,c+d);c+=d
        i=j
    return [{'w':w,'s':a,'e':b} for w,(a,b) in zip(T,out)],sum(x is not None for x in out)
async def edge(l,p):
    import edge_tts
    for n in range(4):
        try:
            W=[];b=b''
            async for c in edge_tts.Communicate(l['say'],V.get('voice','en-US-AndrewNeural'),rate=f'{round((rate-1)*100):+d}%',boundary='WordBoundary').stream():
                if c['type']=='audio':b+=c['data']
                elif c['type']=='WordBoundary':
                    s=c['offset']/1e7;e=s+c['duration']/1e7;k=c['text'].split();W+=[(x,s+(e-s)*i/len(k),s+(e-s)*(i+1)/len(k)) for i,x in enumerate(k)]
            p.with_suffix('.mp3').write_bytes(b);return W
        except Exception as x:
            if n==3:raise SystemExit(f'edge voice failed on {l["id"]}: {x}')
            await asyncio.sleep(1.5*2**n)
def one(l,p):
    if prov=='elevenlabs':
        r=json.loads(post(f"https://api.elevenlabs.io/v1/text-to-speech/{V['voice']}/with-timestamps",{'xi-api-key':key('ELEVENLABS_API_KEY')},{'text':l['say'],'model_id':V.get('model','eleven_multilingual_v2'),'voice_settings':{'speed':min(1.2,rate),'stability':.45,'similarity_boost':.8}}))
        p.with_suffix('.mp3').write_bytes(base64.b64decode(r['audio_base64']));A=r['alignment'];W=[];w='';s=0
        for c,a,b in zip(A['characters'],A['character_start_times_seconds'],A['character_end_times_seconds']):
            if c.isspace():
                if w:W.append((w,s,e));w=''
            else:
                if not w:s=a
                w+=c;e=b
        if w:W.append((w,s,e))
        return W
    if prov=='openai':
        p.with_suffix('.mp3').write_bytes(post('https://api.openai.com/v1/audio/speech',{'Authorization':'Bearer '+key('OPENAI_API_KEY')},{'model':V.get('model','gpt-4o-mini-tts'),'voice':V.get('voice','onyx'),'input':l['say'],'speed':rate}));return None
    f=next((f for f in (ep/'assets/voice').glob(l['id']+'.*')),None)
    if not f:raise SystemExit(f'No recording assets/voice/{l["id"]}.wav')
    p.with_suffix('.mp3').write_bytes(f.read_bytes());return None
L=S['lines'];ids=[l['id'] for l in L]
if len(set(ids))<len(ids):raise SystemExit('Two script lines share an id')
if any(re.search(r'\W',i) for i in ids):raise SystemExit('Line ids may only use letters, numbers and _')
def path(l):
    l['say']=l.get('say',l['text']);x='' if prov!='file' else ''.join(str(f.stat().st_mtime) for f in (ep/'assets/voice').glob(l['id']+'.*'))
    return C/(l['id']+'_'+hashlib.sha1(json.dumps([l['say'],V,x]).encode()).hexdigest()[:10]+'.json')
P=[path(l) for l in L];todo=[(l,p) for l,p in zip(L,P) if not p.exists()]
def finish(l,p,W):
    m=p.with_suffix('.mp3');w=p.with_suffix('.wav');wav(m,w);m.unlink();W=W or whisper(w);p.write_text(json.dumps(W))
if prov=='edge':
    async def go():
        q=asyncio.Semaphore(4)
        async def j(l,p):
            async with q:W=await edge(l,p)
            finish(l,p,W)
        await asyncio.gather(*[j(*t) for t in todo])
    asyncio.run(go())
else:
    for l,p in todo:finish(l,p,one(l,p))
parts=[];t=float(V.get('lead',.35));parts.append(np.zeros(int(t*SR)));out=[];low=[]
for i,(l,p) in enumerate(zip(L,P)):
    x,_=sf.read(p.with_suffix('.wav'));W=json.loads(p.read_text());a=np.abs(x)>.006;k=np.nonzero(a)[0];s0=max(0,k[0]/SR-.03);e0=min(len(x)/SR,k[-1]/SR+.08);x=x[int(s0*SR):int(e0*SR)];d=len(x)/SR
    if l.get('before'):t+=l['before'];parts.append(np.zeros(int(l['before']*SR)))
    ws,n=align(l['text'],[(w,max(0,a-s0),min(d,b-s0)) for w,a,b in W],d);t=sum(map(len,parts))/SR
    out.append({'id':l['id'],'section':l.get('section',''),'text':l['text'],'start':round(t,3),'end':round(t+d,3),'words':[{'w':w['w'],'s':round(t+w['s'],3),'e':round(t+w['e'],3)} for w in ws]})
    g=l.get('pause',.5 if i+1<len(L) and L[i+1].get('section')!=l.get('section') else .2) if i+1<len(L) else V.get('tail',1.6);parts+=[x,np.zeros(int(g*SR))]
y=np.concatenate(parts);sf.write(B/'voice.wav',y.astype('float32'),SR);dur=len(y)/SR
(B/'words.json').write_text(json.dumps({'dur':round(dur,3),'lines':out},indent=0));n=sum(len(o['words']) for o in out)
print(f'{len(todo)} new lines, {len(L)-len(todo)} reused. {n} words, {int(dur//60)}:{dur%60:04.1f}, {n/dur*60:.0f} words a minute.')
