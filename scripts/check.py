"""The gate before a full render.  check.py <episode>
Part 1, facts and files: must be clean. Part 2, viral score: the retention habits measured in references/breakdown.md, out of 100. Aim for 85+.
The score checks structure. It cannot promise views."""
import sys,json,pathlib,re
ep=pathlib.Path(sys.argv[1]).resolve();L=lambda f,d=None:json.loads((ep/f).read_text()) if (ep/f).exists() else d
S=L('script.json');F=L('film.json');facts=L('facts.json',[]);cred=L('credits.json',[]);P=L('build/plan.json');W=L('build/words.json')
if not P or not W:raise SystemExit('Run voice.py, then render.mjs --plan first')
err=[];lines=S['lines'];ids={l['id'] for l in lines}
NUM=re.compile(r'\$?\d[\d,.]*\d|\$?\d');WORD=re.compile(r'\b(million|billion|percent|half|double|triple)\b',re.I)
cov={}
for f in facts:
    for i in f.get('lines',[]):
        if i not in ids:err.append(f'facts.json points at missing line {i}')
        cov.setdefault(i,[]).append(f)
    if f.get('kind') not in('opinion','math') and not str(f.get('url','')).startswith('http'):err.append(f'fact without a source link: {f.get("claim","")[:70]}')
    if f.get('status')!='checked' and f.get('kind')!='opinion':err.append(f'fact not marked checked: {f.get("claim","")[:70]}')
for l in lines:
    if (NUM.search(l['text']) or WORD.search(l['text'])) and l['id'] not in cov:err.append(f'{l["id"]} has a number but no entry in facts.json: "{l["text"][:80]}"')
def walk(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k in('src','photo','clip') and isinstance(v,str):yield v
            else:yield from walk(v)
    elif isinstance(o,list):
        for v in o:yield from walk(v)
C={c['file'] for c in cred}
for a in sorted(set(walk(F))):
    if a.startswith(('http','data:')):err.append(f'remote file in film.json, download it: {a[:70]}');continue
    if not (ep/a).exists():err.append(f'missing file {a}')
    elif a not in C and not a.endswith('.svg'):err.append(f'no credit logged for {a}')
s=L('build/sound.json')
if s:
    if abs(s['lufs']+14)>1:err.append(f'loudness {s["lufs"]} LUFS, should be -14')
    if s['peak']>-.9:err.append(f'peak {s["peak"]} dB is too hot')
    if s['voice_over_music_db'] and s['voice_over_music_db']<11:err.append('music is too close to the voice')
print('PART 1  FACTS AND FILES:','clean' if not err else f'{len(err)} problems');[print('  -',e) for e in err]
# ---- viral score
dur=W['dur'];sc=P['scenes'];ev=[e for e in P['events'] if e['s']!='clipaudio'];st={l['id']:l for l in W['lines']};R=[]
def rule(n,pts,ok,why,fix):R.append((n,pts,pts if ok is True else 0 if ok is False else round(pts*max(0,min(1,ok))),why,fix))
first=' '.join(w['w'] for l in W['lines'] for w in l['words'] if w['s']<8)
rule('Stakes in the first 8 seconds',12,bool(NUM.search(first) or WORD.search(first)),f'heard: "{first[:90]}"','Open on the number, the age, the price or the loss. No greeting, no channel intro.')
rule('Picture changes in the first 3 seconds',6,min(1,sum(e['t']<3 for e in ev)/2),f'{sum(e["t"]<3 for e in ev)} changes','Add a second visual beat before 0:03.')
opens=[(x['loop'],x['at']) for x in sc if x.get('loop')];pays={x['pays']:x['at'] for x in sc if x.get('pays')};early=[o for o in opens if o[1]<max(45,dur*.15)]
rule('Open questions early',10,min(1,len({o[0] for o in early})/2),f'{len({o[0] for o in early})} opened early','Tag scenes with "loop":"name". Open two or more in the hook.')
un=[o for o,_ in opens if o not in pays];rule('Every question gets answered',12,not un and bool(opens),'unanswered: '+', '.join(un) if un else 'all paid off','Tag the answer scene with "pays":"name", or drop the tease.')
late=[t for t in pays.values() if t>dur*.75];rule('Biggest answer held to the last quarter',8,bool(late),f'{len(late)} late payoffs','Move one real payoff to the final 25%.')
b=sorted({0,dur,*[x['at'] for x in sc],*[e['t'] for e in ev]});h=[(y-x,x) for x,y in zip(b,b[1:])];slow=[x for x in h if x[0]>4.5];rule('Nothing sits still for over 4.5 seconds',14,1-len(slow)/max(3,dur/40),', '.join(f'{d:.1f}s at {int(t//60)}:{t%60:02.0f}' for d,t in sorted(slow,reverse=True)[:6]) or 'none','Add an item, a highlight or a cut there.')
sec=[];[sec.append(l) for l in lines if not sec or sec[-1].get('section')!=l.get('section')];ends=[lines[lines.index(l)-1] for l in sec[1:]]
HOOK=re.compile(r"\?|\bbut\b|\byet\b|until|except|why|wait|then|here'?s|problem|catch|strange|wrong|next|one (thing|number|rule|reason)",re.I);ok=[e for e in ends if HOOK.search(e['text'])];rule('Each section ends on a pull forward',10,len(ok)/len(ends) if ends else 1,f'{len(ok)} of {len(ends)}','Rewrite the last line of: '+', '.join(e['id'] for e in ends if e not in ok))
k=[x['kinds'][0] if x['kinds'] else '' for x in sc];rep=sum(a==b==c for a,b,c in zip(k,k[1:],k[2:]));rule('Visual variety',8,min(1,len({q for x in sc for q in x['kinds']})/min(14,max(6,dur/25)))*(1 if rep<=len(sc)*.08 else .6),f'{len({q for x in sc for q in x["kinds"]})} component types, {rep} three-in-a-row','Swap repeated text scenes for a chart, screenshot, phone or footage.')
real=sum(x['end']-x['at'] for x in sc if {'footage','photo','browser','clip'}&set(x['kinds']));rule('Real footage and real documents',8,min(1,real/dur/.18),f'{real/dur*100:.0f}% of the film','Aim for 18% or more: people, places, articles, app screens.')
wl=[len(x.split()) for l in lines for x in re.split(r'(?<=[.!?])\s+',l['text']) if x];av=sum(wl)/len(wl);rule('Short spoken sentences',6,1 if av<=12 else max(0,1-(av-12)/6),f'{av:.1f} words on average','Split sentences. Aim for 12 words or fewer.')
wpm=sum(wl)/dur*60;rule('Pace',6,150<=wpm<=192,f'{wpm:.0f} words a minute','Aim for 160 to 185.')
tot=sum(r[2] for r in R);print(f'\nPART 2  VIRAL SCORE: {tot}/100')
for n,p,g,w,f in R:print(f'  {"ok " if g==p else "FIX"} {g:>2}/{p:<2} {n}: {w}'+('' if g==p else f'\n             {f}'))
m=S.get('minutes');
if m and abs(dur/60-m)>m*.12:print(f'\nNOTE  {dur/60:.1f} minutes, target {m}')
(ep/'build'/'score.json').write_text(json.dumps({'errors':err,'score':tot}));sys.exit(1 if err else 0)
