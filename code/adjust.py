import collections as C, json, zipfile, pathlib, sys, csv
p=pathlib.Path(sys.argv[1]); A=C.defaultdict(lambda:[0,0,0,0]); pant='919a3be2'; P=C.defaultdict(lambda:[0,0,0,0]); peers=C.defaultdict(lambda:[0,0,0,0])
for filename,fmt in [('ipl_json.zip','IPL'),('t20s_male_json.zip','T20I')]:
 with zipfile.ZipFile(p/filename) as z:
  for f in z.namelist():
   if not f.endswith('.json'):continue
   m=json.loads(z.read(f)); info=m['info']; yr=int(info['dates'][0][:4]); ids=info['registry']['people']
   if yr<2016:continue
   # same Indian national team comparison for T20I
   for inn in m['innings']:
    if inn.get('super_over') or fmt=='T20I' and inn['team']!='India':continue
    order=[]
    for over in inn['overs']:
     phase=0 if over['over']<6 else 1 if over['over']<15 else 2
     for d in over['deliveries']:
      for nm in (d['batter'],d['non_striker']):
       if nm not in order:order.append(nm)
      nm=d['batter']; slot=order.index(nm)+1; group='1–2' if slot<=2 else '3–5' if slot<=5 else '6+'
      if 'wides' in d.get('extras',{}):continue
      r=d['runs']['batter']; w=any(x['player_out']==nm and x['kind']!='retired hurt' for x in d.get('wickets',[]))
      key=fmt,yr,phase,group
      a=(P if ids[nm]==pant else A)[key]
      a[0]+=r;a[1]+=1;a[2]+=r==0;a[3]+=w
      if 2025<=yr<=2026 and fmt=='IPL' and group=='3–5':
       a=peers[nm];a[0]+=r;a[1]+=1;a[2]+=r==0;a[3]+=w
 result=C.defaultdict(lambda:[0,0,0,0,0,0])
 for (fm,yr,phase,group), (r,b,d,w) in sorted(P.items()):
  a=A[(fm,yr,phase,group)]
  if not a[1]: raise ValueError('Empty baseline')
  period='2016–19' if yr<=2019 else '2020–22' if yr<=2022 else '2024' if yr==2024 else '2025–26'
  for k in [(fm,period,'all'),(fm,period,str(phase))]:
   v=result[k];v[0]+=r;v[1]+=b;v[2]+=d;v[3]+=w;v[4]+=b*a[0]/a[1];v[5]+=b*a[2]/a[1]
writer=csv.writer(sys.stdout)
writer.writerow(['format','era','phase','runs','balls','zero_batter_runs','striker_dismissals','expected_runs','expected_zero_batter_runs'])
for k,v in sorted(result.items()):writer.writerow([*k,*v[:4],round(v[4],8),round(v[5],8)])
with open(sys.argv[2],'w',newline='') as fp:
 writer=csv.writer(fp);writer.writerow(['player','runs','balls','zero_batter_runs','striker_dismissals'])
 for nm,v in sorted(peers.items()):
  if v[1]>=200:writer.writerow([nm,*v])
