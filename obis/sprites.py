# Regroupe les photos en planches (sprites) : vignettes 200x150 par 20, grandes 480x360 par 4.
import json,re,sys,os
from PIL import Image
RAW,PH,OUT,ZORDER=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4].split(',')
lines=open(RAW).read().split('\n')
ORD=['C','U','R','VR','E']
def key(l):
    f=l.split('|');toks=[t.split(':') for t in f[11].split()]
    best=max(toks,key=lambda t:int(t[2]) if len(t)>2 else 0)
    return (ZORDER.index(best[0]) if best[0] in ZORDER else 99, ORD.index(best[1]), (f[2] or f[1]).lower())
withph=sorted([l for l in lines if l.split('|')[13]],key=key)
os.makedirs(OUT,exist_ok=True)
def crop(im,w,h):
    W,H=im.size;r=w/h
    if W/H>r: nw=int(H*r);im=im.crop(((W-nw)//2,0,(W-nw)//2+nw,H))
    else: nh=int(W/r);im=im.crop((0,(H-nh)//2,W,(H-nh)//2+nh))
    return im.resize((w,h),Image.LANCZOS)
pos={}
TC,TR,TW,TH=5,4,200,150; MC,MR,MW,MH=2,2,480,360
tsheets=[withph[i:i+TC*TR] for i in range(0,len(withph),TC*TR)]
msheets=[withph[i:i+MC*MR] for i in range(0,len(withph),MC*MR)]
for si,group in enumerate(tsheets):
    sh=Image.new('RGB',(TC*TW,TR*TH),(8,54,79))
    for k,l in enumerate(group):
        f=l.split('|');im=Image.open(f'{PH}/{f[13]}').convert('RGB')
        sh.paste(crop(im,TW,TH),((k%TC)*TW,(k//TC)*TH));pos.setdefault(f[0],{})['t']=(si,k)
    sh.save(f'{OUT}/t{si}.jpg','JPEG',quality=70,optimize=True,progressive=True)
for si,group in enumerate(msheets):
    sh=Image.new('RGB',(MC*MW,MR*MH),(8,54,79))
    for k,l in enumerate(group):
        f=l.split('|');im=Image.open(f'{PH}/{f[13]}').convert('RGB')
        sh.paste(crop(im,MW,MH),((k%MC)*MW,(k//MC)*MH));pos[f[0]]['m']=(si,k)
    sh.save(f'{OUT}/m{si}.jpg','JPEG',quality=72,optimize=True,progressive=True)
out=[]
for l in lines:
    f=l.split('|')
    if f[13]:p=pos[f[0]];f[13]=f"{p['t'][0]}.{p['t'][1]}.{p['m'][0]}.{p['m'][1]}"
    out.append('|'.join(f))
open(sys.argv[5],'w').write('\n'.join(out))
print(len(tsheets),len(msheets))
