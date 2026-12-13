import json,re,os
H='/mnt/project-files/nudidex/index.html'
h=open(H).read()
raw=re.search(r"const RAW=`(.*?)`;",h,re.S).group(1).split('\n')
cur={}
for l in raw:
    f=l.split('|'); cur[f[1]]=f
Z={'med':[40026,34279,34280,84,228,122,46,153],'atl':[86,229],'red':[34264,63,121,210,40033,10256,231],
   'indo':[115,40038],'phil':[191],'mal':[140],'thai':[238,34334,40035]}
fn={40026:'med',86:'atl',34264:'red',115:'indo',191:'phil',140:'mal',238:'thai'}
tax={}; rec={z:{} for z in Z}
for z,areas in Z.items():
    for a in areas:
        p=f'/tmp/obis/{fn[a]}.json' if a in fn else f'/tmp/obis/a{a}.json'
        for t in json.load(open(p))['results']+json.load(open(f'/tmp/obis/d{a}.json'))['results']:
            if t.get('taxonRank')!='Species' or t.get('taxonomicStatus','accepted')!='accepted': continue
            n=t['scientificName']; tax[n]=t
            rec[z][n]=max(rec[z].get(n,0),t['records'])
def tier(z):
    others={n for zz in Z if zz!=z for n in rec[zz]}
    multi=sorted(v for v in rec[z].values() if v>1); N=len(multi); out={}
    for n,r in rec[z].items():
        if r==1: out[n]='E' if n not in others else 'VR'; continue
        below=sum(1 for v in multi if v<r); eq=sum(1 for v in multi if v==r)
        pr=(below+eq/2)/N
        out[n]='C' if pr>=.60 else 'U' if pr>=.30 else 'R'
    return out
T={z:tier(z) for z in Z}
DORID={'Tethydidae','Arminidae','Tritoniidae','Doridomorphidae','Dironidae'}
lines=[];stats={'cur':0,'cur_obis':0,'new':0}
names=set(cur)|set(tax)
for n in sorted(names):
    zt={}
    for z in Z:
        if n in rec[z]: zt[z]=f'{z}:{T[z][n]}:{rec[z][n]}'
    if n in cur:
        f=cur[n][:]; old=dict(x.split(':')[:2] for x in f[11].split())
        for z,v in old.items():
            if z not in zt: zt[z]=f'{z}:{v}'
        f[11]=' '.join(zt[z] for z in Z if z in zt)
        stats['cur']+=1; stats['cur_obis']+= any(n in rec[z] for z in Z)
        lines.append('|'.join(f))
    else:
        t=tax[n]
        typ='d' if t.get('order')=='Doridida' or 'Doridina' in (t.get('suborder') or '') or t.get('family') in DORID else 'a'
        if t.get('suborder') is None and t.get('family') is None: typ='d'
        fam=t.get('family') or ''
        lines.append('|'.join(['o'+str(t['taxonID']),n,'',fam,'',typ,'','','','','gen',' '.join(zt[z] for z in Z if z in zt),'']))
        stats['new']+=1
print(stats,len(lines))
from collections import Counter
for z in Z: print(z,len(rec[z]),Counter(T[z].values()))
open('/tmp/build/raw.txt','w').write('\n'.join(lines))
