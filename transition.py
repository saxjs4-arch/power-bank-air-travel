"""How the start of checks changes the emissions threshold for power bank sharing,
and where household savings from a transition come from.
Run after calculate.py and model_to_plots.py, or use reproduce.py.
Unless specified, amounts are in yuan, time in months and emissions in kg CO2e.
"""
from pathlib import Path
import csv, math
import numpy as np
import model as md
import calculate as c
from model_to_plots import HEADERS, save as panel
base=Path(__file__).resolve().parent
data=base/'Data'
dest=data/'transition'
dest.mkdir(exist_ok=True)
MONTHS=range(28)

def read(n,folder=data):
    with (folder/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(n,rows):
    with (dest/(n+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def eq(x,y,eps=2e-8):
    assert math.isclose(float(x),float(y),abs_tol=eps,rel_tol=1e-10),(x,y)
z=c.stock(md.Model())
md.ModelRef=z
M=md.PEOPLE*md.CARRY
N,EF,E=md.N,md.EF,c.E
def outlay(ports):
    return ports*6840*(1000+10*(30+8.76*(20*.30+.042*.70)*.80))
def sim(mod,g):
    # full* follow ten years from the start of checks. price and kg stop in March 2037.
    a,path=c.simulate(mod,g,120+g)
    return dict(early=a['early_per100']/100,fullprice=a['extra_cny'],fullkg=a['kg_CO2e'],price=c.cash(path[:120]),kg=path[119]*E,path=path)
v=[sim(z,g) for g in MONTHS]
for r in read('Table1_fixed'):
    s=v[int(r['gap_months'])]
    for a,b in [('early_per100',100*s['early']),('full10_cny',s['fullprice']),('full10_kg',s['fullkg']),('kg_CO2e',s['kg']),('extra_cny',s['price'])]:
        eq(r[a],b)
def service(plan='constant',g=0,W=10,life=3):
    """Ten years of sharing that starts with the checks, g months after April 2027."""
    s=md.supply(mode=plan,start_year=g/12,months=life*12,standby=W)
    cabyrs=sum(r['cabinets'] for r in s['rows'])
    standby=cabyrs*W*8.76*EF
    hardware=s['buys']*E
    return dict(bought=s['buys'],cabinet_years=cabyrs,orders=s['orders'],power_kg=standby,device_kg=hardware,
                shared_kg=hardware+standby,loan_bill=s['total']-outlay(22),total_bill=s['total'])
fix=service()
for row in read('F3_plans'):
    h=service(row['plan'])
    for a,b in [('total_cny','total_bill'),('devices','bought'),('cabinet_years','cabinet_years'),('orders','orders')]:eq(row[a],h[b])
for row in read('F3_carbon'):
    if float(row['W'])==10 and int(row['life'])==3:
        eq(row['required_displacement_pct'],service(row['plan'])['shared_kg']*100/(v[0]['fullkg']*M))

def networks():
    """Share of net additional household purchases that sharing must prevent, by start date."""
    timing=[];plans=[];power=[]
    for g,s in enumerate(v):
        m=s['fullkg']*M
        h=s['fullprice']*M
        timing.append(dict(gap=g,start=c.date(g),early_pct=s['early']*100,common_billion=s['price']*M/1e9,common_tonnes=s['kg']*M/1e3,
            full10_billion=h/1e9,full10_tonnes=m/1e3,shared_tonnes=fix['shared_kg']/1e3,avoid_pct=100*fix['shared_kg']/m,
            both_budget_pct=100*fix['total_bill']/h))
        for name in ('constant','orders_only','scale_down'):
            a=fix if name=='constant' else service(name,g)
            plans.append(dict(gap=g,plan=name,**a,avoid_pct=100*a['shared_kg']/m,both_budget_pct=100*a['total_bill']/h))
        for W in (5,10,15):
            for life in (3,5):
                a=service(W=W,life=life)
                power.append(dict(gap=g,W=W,life=life,shared_tonnes=a['shared_kg']/1e3,avoid_pct=100*a['shared_kg']/m))
    save('timing',timing);save('networks',plans);save('standby',power)
    for r in read('S_periods'):
        if r['stock']=='from_aug23' and r['plan']=='constant' and r['timing']=='ten_years':
            eq(r['service_pct'],timing[12*(int(r['opening'])-2027)]['both_budget_pct'])
    grid=[]
    for L in [3,4,5,6,7]:
        for k in [2,3,5]:
            ref=c.stock(md.Model(L,k))
            for g in MONTHS:
                t=sim(ref,g)['fullkg']*M
                grid.append(dict(L=L,k=k,gap=g,household_tonnes=t/1000,avoid_pct=100*fix['shared_kg']/t))
    save('lifetimes',grid)
    for g in (0,6,12,24):
        a=[r['avoid_pct'] for r in grid if r['gap']==g]
        print('months, lifetime scenarios above 100%, min, max',g,sum(j>100 for j in a),round(min(a),1),round(max(a),1))

def savings():
    """Split savings through March 2037 into fewer purchases and later purchases at lower prices."""
    prices=[]
    for g in MONTHS[1:]:
        move=v[0]['path'][:120]-v[g]['path'][:120]
        for anchor,hl in [(181,2),(199,2),(269,1),(269,2),(269,5),(350,2),(399,2)]:
            p=c.price(120,anchor,hl)
            total=c.cash(move,anchor,hl)
            term=p[-1]*move[-1]
            timing=(p[:-1]-p[1:])@move[:-1]
            eq(term+timing,total)
            prices.append(dict(gap=g,anchor=anchor,half=hl,price_first=p[0],price_final=p[-1],mean_saving=total,
                volume_at_last_price=term,interim_price_premium=timing,premium_pct=100*timing/total,yuan_100m=total*M/1e8))
    save('price_decomposition',prices)

def source_panels():
    """Each column is computed directly from the scenario tables."""
    def rows(stem,**where):
        return [r for r in read(stem,dest) if all(r[k]==str(val) for k,val in where.items())]
    def emit(name,header,values):
        HEADERS[name]=header
        panel(name,values)
    months='Transition (months)'
    labels=['Fixed network, 3 years (%)','Fixed network, 5 years (%)','Smaller network, 3 years (%)']
    fixed3=rows('standby',W=10,life=3)
    fixed5=rows('standby',W=10,life=5)
    small=rows('networks',plan='scale_down')
    emit('4d',[months]+labels,[[g,fixed3[g]['avoid_pct'],fixed5[g]['avoid_pct'],small[g]['avoid_pct']] for g in MONTHS])
    watts=[rows('standby',W=k,life=3) for k in (5,10,15)]
    emit('S3b',[months,'5 W (%)','10 W (%)','15 W (%)'],[[g]+[r[g]['avoid_pct'] for r in watts] for g in MONTHS])
    lives=[rows('lifetimes',L=L,k=3) for L in (3,4,5,6,7)]
    emit('S3c',[months]+[f'{L} years (%)' for L in (3,4,5,6,7)],[[g]+[r[g]['avoid_pct'] for r in lives] for g in MONTHS])
    p=rows('price_decomposition',anchor=269,half=2)
    emit('S3d',[months,'Fewer purchases (billion yuan)','Later purchases at lower prices (billion yuan)','Total (billion yuan)'],
         [[0,0,0,0]]+[[r['gap'],float(r['volume_at_last_price'])*M/1e9,float(r['interim_price_premium'])*M/1e9,float(r['yuan_100m'])/10] for r in p])
    # Check the numbers quoted in the text, irrespective of the font or rendering environment.
    timing=rows('timing')
    for g in MONTHS:eq(timing[g]['avoid_pct'],fixed3[g]['avoid_pct'])
    with (base/'Figure_data'/'Fig_S3a.csv').open(encoding='utf-8-sig') as f:
        immediate=next(r for r in csv.reader(f) if r[0]=='10.0')
    for old,new in zip(immediate[1:],(fixed3,fixed5,small)):eq(old,new[0]['avoid_pct'])
    for val,expected in [(fixed3[0]['avoid_pct'],85.00566),(fixed3[6]['avoid_pct'],101.20545),(fixed3[12]['avoid_pct'],123.03250),
            (fixed3[24]['avoid_pct'],195.03715),(small[0]['avoid_pct'],34.28193),(small[12]['avoid_pct'],37.92621),
            (small[24]['avoid_pct'],42.97667),(p[11]['yuan_100m'],51.85141),
            (float(p[11]['volume_at_last_price'])*M/1e8,30.20382),(float(p[11]['interim_price_premium'])*M/1e8,21.64759)]:
        assert abs(float(val)-expected)<0.00001,(val,expected)
    for L in range(3,8):
        for k in (2,3,5):
            ratio=[float(r['avoid_pct']) for r in rows('lifetimes',L=L,k=k)]
            assert len(ratio)==28 and min(np.diff(ratio))>0
    print('Verified sharing thresholds for 28 start dates, 15 lifetime scenarios and the split of household savings.')

if __name__=='__main__':
    networks()
    savings()
    source_panels()
