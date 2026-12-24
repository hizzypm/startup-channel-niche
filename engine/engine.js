// Deterministic engine: the page state is a pure function of time. render.mjs calls __load(film, words) then __seek(t).
'use strict';
const $=(h,c)=>{const d=document.createElement('div');if(c)d.className=c;d.innerHTML=h??'';return d};
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,p)=>a+(b-a)*p;
const E={out:p=>1-Math.pow(1-clamp(p),4),io:p=>{p=clamp(p);return p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2},back:p=>{p=clamp(p);const c=1.45;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)}};
const prog=(t,on,d)=>clamp((t-on)/d);
const PAL={ // fg, mut, acc, onacc, card, cardfg, line, pill, panel, bg edge, bg glow
 midnight:['#f4f6fb','#8a90a6','#c6ffc4','#06210f','#10141f','#f4f6fb','#232a3a','#1a2130','#0d1119','#05060d','#12264a'],
 mint:['#f4f6fb','#8a90a6','#c6ffc4','#06210f','#10141f','#f4f6fb','#24403a','#15262a','#0d1119','#05070d','#123a33'],
 danger:['#f4f6fb','#8a90a6','#ff6a5e','#2a0503','#16111a','#f4f6fb','#3a2430','#2a1a24','#110d14','#06060d','#3a1626'],
 ink:['#f5f5f7','#9a9da8','#f0bb45','#241900','#2a2d36','#fff','#434754','#363944','#0c0f12','#0e0f14','#2b303a'],
 burgundy:['#fff4f2','#d9a8a8','#ffc39c','#3a0a10','#5c1c2a','#fff','#7d3543','#6d2836','#130a0d','#2b0811','#7a2032'],
 blue:['#f7f9ff','#b5c3ee','#ffd58a','#2a1c00','#3553a8','#fff','#5371c6','#4763b8','#0b1020','#14225a','#3f66cd'],
 teal:['#f2fffb','#a6d1c8','#ffd79a','#2b1b00','#2d655f','#fff','#4b8880','#3e7a72','#0b1413','#153c39','#3b8377'],
 green:['#f6fff4','#b9dcbc','#e6ff9e','#1c2a00','#3f7c50','#fff','#62a374','#558f65','#0b120d','#2a5b39','#5a9f6c'],
 purple:['#fbf7ff','#bba9d8','#ffb59c','#331000','#3d2a5e','#fff','#5b4586','#4d3873','#100a1a','#170d29','#42286b'],
 orange:['#fff8f2','#ffd9c0','#ffe9b8','#3a1400','#c9622f','#fff','#e98a55','#d97443','#14100e','#b34314','#ec7739'],
 cream:['#17181c','#7d776c','#c8442a','#fff','#ffffff','#17181c','#ddd5c5','#ffffff','#0f1114','#e4dac6','#f8f4ec'],
 ledger:['#1a1a1a','#7b766b','#c62828','#fff','#fffdf7','#1a1a1a','#cfc7b4','#fffdf7','#17171a','#e9e2d0','#f7f2e6'],
 terminal:['#d7ffe0','#5d8a69','#4dff88','#002a10','#07120b','#d7ffe0','#1d4a2c','#0c2214','#040a06','#010302','#062413'],
 blueprint:['#f2f7ff','#9fbbe8','#ffd84d','#2a2000','#16479b','#fff','#4c7ed4','#2257b3','#071b3d','#0a2a66','#1c56b5']};
const LOOKDEF={midnight:'midnight',chapters:'ink',ledger:'ledger',terminal:'terminal',blueprint:'blueprint'};
const K={};let FILM,WORDS,SC=[],ERR=[],WARN=[],EV=[],IMGS=[],T=0,VW=1920,VH=1080,HUD=[];
const norm=s=>s.toLowerCase().replace(/[^a-z0-9$%.]/g,'').replace(/\.+$/,'');
// Cue: "h1" line start, "h1$" line end, "h1:some words" first spoken moment of that phrase, optional +/-seconds.
function cue(c,base){ if(c==null)return base; if(typeof c==='number')return base+c;
 const m=/^([\w-]+)(\$)?(?::(.+?))?(?:\s*([+-]\d*\.?\d+))?$/.exec(c.trim()); if(!m){ERR.push('bad cue "'+c+'"');return base}
 const L=WORDS.lines.find(l=>l.id===m[1]); if(!L){ERR.push('cue "'+c+'": no script line '+m[1]);return base}
 let t=m[2]?L.end:L.start; if(m[3]){const q=m[3].trim().split(/\s+/).map(norm),w=L.words.map(x=>norm(x.w));let i=-1;for(let k=0;k<=w.length-q.length;k++)if(q.every((x,j)=>w[k+j]===x)){i=k;break}
  if(i<0){ERR.push('cue "'+c+'": phrase not in line "'+L.text+'"')}else t=L.words[i].s}
 return t+(m[4]?+m[4]:0)}
