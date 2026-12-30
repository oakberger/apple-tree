import json,shutil,os
from PIL import Image
m=json.load(open('site-files/manifest.json')); P=m['pieces']
PR={n:json.load(open(f'pairs_{t}.json')) for n,t in(('round','round'),('blocky','block'))}
d=dict(iphones=m['devices']['iphones'],airpods=m['devices']['airpods'],pairs=PR,steps=m['steps'],bought={b['id']:b for b in m['bought']},
  pieces={p['id']:[p['name'],p['grams'],p['hours'],p['walls'],p['infill_percent'],int(p['brim'])] for p in P})
json.dump(d,open('site/data.json','w'),separators=(',',':'),ensure_ascii=False)
os.makedirs('site/files',exist_ok=True); os.makedirs('site/pics',exist_ok=True)
for p in P: shutil.copy(f"site-files/3mf/{p['id']}.3mf",'site/files/')
want=['style-round','style-blocky','top-round-key-dish','top-blocky-key-dish-narrow','top-pen-cup','top-hooks','top-charging-stand','top-fir','top-stepped-fir']+[f'{a}-{s}-{b}' for s in('round','blocky') for a,b in(('base','weighted'),('base','roots'),('shape','straight'),('shape','bend'),('shape','bough'))]
for w in want: im=Image.open(f'site-files/pictures/{w}.webp'); im.thumbnail((440,440)); im.save(f'site/pics/{w}.webp',quality=88)
print(os.path.getsize('site/data.json'),len(os.listdir('site/files')),len(want))
# bundle the print files: one pack for each fitted cup in each style, and one each for the shared parts
import zipfile,re,glob
shutil.rmtree('site/packs',ignore_errors=True); os.makedirs('site/packs'); G={}
for p in P:
    i=p['id']; k=re.sub(r'-case-.*','',i) if '-case-' in i else ('round-parts' if i.startswith('round') else 'blocky-parts' if i.startswith('blocky') else 'shared-parts'); G.setdefault(k,[]).append(i)
for k,ids in G.items():
    with zipfile.ZipFile(f'site/packs/{k}.zip','w',zipfile.ZIP_STORED) as z:
        for i in ids: z.write(f'site-files/3mf/{i}.3mf',i+'.3mf')
shutil.rmtree('site/files'); print(len(G),sorted(os.path.getsize(f)//1000 for f in glob.glob('site/packs/*')))
