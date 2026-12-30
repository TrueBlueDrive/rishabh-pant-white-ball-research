#!/usr/bin/env python3
"""Original CricketDream match-level batting pace and outcomes.
Reads the same four input archives as the original articles; no upstream ball records redistributed.
Usage python3 match-impact.py <archive-directory> <output-directory> <pant|rahul>
"""
import collections as C,csv,json,zipfile,pathlib,sys,hashlib
from fractions import Fraction as F
BASE=pathlib.Path(sys.argv[1]);OUT=pathlib.Path(sys.argv[2]);PLAYER=sys.argv[3]
PLAYER_ID={'pant':'919a3be2','rahul':'b17e2f24'}[PLAYER]
formats={'IPL':'ipl_json.zip','T20I':'t20s_male_json.zip','ODI':'odis_male_json.zip','Test':'tests_male_json.zip'}
match_rows=[]; cells=C.defaultdict(lambda:[0,0]); played={}
def phase(fmt,over):
    return (0 if over<10 else 1 if over<40 else 2) if fmt=='ODI' else (0 if over<6 else 1 if over<15 else 2)
for fmt,filename in formats.items():
    with zipfile.ZipFile(BASE/filename) as archive:
        for name in sorted(archive.namelist()):
            if not name.endswith('.json'):continue
            m=json.loads(archive.read(name));info=m['info'];ids=info['registry']['people'];date=info['dates'][0];year=int(date[:4])
            if year>2026:continue
            ident=pathlib.Path(name).stem;team=next((team for team,names in info.get('players',{}).items() if PLAYER_ID in [ids[n] for n in names]),None)
            if team:
                assert len(info['teams'])==2
                opponent=next(t for t in info['teams'] if t!=team);outcome=info['outcome'];winner=outcome.get('winner')
                # Explicit official winner, including eliminator matches; otherwise preserve tie/draw/no-result.
                if not winner and outcome.get('eliminator') in info['teams']:winner=outcome['eliminator']
                result=('win' if winner==team else 'loss') if winner else outcome.get('result','unknown')
                pom=info.get('player_of_match');award='unknown' if pom is None else ('yes' if any(ids[n]==PLAYER_ID for n in pom) else 'no')
                row={'format':fmt,'season':year,'match_id':ident,'date':date,'team':team,'opponent':opponent,'result':result,'method':outcome.get('method',''),'award':award,'innings':0,'runs':0,'balls':0,'outs':0,'first10_runs':0,'first10_balls':0,'stratum':C.Counter(),'max_innings_runs':0}
            else:row=None
            for inn in m['innings']:
                if inn.get('super_over'):continue
                # International benchmark = other India batters, as in original T20I comparison.
                comparable=fmt!='Test' and (fmt=='IPL' or inn['team']=='India')
                order=[];p_runs=p_balls=p_outs=first_r=first_b=0;target_seen=False
                for over in inn['overs']:
                    ph=phase(fmt,over['over'])
                    for d in over['deliveries']:
                        for p in [d['batter'],d['non_striker']]:
                            if p not in order:order.append(p)
                        who=ids[d['batter']];slot=order.index(d['batter']);group=0 if slot<2 else 1 if slot<5 else 2
                        target_seen|=any(ids[p]==PLAYER_ID for p in (d['batter'],d['non_striker']))
                        if row and inn['team']==team:
                            p_outs+=sum(ids[w['player_out']]==PLAYER_ID and w['kind'] not in ('retired hurt','retired not out') for w in d.get('wickets',[]))
                        if 'wides' in d.get('extras',{}):continue
                        runs=d['runs']['batter'];key=(fmt,year,ph,group)
                        if who==PLAYER_ID:
                            assert row and inn['team']==team
                            p_runs+=runs;p_balls+=1
                            if p_balls<=10:first_r+=runs;first_b+=1
                            if comparable:row['stratum'][key]+=1
                        elif comparable:cells[key][0]+=runs;cells[key][1]+=1
                if row and inn['team']==team and target_seen:
                    row['innings']+=1;row['runs']+=p_runs;row['balls']+=p_balls;row['outs']+=p_outs;row['first10_runs']+=first_r;row['first10_balls']+=first_b;row['max_innings_runs']=max(row['max_innings_runs'],p_runs)
            if row:
                assert row['innings']<=2
                match_rows.append(row)