const ev=(t,s,x)=>EV.push({t:+t.toFixed(3),s,...x});
function setPal(el,name){const p=PAL[name]; if(!p){ERR.push('unknown theme '+name);return}
 ['fg','mut','acc','onacc','card','cardfg','line','pill','panel'].forEach((k,i)=>el.style.setProperty('--'+k,p[i]));
 const light=['cream','ledger'].includes(name); el.style.setProperty('--good',light?'#1f8a4c':'#4fe08a');el.style.setProperty('--bad',light?'#d23b2a':'#ff5d52');el.style.setProperty('--warn',light?'#b87900':'#ffc145');el.style.color='var(--fg)'}
const col=c=>({good:'var(--good)',bad:'var(--bad)',warn:'var(--warn)',acc:'var(--acc)',mut:'var(--mut)',blue:'#6aa8f0',grey:'#6a6f80'}[c]||c||'var(--acc)');
const media=p=>/^(https?:|\/|data:)/.test(p)?p:'/project/'+p;
function img(src,cls){const i=new Image();i.src=media(src);if(cls)i.className=cls;IMGS.push(i);return i}
// ---------- layout groups: children take space as they arrive, so siblings slide over instead of jumping
class Group{constructor(spec,ctx,parent){this.row=spec.kind==='row';this.gap=spec.gap??(this.row?90:44);this.align=spec.align||'center';this.el=parent;this.on=cue(spec.on,ctx.on);
  this.kids=(spec.items||[]).map(s=>mk(s,{...ctx,on:this.on},parent));this.off=spec.off?cue(spec.off,ctx.on):1e9}
 measure(){this.kids.forEach(k=>k.measure())}
 p(t){return t>=Math.min(...this.kids.map(k=>k.on),1e9)-.001&&t<this.off+.35?1:0}
 size(t){let m=0,x=0;for(const k of this.kids){const[a,b]=k.size(t),q=k.w(t);const main=this.row?a:b,cr=this.row?b:a;m+=(main+this.gap)*q;x=Math.max(x,cr*Math.min(1,q*1.0))}return this.row?[Math.max(0,m-this.gap),x]:[x,Math.max(0,m-this.gap)]}
 w(t){return Math.max(0,...this.kids.map(k=>k.w(t)))*(t<this.off?1:1-E.io((t-this.off)/.4))}
 place(t,cx,cy,vis=1){const[W,H]=this.size(t),v=vis*(t<this.off?1:1-prog(t,this.off,.25));let c=this.row?cx-W/2:cy-H/2;for(const k of this.kids){const[a,b]=k.size(t),q=k.w(t);const m=this.row?a:b;
   let x=cx,y=cy;if(this.row){x=c+m*q/2;if(this.align==='start')y=cy-H/2+b/2}else{y=c+m*q/2;if(this.align==='start')x=cx-W/2+a/2} k.place(t,x,y,v);c+=(m+this.gap)*q}}
 final(){return this.size(1e8)}}
