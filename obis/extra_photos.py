# Cherche une photo sous licence Creative Commons pour les espèces dont la photo par défaut iNaturalist n'est pas libre.
import json,subprocess,time,sys
OB=sys.argv[1]
miss=json.load(open(f'{OB}/miss.json'));out={}
for n,tid in miss:
    if not tid:continue
    url=f'https://api.inaturalist.org/v1/observations?taxon_id={tid}&photo_license=cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa,cc-by-nd,cc-by-nc-nd,cc0&quality_grade=research&order_by=votes&per_page=1'
    r=subprocess.run(['curl','-s','-m','60',url],capture_output=True,text=True)
    try:
        res=json.loads(r.stdout)['results']
        for o in res:
            for p in o.get('photos',[]):
                if p.get('license_code'):
                    out[n]={'id':p['id'],'license_code':p['license_code'],'attribution_name':(o.get('user') or {}).get('name') or (o.get('user') or {}).get('login')};break
            break
    except Exception as e:print('err',n,file=sys.stderr)
    time.sleep(1.1)
json.dump(out,open(f'{OB}/extra_photos.json','w'));print(len(out))
