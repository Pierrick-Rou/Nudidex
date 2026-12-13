# Espèces de nudibranches observées par pays (iNaturalist, observations de qualité recherche).
import json,time,urllib.request,urllib.parse,sys,os
C=[('fr','France','France'),('es','Spain','Espagne'),('pt','Portugal','Portugal'),('it','Italy','Italie'),('gr','Greece','Grèce'),('hr','Croatia','Croatie'),('mt','Malta','Malte'),('tr','Turkey','Turquie'),('cy','Cyprus','Chypre'),
('gb','United Kingdom','Royaume-Uni'),('ie','Ireland','Irlande'),('no','Norway','Norvège'),('ma','Morocco','Maroc'),
('eg','Egypt','Égypte'),('sa','Saudi Arabia','Arabie saoudite'),('jo','Jordan','Jordanie'),('il','Israel','Israël'),('sd','Sudan','Soudan'),
('mv','Maldives','Maldives'),('sc','Seychelles','Seychelles'),('mu','Mauritius','Maurice'),('re','Réunion','La Réunion'),('yt','Mayotte','Mayotte'),('mg','Madagascar','Madagascar'),('mz','Mozambique','Mozambique'),('za','South Africa','Afrique du Sud'),('ke','Kenya','Kenya'),('tz','Tanzania','Tanzanie'),('om','Oman','Oman'),('ae','United Arab Emirates','Émirats arabes unis'),('lk','Sri Lanka','Sri Lanka'),('in','India','Inde'),
('th','Thailand','Thaïlande'),('mm','Myanmar','Myanmar'),('vn','Vietnam','Viêt Nam'),('my','Malaysia','Malaisie'),('ph','Philippines','Philippines'),('id','Indonesia','Indonésie'),('tl','Timor-Leste','Timor oriental'),('pg','Papua New Guinea','Papouasie-Nouvelle-Guinée'),('sb','Solomon Islands','Îles Salomon'),
('au','Australia','Australie'),('nc','New Caledonia','Nouvelle-Calédonie'),('jp','Japan','Japon'),('tw','Taiwan','Taïwan'),('kr','South Korea','Corée du Sud'),('cn','China','Chine'),
('fj','Fiji','Fidji'),('pf','French Polynesia','Polynésie française'),('vu','Vanuatu','Vanuatu'),('ws','Samoa','Samoa'),('to','Tonga','Tonga'),('ck','Cook Islands','Îles Cook'),('nz','New Zealand','Nouvelle-Zélande'),('pw','Palau','Palaos'),('fm','Micronesia','Micronésie'),('gu','Guam','Guam'),
('mx','Mexico','Mexique'),('bz','Belize','Belize'),('hn','Honduras','Honduras'),('cu','Cuba','Cuba'),('bs','Bahamas','Bahamas'),('do','Dominican Republic','République dominicaine'),('gp','Guadeloupe','Guadeloupe'),('mq','Martinique','Martinique'),('bq','Bonaire','Bonaire'),('cw','Curaçao','Curaçao'),('aw','Aruba','Aruba'),('cr','Costa Rica','Costa Rica'),('pa','Panama','Panama'),('co','Colombia','Colombie'),('jm','Jamaica','Jamaïque'),('ky','Cayman Islands','Îles Caïmans'),('us','United States','États-Unis'),('br','Brazil','Brésil'),
]
UA={'User-Agent':'nudidex-build/1.0'}
def get(u):
    for t in range(4):
        try:return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
        except Exception as e:print('retry',u,e,file=sys.stderr);time.sleep(5)
out=json.load(open(sys.argv[1])) if os.path.exists(sys.argv[1]) else {}
for code,en,fr in C:
    if code in out:continue
    r=get('https://api.inaturalist.org/v1/places/autocomplete?per_page=20&q='+urllib.parse.quote(en))
    cand=[p for p in r['results'] if p.get('admin_level') in (0,) ] or [p for p in r['results'] if p.get('admin_level') in (10,)]
    cand=[p for p in cand if p['name'].lower()==en.lower() or p['display_name'].lower().startswith(en.lower())] or cand
    if not cand:print('NO PLACE',en);continue
    pl=cand[0];sp={};page=1
    while True:
        d=get(f'https://api.inaturalist.org/v1/observations/species_counts?taxon_id=47113&place_id={pl["id"]}&quality_grade=research&per_page=500&page={page}')
        for x in d['results']:sp[x['taxon']['name']]=x['count']
        if page*500>=d['total_results']:break
        page+=1;time.sleep(1)
    out[code]={'fr':fr,'place':pl['id'],'pname':pl['display_name'],'sp':sp}
    print(code,pl['display_name'],len(sp),flush=True)
    json.dump(out,open(sys.argv[1],'w'))
    time.sleep(1)
