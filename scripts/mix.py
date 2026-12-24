"""Music + effects + voice, all synthesised here so nothing needs a licence.  mix.py <episode> [--preview]
film.json music: {"mode":"full"|"hook"|"none","file":"assets/track.mp3"(optional),"gain":0}
Writes build/mix.wav, then out/final.mp4 (or out/preview.mp4)."""
import sys,json,pathlib,subprocess,re
import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt
ep=pathlib.Path(sys.argv[1]).resolve();pv='--preview' in sys.argv;B=ep/'build';SR=48000;F=json.loads((ep/'film.json').read_text());P=json.loads((B/'plan.json').read_text());W=json.loads((B/'words.json').read_text())
v,_=sf.read(B/'voice.wav',dtype='float32');N=len(v);rng=np.random.default_rng(7)
def filt(x,f,k='low'):return sosfilt(butter(2,f,k,fs=SR,output='sos'),x,axis=0)
def T(d):return np.arange(int(d*SR))/SR
def env(t,a,d):return np.minimum(1,t/a)*np.exp(-t/d)
def noise(d,lo,hi):return filt(rng.standard_normal(int(d*SR)),[lo,hi],'band')
def tone(f,d,a=.004,k=.1):t=T(d);return np.sin(2*np.pi*f*t)*env(t,a,k)
def pop():t=T(.14);return np.sin(2*np.pi*(420*t+900*t*t))*env(t,.003,.03)
def tick():return .7*tone(2100,.05,.001,.008)+.25*noise(.05,3000,9000)*env(T(.05),.001,.006)
def whoosh():t=T(.55);return noise(.55,250,2600)*np.sin(np.pi*t/.55)**3*.8
def swipe():t=T(.32);return noise(.32,1800,7000)*np.sin(np.pi*t/.32)**2*.35
def stamp():t=T(.4);return np.sin(2*np.pi*(62*t+20*np.exp(-t*30)))*env(t,.002,.09)*1.3+noise(.4,200,2400)*env(t,.001,.022)
def boom():t=T(1.6);return np.sin(2*np.pi*(46*t+1.6*(1-np.exp(-t*18))))*env(t,.006,.42)*1.2
def hit():t=T(.5);return .55*tone(196,.5,.003,.13)+.35*tone(784,.5,.002,.09)+.4*np.sin(2*np.pi*70*t)*env(t,.002,.06)
def layer(parts,d):
    x=np.zeros(int(d*SR))
    for at,y in parts:
        i=int(at*SR);y=y[:len(x)-i];x[i:i+len(y)]+=y
    return x
def reveal():return layer([(i*.07,.35*tone(f,.9,.006,.24)) for i,f in enumerate([523.3,659.3,784,1046.5])],1.15)
def coin():return layer([(0,.5*tone(988,.3,.002,.05)),(.07,.5*tone(1319,.3,.002,.09))],.4)
def down():t=T(.7);return np.sin(2*np.pi*(300*t-150*t*t))*env(t,.01,.24)*.7
def msg():return .6*tone(880,.16,.003,.035)+.35*tone(1320,.16,.003,.03)
def paper():return noise(.2,900,6000)*env(T(.2),.004,.04)
def ring():t=T(1.1);return np.sin(2*np.pi*480*t)*(np.sin(2*np.pi*20*t)>0)*np.sin(np.pi*t/1.1)*.35
def count(d):
    x=np.zeros(int((d+.1)*SR));t=0
    while t<d:k=tick()*.5;i=int(t*SR);x[i:i+len(k)]+=k;t+=.035+.10*(t/d)**2
    return x
def grow(d):t=T(min(d,1.4));D=t[-1]+1e-3;return np.sin(2*np.pi*(180*t+190*t*t/D))*np.sin(np.pi*t/D)**1.5*.3
GAIN=dict(pop=-25,tick=-26,whoosh=-24,swipe=-24,stamp=-15,boom=-16,hit=-22,reveal=-20,coin=-24,down=-22,msg=-26,paper=-23,ring=-26,count=-28,grow=-29)
fx=np.zeros((N+SR*3,2),'float32');last={};used=0
for e in P['events']:
    k=e['s']
    if k not in GAIN or e['t']-last.get('any',-9)<.09 or e['t']-last.get(k,-9)<.28:continue
    x=(count(e.get('d',.8)) if k=='count' else grow(e.get('d',1)) if k=='grow' else globals()[k]());x=x/(np.abs(x).max()+1e-9)*10**((GAIN[k]+8)/20);i=int(e['t']*SR);n=min(len(x),len(fx)-i)
    if n<=0:continue
    pan=.5+.12*np.sin(e['t']*3.1);fx[i:i+n,0]+=x[:n]*np.sqrt(1-pan)*1.41;fx[i:i+n,1]+=x[:n]*np.sqrt(pan)*1.41;last['any']=last[k]=e['t'];used+=1
# --- music: slow warm chords with a soft pluck; every chapter moves to a new progression
def note(m):return 440*2**((m-69)/12)
PROG=[[(45,52,57,60,64),(41,48,57,60,65),(48,52,55,60,67),(43,50,55,59,62)],[(41,48,53,57,60),(43,50,55,59,62),(45,52,57,60,64),(48,55,60,64,67)],[(38,45,50,53,57),(46,53,58,62,65),(41,48,53,57,60),(48,52,55,60,64)]]
def pad(ch,d):
    t=T(d+1.2);x=np.zeros((len(t),2));a=np.minimum(1,t/1.1)*np.minimum(1,(t[-1]-t)/1.2)
    for j,m in enumerate(ch):
        for q,s in ((-.045,0),(.045,1)):
            f=note(m+q);x[:,s]+=(np.sin(2*np.pi*f*t)+.33*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t))*a*(.5 if j else .7)
    return x*(.86+.14*np.sin(2*np.pi*.11*t))[:,None]