# Expected runs are exact fractions, rounded only at export. A match with an empty comparison cell is not scored; do not invent a fallback.
for row in match_rows:
    if row['format']!='Test' and row['balls']:
        assert sum(row['stratum'].values())==row['balls']
        row['unmatched_balls']=sum(n for k,n in row['stratum'].items() if not cells[k][1])
        if row['unmatched_balls']:
            row['expected_runs']=row['surplus_runs']=None;row['high_surplus']=None
            print('UNMATCHED',row['format'],row['date'],row['match_id'],row['unmatched_balls'],file=sys.stderr)
        else:
            expected=sum((F(cells[k][0]*n,cells[k][1]) for k,n in row['stratum'].items()),F(0))
            row['expected_runs']=expected;row['surplus_runs']=row['runs']-expected
            row['high_surplus']=row['surplus_runs']>=10
    else:row['unmatched_balls']=None;row['expected_runs']=row['surplus_runs']=None;row['high_surplus']=None
    del row['stratum']
# One match per archive identifier. Every innings belongs to exactly one match record.
assert len({(r['format'],r['match_id']) for r in match_rows})==len(match_rows)
match_rows.sort(key=lambda r:(r['format'],r['date'],r['match_id']))
def aggregate(rows):
    batted=[r for r in rows if r['innings']]
    decided=[r for r in rows if r['result'] in ('win','loss')]
    d_batted=[r for r in decided if r['innings']]
    good=[r for r in d_batted if r['high_surplus'] is True]
    lower=[r for r in d_batted if r['high_surplus'] is False]
    scored=[r for r in rows if r['expected_runs'] is not None]
    expected=[r['expected_runs'] for r in scored]
    return dict(matches=len(rows),bat_matches=len(batted),innings=sum(r['innings'] for r in rows),wins=sum(r['result']=='win' for r in rows),losses=sum(r['result']=='loss' for r in rows),other=sum(r['result'] not in ('win','loss') for r in rows),runs=sum(r['runs'] for r in rows),balls=sum(r['balls'] for r in rows),outs=sum(r['outs'] for r in rows),first10_runs=sum(r['first10_runs'] for r in rows),first10_balls=sum(r['first10_balls'] for r in rows),awards=sum(r['award']=='yes' for r in rows),award_unknown=sum(r['award']=='unknown' for r in rows),impact_matches=len(scored),impact_runs=sum(r['runs'] for r in scored),impact_balls=sum(r['balls'] for r in scored),unmatched_balls=sum(r['unmatched_balls'] or 0 for r in rows),expected_runs=sum(expected,F(0)) if expected else None,surplus_runs=sum((r['surplus_runs'] for r in rows if r['surplus_runs'] is not None),F(0)) if expected else None,high_decided=len(good),high_wins=sum(r['result']=='win' for r in good),lower_decided=len(lower),lower_wins=sum(r['result']=='win' for r in lower),won_bat_inns=sum(r['innings'] for r in rows if r['result']=='win'),won_runs=sum(r['runs'] for r in rows if r['result']=='win'),won_balls=sum(r['balls'] for r in rows if r['result']=='win'),lost_bat_inns=sum(r['innings'] for r in rows if r['result']=='loss'),lost_runs=sum(r['runs'] for r in rows if r['result']=='loss'),lost_balls=sum(r['balls'] for r in rows if r['result']=='loss'))
summary=[]
for fmt in formats:
    items=[r for r in match_rows if r['format']==fmt]
    for year in sorted({r['season'] for r in items}):summary.append(dict(format=fmt,season=str(year),**aggregate([r for r in items if r['season']==year])))
    summary.append(dict(format=fmt,season='career',**aggregate(items)))
def serialize(v):
    return float(round(v,8)) if isinstance(v,F) else v
def clean(rows):return [{k:serialize(v) for k,v in r.items()} for r in rows]
OUT.mkdir(parents=True,exist_ok=True)
for name,rows in [('match-impact',clean(match_rows)),('season-impact',clean(summary))]:
    with (OUT/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (OUT/(name+'.json')).write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':'))+'\n')
for s in summary:
    if s['format']=='IPL' or s['season']=='career':print(s)
