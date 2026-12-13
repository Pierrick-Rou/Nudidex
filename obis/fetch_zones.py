# Récupère les nudibranches (Nudibranchia 1762 + Doridida 1829294) par zone (mer/océan) depuis OBIS.
import json,subprocess,urllib.parse,os,sys
OUT=sys.argv[1]
TAXA=[1762,1829294]
ZONES={
 'med':{'areas':[40026,34279,34280,84,228,122,46,153]},
 'atl':{'wkt':'POLYGON((-20 27,-5 27,-5 36,-1.5 43.3,2 51,10 54,10 62,-20 62,-20 27))'},
 'red':{'areas':[34264,63,121,210,40033,10256,231]},
 'ind':{'wkt':'POLYGON((32 -35,115 -35,114 -9,105 -7,95 5,82 10,80 20,60 26,51 12,43.5 12.5,32 -5,32 -35))'},
 'and':{'wkt':'POLYGON((92 5,99.5 5,99.5 17,92 17,92 5))'},
 'scs':{'wkt':'POLYGON((99.5 0,109 0,117 7,120 12,121 22,105 22,99.5 14,99.5 0))'},
 'cor':{'wkt':'POLYGON((114.4 -11,155 -11,155 -1,135 3,128 20,119 20,116.5 7,114.4 -3,114.4 -11))'},
 'gbr':{'wkt':'POLYGON((142 -30,160 -30,160 -11,142 -11,142 -30))'},
 'jap':{'wkt':'POLYGON((121 22,146 22,146 46,128 46,121 30,121 22))'},
 'pac':{'wkt':'MULTIPOLYGON(((160 -30,180 -30,180 -5,160 -5,160 -30)),((-180 -30,-130 -30,-130 -5,-180 -5,-180 -30)))'},
 'car':{'wkt':'POLYGON((-90 8,-59 8,-59 27,-90 27,-90 8))'},
}
def get(params):
    url='https://api.obis.org/v3/checklist?'+urllib.parse.urlencode(params)
    r=subprocess.run(['curl','-s','-m','300',url],capture_output=True,text=True)
    return json.loads(r.stdout)['results']
res={}
for z,c in ZONES.items():
    rec={}
    queries=[{'areaid':a} for a in c.get('areas',[])] or [{'geometry':c['wkt']}]
    for q in queries:
        for t in TAXA:
            for x in get({**q,'taxonid':t,'size':5000}):
                if x.get('taxonRank')!='Species' or x.get('taxonomicStatus')!='accepted':continue
                n=x['scientificName'];o=rec.setdefault(n,{'id':x['taxonID'],'fam':x.get('family') or '','order':x.get('order'),'r':0})
                o['r']=max(o['r'],x['records'])
    res[z]=rec;print(z,len(rec),flush=True)
dep={}
for k,p in (('shallow',{'enddepth':40}),('deep',{'startdepth':60})):
    s=set()
    for t in TAXA:
        for x in get({**p,'taxonid':t,'size':10000}):
            if x.get('taxonRank')=='Species':s.add(x['scientificName'])
    dep[k]=sorted(s);print(k,len(s),flush=True)
json.dump({'zones':res,'depth':dep},open(OUT,'w'))