class Item{constructor(spec,ctx,parent){this.spec=spec;this.on=cue(spec.on,ctx.on);this.off=spec.off?cue(spec.off,ctx.on):1e9;this.el=$('','it');parent.append(this.el);
  this.ctx={...ctx,on:this.on};const f=K[spec.kind];if(!f){ERR.push('unknown kind "'+spec.kind+'"');this.up=()=>{};return}this.up=f(this.el,spec,this.ctx)||(()=>{});this.enter=spec.enter||f.enter||'rise';this.instant=this.enter==='none'}
 measure(){this.W=this.el.offsetWidth;this.H=this.el.offsetHeight}
 size(){return[this.W,this.H]}
 w(t){return(t<this.on?0:this.instant?1:E.out((t-this.on)/.55))*(t<this.off?1:1-E.io((t-this.off)/.4))}
 place(t,x,y,vis){const p=prog(t,this.on,.5),o=t<this.off?1:1-prog(t,this.off,.25);const s=this.el.style;if(t<this.on||o<=0||vis<=0){s.visibility='hidden';return}s.visibility='visible';
  let dy=0,sc=1,bl=0,op=Math.min(1,p*2.6)*o*vis,rot=this.spec.rot||0;const e=E.out(p);
  if(this.enter==='rise'){dy=(1-e)*34;bl=(1-e)*14}else if(this.enter==='pop'){sc=lerp(.55,1,E.back(p*1.15));bl=(1-E.out(p*2))*8}else if(this.enter==='slam'){sc=lerp(1.75,1,E.out(p*2.4));bl=(1-E.out(p*3))*6;op=Math.min(1,p*5)*o*vis}else if(this.enter==='none')op=o*vis;
  if(o<1)bl+=(1-o)*10;
  s.opacity=op;s.filter=bl>.15?`blur(${bl.toFixed(2)}px)`:'none';s.transform=`translate(${(x-this.W/2).toFixed(2)}px,${(y-this.H/2+dy).toFixed(2)}px) scale(${(sc*(this.spec.scale||1)).toFixed(4)}) rotate(${rot}deg)`;this.up(t)}}