def music():
    M=F.get('music',{});out=np.zeros((N+SR*6,2),'float32')
    if M.get('file'):
        r=subprocess.run(['ffmpeg','-v','error','-stream_loop','-1','-i',str(ep/M['file']),'-t',str(N/SR),'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout;x=np.frombuffer(r,'float32').reshape(-1,2);out[:len(x)]=x;return out[:N]
    cuts=[s['at'] for s in P['scenes'] if s.get('chapter')]+[1e9];t=0;c=0;k=0;D=5.2
    while t<N/SR:
        if t>=cuts[c]:c+=1;k=0
        ch=PROG[c%3][k%4];x=pad(ch,D);i=int(t*SR);n=min(len(x),len(out)-i);out[i:i+n]+=x[:n]*.11
        for b in range(8):
            m=ch[[1,3,2,4,3,2,4,3][b]]+12;p=tone(note(m),1.5,.008,.32)+.25*tone(2*note(m),1.5,.004,.14);j=int((t+b*D/8)*SR);n=min(len(p),len(out)-j)
            if n>0 and (k>0 or b%2==0):out[j:j+n]+=(p[:n]*.055)[:,None]*np.array([1-.3*(b%2),.7+.3*(b%2)])
        t+=D;k+=1
    for c in (0,1):out[:,c]=filt(out[:,c],2600)   # one channel at a time keeps a 10-minute film light on memory
    return out[:N]
mode=F.get('music',{}).get('mode','full');rms=lambda x:float(np.sqrt(np.vdot(x,x)/max(1,x.size)+1e-12));sp=np.abs(v)>.02;V=rms(v[sp]);v*=.1/V
m=music() if mode!='none' else np.zeros((N,2),'float32')
if mode!='none':
    m=np.ascontiguousarray(m,dtype='float32').copy();m*=float(10**((-34+F.get('music',{}).get('gain',0))/20)/rms(m))
    w=int(.25*SR);act=np.convolve(sp.astype('float32'),np.ones(w)/w,'same')if N<SR*30 else np.convolve(np.add.reduceat(sp.astype('float32'),np.arange(0,N,480))/480,np.ones(25)/25,'same').repeat(480)[:N]
    act=np.pad(act,(0,max(0,N-len(act))),'edge').astype('float32');g=1.45-.45*np.clip(act*2.5,0,1);m[:,0]*=g;m[:,1]*=g;del g,act
    f=np.ones(N,'float32');n=int(1.2*SR);f[:n]=np.linspace(.3,1,n);n=int(2.2*SR);f[-n:]*=np.linspace(1,0,n)
    if mode=='hook':
        h=next((l['start'] for l in W['lines'] if l['section']!='hook'),35);i=int(h*SR);n=int(4*SR);f[i:i+n]*=np.linspace(1,0,len(f[i:i+n]));f[i+n:]=0
    m[:,0]*=f;m[:,1]*=f
gap=20*np.log10(rms(v[sp])/rms(m[sp])) if mode=='full' else None
m+=fx[:N];del fx;m[:,0]+=v;m[:,1]+=v;y=m
for e in P['events']:
    if e['s']!='clipaudio':continue
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(e['in']),'-t',str(e['len']),'-i',str(ep/e['src']),'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True)
    if r.returncode or not r.stdout:print('WARN no sound in',e['src']);continue
    x=np.frombuffer(r.stdout,'float32').reshape(-1,2).copy();x*=10**(-20/20)/rms(x)*e['gain'];n=min(9600,len(x)//4);x[-n:]*=np.linspace(1,0,n)[:,None];i=int(e['t']*SR);y[i:i+len(x)]+=x[:N-i]
sf.write(B/'raw.wav',y,SR,subtype='FLOAT');del y,m
def meas(f):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',str(f),'-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;return json.loads(re.search(r'\{[^{}]*\}',r)[0])
q=meas(B/'raw.wav');g=-14-float(q['input_i']);subprocess.run(['ffmpeg','-v','error','-y','-i',str(B/'raw.wav'),'-af',f'volume={g:.2f}dB,alimiter=limit=0.82:attack=4:release=60:level=false','-ar',str(SR),'-c:a','pcm_s16le',str(B/'mix.wav')],check=True);(B/'raw.wav').unlink()
q=meas(B/'mix.wav')
json.dump({'lufs':float(q['input_i']),'peak':float(q['input_tp']),'voice_over_music_db':gap and round(float(gap),1),'effects':used},open(B/'sound.json','w'));print(f"Loudness {q['input_i']} LUFS, peak {q['input_tp']} dB, {used} effects"+(f', voice {gap:.0f} dB above music' if gap else ''))
src=B/('preview.mp4' if pv else 'video.mp4')
if src.exists():
    o=ep/'out'/('preview.mp4' if pv else 'final.mp4');o.parent.mkdir(exist_ok=True);subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-i',str(B/'mix.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',str(o)],check=True);print(o)
