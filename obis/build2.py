# Construit le catalogue v3 : zones mer/océan, filtre profondeur, noms FR et photos iNaturalist.
import json,glob,re,sys
OB='/tmp/obis2'
H='/mnt/project-files/nudidex/index.html'
d=json.load(open(f'{OB}/zones.json'));Z=list(d['zones'])
inat={}
for p in glob.glob(f'{OB}/inat*.json'):
    for r in json.load(open(p)).get('results',[]):
        t=r['taxon'];inat[t['name']]={'n':r['count'],'ph':t.get('default_photo'),'id':t['id']}
for p in glob.glob(f'{OB}/fr*.json'):
    for r in json.load(open(p)).get('results',[]):
        t=r['taxon']
        if t['name'] in inat and t.get('preferred_common_name'):inat[t['name']]['fr']=t['preferred_common_name']
extra=json.load(open(f'{OB}/extra_photos.json')) if glob.glob(f'{OB}/extra_photos.json') else {}
sh=set(d['depth']['shallow']);dp=set(d['depth']['deep'])
cur={}
src=open(sys.argv[1] if len(sys.argv)>1 else H).read()
for l in re.search(r"const RAW=`(.*?)`;",src,re.S).group(1).split('\n'):
    f=l.split('|')
    if f[10]!='gen':cur[f[1]]=f
allsp=set().union(*[set(v) for v in d['zones'].values()])
def keep(n):
    if n in cur:return True
    c=inat.get(n,{}).get('n',0)
    if n in dp and n not in sh and c<5:return False
    if c==0 and n not in sh:return False
    return True
sp=sorted(n for n in allsp if keep(n))|set() if False else sorted(set(n for n in allsp if keep(n))|set(cur))
rec={z:{n:v['r'] for n,v in d['zones'][z].items() if n in sp} for z in Z}
def tier(z):
    others={n for zz in Z if zz!=z for n in rec[zz]}
    multi=sorted(v for v in rec[z].values() if v>1);N=len(multi);out={}
    for n,r in rec[z].items():
        if r==1:out[n]='E' if n not in others else 'VR';continue
        below=sum(1 for v in multi if v<r);eq=sum(1 for v in multi if v==r)
        pr=(below+eq/2)/N;out[n]='C' if pr>=.60 else 'U' if pr>=.30 else 'R'
    return out
T={z:tier(z) for z in Z}
OLD={'med':'med','atl':'atl','red':'red','indo':'cor','phil':'cor','mal':'cor','thai':'and'}
ORD=['C','U','R','VR','E']
info={}
for z in Z:
    for n,v in d['zones'][z].items():info.setdefault(n,v)
def clean(s):return re.sub(r'[|`\n\r]','',s or '').replace('${','$ {')
lines=[];photos={};miss=[]
for n in sp:
    zt={z:f'{z}:{T[z][n]}:{rec[z][n]}' for z in Z if n in rec[z]}
    if n in cur:
        f=cur[n][:]
        for tok in f[11].split():
            k,v=tok.split(':')[:2];nz=OLD.get(k,k)
            if nz in zt:continue
            prev=zt.get(nz)
            if prev is None or ORD.index(v)<ORD.index(prev.split(':')[1]):zt[nz]=f'{nz}:{v}'
        f=f[:13]
    else:
        t=info[n];typ='d' if t['order']=='Doridida' else ('d' if t['fam'] in {'Tethydidae','Arminidae','Tritoniidae','Doridomorphidae','Dironidae'} else 'a')
        f=['o'+str(t['id']),n,clean(inat.get(n,{}).get('fr','')),t['fam'],'',typ,'','','','','gen','','']
    f[11]=' '.join(zt[z] for z in Z if z in zt)
    ph=(inat.get(n) or {}).get('ph') or {}
    if not ph.get('license_code'):ph=extra.get(n) or {}
    if ph.get('license_code') and ph.get('id'):
        photos[f[0]]=ph['id']
        f+= [f"{f[0]}.jpg",clean(f"{ph.get('attribution_name') or ''} · {ph['license_code'].upper().replace('CC-','CC ')} · iNaturalist")]
    else:
        f+=['',''];miss.append(n)
    lines.append('|'.join(f))
json.dump(photos,open(f'{OB}/photos.json','w'));json.dump([(n,inat.get(n,{}).get('id')) for n in miss],open(f'{OB}/miss.json','w'))
open(f'{OB}/raw3.txt','w').write('\n'.join(lines))
from collections import Counter
print('species',len(lines),'photos',len(photos),'miss',len(miss),'fr',sum(1 for l in lines if l.split('|')[2]))
for z in Z:print(z,len(rec[z]),dict(Counter(T[z].values())))
