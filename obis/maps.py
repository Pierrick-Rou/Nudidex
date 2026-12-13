# Génère une carte SVG par zone (terres Natural Earth 50m via world-atlas, zone surlignée).
import json,sys
from shapely.geometry import Polygon,MultiPolygon,box,shape
from shapely.ops import unary_union
from shapely import affinity
from shapely.wkt import loads
topo=json.load(open(sys.argv[1]))
sc,tr=topo['transform']['scale'],topo['transform']['translate']
arcs=[]
for a in topo['arcs']:
    x=y=0;pts=[]
    for dx,dy in a:x+=dx;y+=dy;pts.append((x*sc[0]+tr[0],y*sc[1]+tr[1]))
    arcs.append(pts)
def ring(ids):
    out=[]
    for i in ids:
        p=arcs[i] if i>=0 else arcs[~i][::-1]
        out.extend(p if not out else p[1:])
    # déroule les longitudes pour éviter les traits à travers la carte à ±180°
    r=[out[0]]
    for x,y in out[1:]:
        px=r[-1][0]
        while x-px>180:x-=360
        while px-x>180:x+=360
        r.append((x,y))
    return r
polys=[]
for g in topo['objects']['land']['geometries']:
    ps=g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]
    for p in ps:
        try:polys.append(Polygon(ring(p[0]),[ring(h) for h in p[1:]]).buffer(0))
        except Exception:pass
land=unary_union(polys)
land=unary_union([land,affinity.translate(land,360,0),affinity.translate(land,-360,0)]).intersection(box(-180,-90,180,90))
land_e=unary_union([land,affinity.translate(land,360,0)])  # pour le Pacifique
Z={
 'med':'POLYGON((-6 30,36.5 30,36.5 41,27 41,27 46,-6 46,-6 43,-1.5 43.3,-6 36,-6 30))',
 'atl':'POLYGON((-20 27,-5 27,-5 36,-1.5 43.3,2 51,10 54,10 62,-20 62,-20 27))',
 'red':'POLYGON((32 30,35.5 30,43.6 12.3,43.3 12.6,38 15,32.5 22,32 30))',
 'ind':'POLYGON((32 -35,115 -35,114 -9,105 -7,95 5,82 10,80 20,60 26,51 12,43.5 12.5,32 -5,32 -35))',
 'and':'POLYGON((92 5,99.5 5,99.5 17,92 17,92 5))',
 'scs':'POLYGON((99.5 0,109 0,117 7,120 12,121 22,105 22,99.5 14,99.5 0))',
 'cor':'POLYGON((114.4 -11,155 -11,155 -1,135 3,128 20,119 20,116.5 7,114.4 -3,114.4 -11))',
 'gbr':'POLYGON((142 -30,160 -30,160 -11,142 -11,142 -30))',
 'jap':'POLYGON((121 22,146 22,146 46,128 46,121 30,121 22))',
 'pac':'POLYGON((160 -30,230 -30,230 -5,160 -5,160 -30))',
 'car':'POLYGON((-90 8,-59 8,-59 27,-90 27,-90 8))',
}
def path(geom,x0,y1,k,tol):
    geom=geom.simplify(tol,preserve_topology=True)
    gs=getattr(geom,'geoms',[geom]);d=[]
    for g in gs:
        if g.is_empty or g.geom_type!='Polygon':continue
        for r in [g.exterior,*g.interiors]:
            c=list(r.coords)
            if len(c)<4:continue
            d.append('M'+'L'.join(f'{(x-x0)*k:.1f},{(y1-y)*k:.1f}' for x,y in c)+'Z')
    return ''.join(d)
out={}
W=400
for z,w in Z.items():
    zp=loads(w);minx,miny,maxx,maxy=zp.bounds
    mx=(maxx-minx)*.12;my=(maxy-miny)*.12
    minx-=mx;maxx+=mx;miny-=my;maxy+=my
    # ratio 4:3 minimum
    cx,cy=(minx+maxx)/2,(miny+maxy)/2;w_=maxx-minx;h_=maxy-miny
    if w_/h_<4/3:w_=h_*4/3
    else:h_=w_*3/4
    minx,maxx,miny,maxy=cx-w_/2,cx+w_/2,cy-h_/2,cy+h_/2
    k=W/w_;H=round(h_*k)
    L=(land_e if z=='pac' else land).intersection(box(minx,miny,maxx,maxy))
    out[z]={'w':W,'h':H,'land':path(L,minx,maxy,k,w_/700),'zone':path(zp,minx,maxy,k,0)}
# monde
k=W/360;H=round(150*k)
L=land.intersection(box(-180,-60,180,90))
zs=''.join(path(loads(w).intersection(box(-180,-60,180,90)) if z!='pac' else unary_union([loads(w).intersection(box(160,-60,180,90)),affinity.translate(loads(w),-360,0).intersection(box(-180,-60,-130,90))]),-180,90,k,0) for z,w in Z.items())
out['all']={'w':W,'h':H,'land':path(L,-180,90,k,0.5),'zone':zs}
json.dump(out,open(sys.argv[2],'w'),separators=(',',':'))
print({z:len(v['land']) for z,v in out.items()})
