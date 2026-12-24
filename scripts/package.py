"""Everything to paste into YouTube.  package.py <episode>   ->  out/youtube.md
script.json "youtube": {"titles":[3 options],"summary":"...","tags":[...],"question":"pinned comment"}"""
import sys,json,pathlib
ep=pathlib.Path(sys.argv[1]).resolve();L=lambda f:json.loads((ep/f).read_text());S=L('script.json');P=L('build/plan.json');W=L('build/words.json');Y=S.get('youtube',{});facts=L('facts.json');cred=L('credits.json')
ch=[(0,Y.get('intro','The story'))]+[(x['at'],x['chapter']['title']) for x in P['scenes'] if x.get('chapter')];ch=[c for i,c in enumerate(ch) if not i or c[0]-ch[i-1][0]>=10]
f=lambda t:f'{int(t//60)}:{int(t%60):02d}';o=['# Titles',*[f'{i+1}. {t} ({len(t)} characters)' for i,t in enumerate(Y.get('titles',[]))],'','# Description','```',Y.get('summary',''),'']
if len(ch)>=3 and W['dur']>60:o+=[*[f'{f(t)} {n}' for t,n in ch],'']
o+=['Sources:',*dict.fromkeys(f"- {x['source']}: {x['url']}" for x in facts if x.get('url')),'','Footage and images:',*dict.fromkeys(f"- {c['credit']} ({c['license'].split(':')[0]}) {c['page']}" for c in cred),'```','','# Tags',', '.join(Y.get('tags',[])),'','# Pinned comment',Y.get('question',''),'','# Upload notes','- Tick "altered or synthetic content" if a realistic scene or a real person\'s voice was generated.']
(ep/'out').mkdir(exist_ok=True);(ep/'out/youtube.md').write_text('\n'.join(o));print(ep/'out/youtube.md')
for i,t in enumerate(Y.get('titles',[])):
    if len(t)>65:print(f'WARN title {i+1} is {len(t)} characters; it will be cut off on phones')
