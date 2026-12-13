# Télécharge et réduit les photos iNaturalist (open data S3) en JPEG 400 px.
import json,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
OB,DL,OUT=sys.argv[1:4]
photos=json.load(open(f'{OB}/photos.json'))
def one(item):
    sid,pid=item;dst=f'{OUT}/{sid}.jpg'
    if os.path.exists(dst):return 'skip'
    for ext in ('jpg','jpeg','png','JPG'):
        tmp=f'{DL}/{sid}.{ext}'
        r=subprocess.run(['curl','-s','-f','-m','60','-o',tmp,f'https://inaturalist-open-data.s3.amazonaws.com/photos/{pid}/medium.{ext}'])
        if r.returncode==0 and os.path.getsize(tmp)>500:
            try:
                im=Image.open(tmp).convert('RGB');im.thumbnail((400,400));im.save(dst,'JPEG',quality=72,optimize=True,progressive=True);return 'ok'
            except Exception:return 'bad'
    return 'fail'
from collections import Counter
with ThreadPoolExecutor(8) as ex:print(Counter(ex.map(one,photos.items())))