const mk=(s,ctx,p)=>s.kind==='row'||s.kind==='col'?new Group(s,ctx,p):new Item(s,ctx,p);
// ---------- load
window.__load=async(film,words,opt={})=>{FILM=film;WORDS=words;VW=opt.w||1920;VH=opt.h||1080;const st=document.getElementById('stage');const look=film.look||'midnight';if(!LOOKDEF[look])ERR.push('unknown look '+look);
 st.className='look-'+look+(VH>VW?' v916':'');st.style.width=document.body.style.width=document.documentElement.style.width=VW+'px';st.style.height=document.body.style.height=document.documentElement.style.height=VH+'px';setPal(st,LOOKDEF[look]||'midnight');
 const tex=document.getElementById('tex');tex.style.background=look==='blueprint'?'linear-gradient(rgba(255,255,255,.06) 2px,transparent 2px) 0 0/100% 60px,linear-gradient(90deg,rgba(255,255,255,.06) 2px,transparent 2px) 0 0/60px 100%':look==='terminal'?'repeating-linear-gradient(0deg,rgba(0,0,0,.22) 0 2px,transparent 2px 5px)':look==='ledger'?'repeating-linear-gradient(0deg,rgba(120,100,60,.07) 0 2px,transparent 2px 54px)':'none';
 await Promise.all(['800 40px Inter','800 40px Montserrat','40px ISerif','italic 40px ISerif','600 40px JBMono'].map(f=>document.fonts.load(f)));
 const root=document.getElementById('scenes');const S=film.scenes;
 S.forEach((s,i)=>{const at=i?cue(s.from,0):0,ctx={on:at,look};s._at=at});
 S.forEach((s,i)=>{const at=s._at,end=i+1<S.length?S[i+1]._at:words.dur;if(end<=at+.2)ERR.push(`scene ${i} (${s.from}) starts at/after the next scene (${at.toFixed(2)} vs ${end.toFixed(2)})`);
  const el=$('','scene');root.append(el);const theme=s.theme||LOOKDEF[look]||'midnight';setPal(el,theme);el.style.visibility='hidden';const ctx={on:at,end,look,theme};const o={at,end,el,theme,s,i};
  if(s.clip||s.photo){const f=$('','full');const c=s.clip?clipImg(s.clip,ctx):null,im=c?c.im:img(s.photo);f.append(im);im.style.objectPosition=s.focus||'50% 50%';f.append($('','shade'));el.append(f);o.full=t=>{c&&c.up(t);im.style.transform=`scale(${1.02+.05*prog(t,at,Math.max(end-at,3))})`;}
   if(s.dim)f.append(Object.assign($(),{style:`position:absolute;inset:0;background:rgba(0,0,0,${s.dim})`}));ev(at,'cut')}
  if(s.lower){const on=cue(s.lower.on,at+.25),d=$(`<div class="r"></div><div class="t">${s.lower.title}</div>${s.lower.sub?`<div class="s">${s.lower.sub}</div>`:''}`,'lower');el.append(d);ev(on,'soft');o.lower=t=>{const e=E.out(prog(t,on,.55));d.style.opacity=Math.min(1,prog(t,on,.25));d.children[0].style.transform=`scaleX(${e})`;d.children[1].style.transform=`translateY(${(1-e)*26}px)`}}
  if(s.items){const w=$('','wrap');w.style.width=VW+'px';w.style.height=VH+'px';w.style.transformOrigin=`${VW/2}px ${VH/2}px`;el.append(w);o.wrap=w;const row=s.layout==='row'&&VW>=VH;o.g=new Group({kind:row?'row':'col',gap:s.gap??(row?130:VW<VH?70:56),align:s.align,items:s.items},ctx,w)}
  if(s.source){const on=cue(s.sourceOn,at+.5),d=$(s.source,'source');el.append(d);o.src=t=>d.style.opacity=.62*prog(t,on,.4)}
  if(i&&s.theme!==S[i-1].theme&&!s.clip&&!s.photo)ev(at,'whoosh');SC.push(o)});
 if(opt.captions){CAP=[];words.lines.forEach(l=>{let g=[];l.words.forEach((w,i)=>{g.push(w);if(g.length>=3||/[.,!?;:]$/.test(w.w)||i===l.words.length-1){CAP.push(g);g=[]}})});document.getElementById('stage').append(Object.assign($(),{id:'cap'}))}
 HUD=(film.hud?.keys||[]).map(k=>({t:cue(k.on,0),v:k.value,text:k.text}));if(HUD.length){document.getElementById('hud').append($(`<div class="l">${film.hud.label}</div><div class="v"></div>`,'box'));HUD.forEach(h=>ev(h.t,'coin'))}
 await Promise.all(IMGS.map(i=>i.src?i.decode().catch(()=>ERR.push('image failed: '+i.src)):0));
 for(const o of SC)if(o.g){o.g.measure();const[W,H]=o.g.final(),sw=VW<VH?VW-90:1720,sh=VW<VH?1250:(o.s.source?830:900);o.k=Math.min(o.s.kindFull?1:1.24,sw*.8/W>1?sw*.8/W:Math.min(1,sw/W),sh*.8/H>1?sh*.8/H:Math.min(1,sh/H));if(VW<VH)o.k=Math.min(1.25,sw/W,sh/H);if(o.k<.62&&VW>=VH)WARN.push(`scene ${o.i} (${o.s.from}) is overfull: shrunk to ${(o.k*100).toFixed(0)}%`)}
 return{err:ERR,warn:WARN,events:EV.sort((a,b)=>a.t-b.t),clips:CLIPS,scenes:SC.map(o=>({at:o.at,end:o.end,theme:o.theme,from:o.s.from,chapter:o.s.chapter||null,kinds:kindsOf(o.s),loop:o.s.loop,pays:o.s.pays}))}};
const kindsOf=s=>{const r=[];if(s.clip)r.push('footage');if(s.photo)r.push('photo');(function f(a){(a||[]).forEach(x=>x.items&&['row','col'].includes(x.kind)?f(x.items):r.push(x.kind))})(s.items);return r};
// ---------- footage: render.mjs extracts frames to /build/frames/<key>/00001.jpg
const CLIPS=[];function clipImg(c,ctx){const o=typeof c==='string'?{src:c}:c;if(o.audio)ev(ctx.on,'clipaudio',{src:o.src,in:o.in||0,len:ctx.end-ctx.on,gain:o.audio===true?1:o.audio});const len=ctx.end-ctx.on+.1,speed=o.speed||1,k=(o.src+'_'+(o.in||0)+'_'+len.toFixed(1)+'_'+speed).replace(/[^\w.]/g,'_');if(!CLIPS.find(x=>x.key===k))CLIPS.push({key:k,src:o.src,in:o.in||0,len:len*speed,speed});
 const im=new Image();return{im,up:t=>{const n=1+Math.max(0,Math.floor((t-ctx.on)*30+1e-6));const u='/build/frames/'+k+'/'+String(n).padStart(5,'0')+'.jpg';if(im.dataset.u!==u){im.dataset.u=u;im.src=u;im.dataset.p='1'}}}}
