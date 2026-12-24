"""Create an episode folder:  new.py <slug> [--minutes 7|10] [--look midnight|chapters|ledger|terminal|blueprint]"""
import argparse,json,pathlib
a=argparse.ArgumentParser();a.add_argument('slug');a.add_argument('--minutes',type=float,default=7);a.add_argument('--look',default='midnight');a=a.parse_args()
d=pathlib.Path(__file__).resolve().parents[1]/'episodes'/a.slug
if d.exists(): raise SystemExit(f'{d} already exists')
(d/'assets').mkdir(parents=True)
W=lambda n,o:(d/n).write_text(json.dumps(o,indent=1,ensure_ascii=False))
W('script.json',{'title':'','promise':'','minutes':a.minutes,'voice':{'provider':'edge','voice':'en-US-AndrewNeural','rate':1.05},'lines':[{'id':'h1','section':'hook','text':''}]})
W('film.json',{'look':a.look,'music':{'mode':'full'},'scenes':[],'thumbs':[],'shorts':[]})
W('facts.json',[]);W('credits.json',[])
print(d,f'\nTarget about {int(a.minutes*172)} words.')
