import collections as C, json, zipfile, pathlib, sys, csv
base=pathlib.Path(sys.argv[1])
writer=csv.writer(sys.stdout);writer.writerow(['format','group','label','runs','balls','dismissals','zero_batter_runs','fours','sixes','innings'])
for fmt,fn in [('IPL','ipl_json.zip'),('T20I','t20s_male_json.zip'),('ODI','odis_male_json.zip'),('Test','tests_male_json.zip')]:
 z=zipfile.ZipFile(base/fn); agg=C.defaultdict(lambda:[0]*7); dates=[]; last=[]; names=set()
 for f in z.namelist():
  if not f.endswith('.json'):continue
  m=json.loads(z.read(f)); info=m['info']; date=info['dates'][0]; dates.append(date)
  if 'RR Pant' not in info['registry']['people']:continue
  names.add(info['registry']['people']['RR Pant']);last.append(date)
  for i in m['innings']:
   if i.get('super_over'):continue
   if 'RR Pant' not in info.get('players',{}).get(i['team'],[]):continue
   year=date[:4]; period='2016–19' if year<'2020' else '2020–22' if year<'2023' else '2024' if year=='2024' else '2025–26'
   entry=None; order=[]; innings=False
   for over in i['overs']:
    ov=over['over'];phase='1–6' if ov<6 else '7–15' if ov<15 else '16–20'
    for d in over['deliveries']:
     for nm in [d['batter'],d['non_striker']]:
      if nm not in order:order.append(nm)
     if 'RR Pant' in [d['batter'],d['non_striker']] and entry is None:entry=phase
     out=any(w['player_out']=='RR Pant' and w['kind'] not in ('retired hurt','obstructing the field','retired not out') for w in d.get('wickets',[]))
     if d['batter']!='RR Pant' and not out:continue
     batter=d['batter']=='RR Pant'; ball=batter and 'wides' not in d.get('extras',{});r=d['runs']['batter'] if batter else 0
     keys=[('all','all'),('year',year),('period',period),('entry',entry),('slot',str(order.index('RR Pant')+1)),('period_phase',period+' / '+phase)]
     for k in keys:
      a=agg[k];a[0]+=r;a[1]+=ball;a[2]+=out;a[3]+=ball and r==0;a[4]+=r==4 and not d['runs'].get('non_boundary',False);a[5]+=r==6 and not d['runs'].get('non_boundary',False)
      if not innings and k[0]!='period_phase':a[6]+=1
     innings=True
 print(fmt,len(dates),max(dates),max(last) if last else '',names,file=sys.stderr)
 for k,a in sorted(agg.items()):
  if fmt in ('ODI','Test') and k[0] in ('entry','period_phase'):continue
  writer.writerow([fmt,*k,*a])