// ---------- seek
const hex=(a,b,p)=>{const f=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));const x=f(a),y=f(b);return`rgb(${x.map((v,i)=>Math.round(lerp(v,y[i],p))).join(',')})`};
const LIVE=new Set();let CAP=null,CAPI=-2;
function caption(t){let i=-1;CAP.forEach((g,j)=>{if(g[0].s<=t+.03)i=j});if(i>=0&&t>CAP[i].at(-1).e+.5)i=-1;const el=document.getElementById('cap');if(i!==CAPI){el.innerHTML=i<0?'':CAP[i].map(w=>`<span>${w.w}</span>`).join(' ');CAPI=i}if(i>=0){[...el.children].forEach((c,k)=>c.className=CAP[i][k].s<=t+.03?'on':'');el.style.transform=`scale(${lerp(.86,1,E.back(prog(t,CAP[i][0].s,.22)))})`}}
window.__seek=async t=>{T=t;let ci=SC.findIndex(o=>t<o.end-1e-6);if(ci<0)ci=SC.length-1;const c=SC[ci],pr=SC[ci-1];
 const p=pr?E.io(prog(t,c.at-.02,.4)):1,A=PAL[(pr||c).theme],B=PAL[c.theme];const gx=50+22*Math.sin(t*.23),gy=38+12*Math.cos(t*.19);document.getElementById('bg').style.background=`radial-gradient(ellipse 85% 90% at ${gx.toFixed(2)}% ${gy.toFixed(2)}%, ${hex(A[10],B[10],p)} 0%, ${hex(A[9],B[9],p)} 100%)`;setPal(document.getElementById('hud'),c.theme);setPal(document.getElementById('chap'),c.theme);
 for(const o of SC){const on=o===c;if(!on){if(LIVE.has(o)){o.el.style.visibility='hidden';o.el.style.display='none';LIVE.delete(o)}else o.el.style.display='none';continue}
  LIVE.add(o);o.el.style.display='';o.el.style.visibility='visible';const last=o===SC[SC.length-1],x=o.full||last&&!o.s.fadeOut?0:prog(t,o.end-.24,.24);o.el.style.opacity=1-x;
  if(o.full)o.full(t);if(o.lower)o.lower(t);if(o.src)o.src(t);
  if(o.g){const push=1+.012*prog(t,o.at,Math.max(6,o.end-o.at));o.wrap.style.filter=x>0?`blur(${(x*12).toFixed(2)}px)`:'none';o.wrap.style.transform=`scale(${(o.k*push).toFixed(5)})`;o.g.place(t,VW/2,VH/2-(o.s.source&&VW>=VH?26:0)-(VW<VH?80:0))}}
 const ch=[...SC].reverse().find(o=>o.at<=t&&o.s.chapter);const ce=document.getElementById('chap');ce.textContent=ch&&t>ch.end&&VW>=VH?`${String(ch.s.chapter.n).padStart(2,'0')} · ${ch.s.chapter.title.toUpperCase()}`:'';if(c.full){ce.style.color='#fff'}
 if(HUD.length){const h=document.querySelector('#hud .box');let i=-1;HUD.forEach((k,j)=>{if(k.t<=t)i=j});h.style.opacity=i<0||c.full||c.s.hud===false||VW<VH?0:Math.min(1,prog(t,HUD[0].t,.4));if(i>=0)h.children[1].textContent=HUD[i].text&&t>HUD[i].t+.9?HUD[i].text:money(lerp(i?HUD[i-1].v:0,HUD[i].v,E.out(prog(t,HUD[i].t,.9))))}
 if(CAP)caption(t);
 await Promise.all([...document.images].filter(i=>i.dataset.p&&i.offsetParent!==undefined&&i.closest('.scene').style.display!=='none').map(i=>i.decode().catch(()=>{if(!i.dataset.e){i.dataset.e=1;console.error('missing frame '+i.src)}})));return 1};
const money=v=>v>=1e9?'$'+(v/1e9).toFixed(1)+'B':v>=1e6?'$'+(v/1e6).toFixed(v<1e7?1:0)+'M':v>=1e3?'$'+(v/1e3).toFixed(0)+'K':'$'+v.toFixed(0);
