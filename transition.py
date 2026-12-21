"""Transition periods, fleet sizing, charging access and sensitivity tests.
Run after calculate.py and model_to_plots.py, or use reproduce.py.
Unless specified, amounts are in yuan, time in months and emissions in kg CO2e.
An upper bound on stock does not guarantee the corresponding reach.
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
N,TR,EF,E=md.N,md.TRIPS,md.EF,c.E
def outlay(ports):
    return ports*6840*(1000+10*(30+8.76*(20*.30+.042*.70)*.80))
def sim(mod,g):
    a,path=c.simulate(mod,g,120+g)
    return dict(early=a['early_per100']/100,fullprice=a['extra_cny'],fullkg=a['kg_CO2e'],price=c.cash(path[:120]),kg=path[119]*E,path=path)
v=[sim(z,g) for g in range(37)]
for r in read('Table1_fixed'):
    s=v[int(r['gap_months'])]
    for a,b in [('early_per100',100*s['early']),('full10_cny',s['fullprice']),('full10_kg',s['fullkg']),('kg_CO2e',s['kg']),('extra_cny',s['price'])]:
        eq(r[a],b)
def service(size,plan='constant',g=0,W=10,life=3):
    # Round the target and the cabinet count according to the replication package.
    # One constant-size unit supports the baseline number of loans per year. 
    md.N=size
    md.TRIPS=TR*size/N
    try:s=md.supply(mode=plan,start_year=g/12,months=life*12,standby=W)
    finally:md.N=N;md.TRIPS=TR
    years=s['rows']
    cabyrs=sum(r['cabinets'] for r in years)
    standby=cabyrs*W*8.76*EF
    hardware=s['buys']*E
    emission=hardware+standby
    return dict(initial=years[0]['active_devices'],final=years[9]['active_devices'],bought=s['buys'],cabinet_years=cabyrs,orders=s['orders'],power_kg=standby,device_kg=hardware,shared_kg=emission,loan_bill=s['total']-outlay(22),total_bill=s['total'])
fix=service(N)
for row in read('F3_plans'):
    h=service(N,row['plan'])
    for a,b in [('total_cny','total_bill'),('devices','bought'),('cabinet_years','cabinet_years'),('orders','orders')]:eq(row[a],h[b])
for row in read('F3_carbon'):
    if float(row['W'])==10 and int(row['life'])==3:
        eq(row['required_displacement_pct'],service(N,row['plan'])['shared_kg']*100/(v[0]['fullkg']*M))
def ceiling(budget,kw=10):
    # integer capacity with whole cabinets. Loss replacement linear for fixed utilisation.
    def gross(n):return n*fix['device_kg']/N+math.ceil(n/(48*.8)-1e-6)*kw*8.76*10*EF
    lo,hi=0,20_000_000
    assert gross(hi)>budget
    while hi-lo>1:
        mid=(hi+lo)//2
        if gross(mid)<=budget:lo=mid
        else:hi=mid
    return lo
def scenarios():
    print('Verified the original model against 10 dates, 3 fleet budgets, 3 carbon checks.')
    f=fix['shared_kg']
    outcomes=[];plans=[];costs=[];thresholds=[]
    for g,s in enumerate(v):
        start=c.date(g)
        m=s['fullkg']*M
        h=s['fullprice']*M
        rem=z.surv[g*10]
        row=dict(gap=g,start=start,early_pct=s['early']*100,remaining_pct=100*rem,common_billion=s['price']*M/1e9,common_tonnes=s['kg']*M/1e3,
            full10_billion=h/1e9,full10_tonnes=m/1e3,full10_extra_units=m/E,shared_tonnes=f/1e3,
            avoid_pct=100*f/m,critical_share_money=1e12/(md.PEOPLE*s['fullprice']),critical_share_carbon=100*f/(md.PEOPLE*s['fullkg']),
            shared_budget_pct=100*fix['loan_bill']/h,both_budget_pct=100*fix['total_bill']/h)
        for pct in [25,50,75,100]:
            n=ceiling(m*pct/100)
            row[f'capacity_{pct}']=n
            if g in [0,6,12,24] and pct in [50,100]:
                assert service(n)['shared_kg']<=m*pct/100<service(n+1)['shared_kg']
        outcomes.append(row)
        for name,data0 in [('fixed',fix),('fixed_lower_orders',service(N,'orders_only',g)),('resized_once',service(math.ceil(N*rem-1e-6))),('adaptive',service(N,'scale_down',g))]:
            plans.append(dict(gap=g,plan=name,**data0,avoid_pct=100*data0['shared_kg']/m,both_budget_pct=100*data0['total_bill']/h,needed_units=data0['shared_kg']/E,loans_per_required_purchase=data0['orders']*E/data0['shared_kg']))
        if g%3==0:
            for n in [500000,1000000,2000000,2500000,3000000,4000000,5000000]:
                sc=service(n)
                costs.append(dict(gap=g,fleet=n,**sc,avoid_pct=sc['shared_kg']/m*100,shared_budget_pct=sc['loan_bill']/h*100,both_budget_pct=sc['total_bill']/h*100,annual_loans=sc['orders']/10))
        for share in np.linspace(0,1,401):
            thresholds.append(dict(gap=g,share_pct=share*100,people=md.PEOPLE*share,household_100m=s['fullprice']*md.PEOPLE*share/1e8,extra_t=s['fullkg']*md.PEOPLE*share/1e3,extra_devices=s['fullkg']*md.PEOPLE*share/E,uncovered_t=(f-s['fullkg']*md.PEOPLE*share)/1e3))
    save('timing',outcomes);save('adaptive',plans);save('fixed_sizes',costs);save('exposure',thresholds)
    for r in read('S_periods'):
        if r['stock']=='from_aug23' and r['plan']=='constant' and r['timing']=='ten_years':eq(r['service_pct'],outcomes[12*(int(r['opening'])-2027)]['both_budget_pct'])
    ports=[];volts=[]
    for d,s in enumerate(v[1:],1):
        saving=v[0]['price']-s['price']
        u=s['early']
        partial=v[0]['early']-u
        none=1-v[0]['early']
        eq(u+partial+none,1)
        for n in [5,10,15,20,25,22,24]:
            cost=outlay(n)
            fraction=cost/(M*saving)
            ports.append(dict(delay=d,new_per_100=n,outlay_cny=cost,saving_cny_per_covered=saving,covered_pct=100*fraction,full_pct=100*fraction*u,partial_pct=100*fraction*partial,unchanged_pct=100*fraction*none,covered_n=M*fraction,full_n=M*fraction*u,partial_n=M*fraction*partial,unchanged_n=M*fraction*none,conditional_full_pct=100*u))
            if n==22:
                nports=n*6840
                emb=nports*1.32229
                basek=nports*87.6*.042*.7*EF
                k=nports*87.6*20*.3*EF
                saved=(v[0]['kg']-s['kg'])*M*fraction
                marginal=(saved-emb-basek)/k
                volts.append(dict(delay=d,covered_pct=100*fraction,avoided_t=saved/1000,gross_electricity_t=(basek+k)/1000,hardware_t=emb/1000,standby_t=basek/1000,active_t=k/1000,active_threshold_pct=100*marginal,all_elec_ignore_hardware_threshold_pct=100*saved/(k+basek),per_port_extra_kg=(saved-emb-basek)/nports,**{f'net_added_t_at_{j}pct':(emb+basek+j/100*k-saved)/1e3 for j in (0,1,3,5,10,100)}))
    save('ports',ports);save('incremental_electricity',volts)
    orig={(r['delay'],r['new_per_100']):r for r in ports}
    for row in read('Fig_4b',base/'Figure_data'):
        m,*vals=map(float,row.values())
        for n,b in zip([5,10,15,20,25,22,24],vals):eq(orig[m,n]['covered_pct'],b)
    print('Fixed cost ratios at 3 start dates and 238 Fig. 4b values match before reinterpreting coverage.')
    sens=[];prices=[]
    for g in range(1,37):
        q0,q1=v[0]['path'][:120],v[g]['path'][:120]
        move=q0-q1
        for anchor,hl in [(181,2),(199,2),(269,1),(269,2),(269,5),(350,2),(399,2)]:
            p=c.price(120,anchor,hl)
            total=c.cash(move,anchor,hl)
            term=p[-1]*move[-1]
            timing=(p[:-1]-p[1:])@move[:-1]
            eq(term+timing,total)
            prices.append(dict(gap=g,anchor=anchor,half=hl,price_first=p[0],price_final=p[-1],immediate=c.cash(q0,anchor,hl),deferred=c.cash(q1,anchor,hl),mean_saving=total,volume_at_last_price=term,interim_price_premium=timing,premium_pct=100*timing/total,constant_181=181*move[-1],constant_first=p[0]*move[-1],yuan_100m=total*M/1e8))
    save('price_decomposition',prices)
    for W in [5,10,15]:
        for life in [3,5]:
            f1=service(N,W=W,life=life)
            for g,s in enumerate(v):
                for epriv,eshared in [(2.33,2.33),(2.,3.5),(3.5,2.)]:
                    for charge in [0,.1,1]:
                        a=f1['device_kg']/E*eshared+f1['power_kg']+f1['orders']*.025*charge*EF
                        sens.append(dict(gap=g,W=W,life=life,private=epriv,shared=eshared,net_recharge_fraction=charge,carbon_t=a/1e3,avoid_pct=100*a/(s['fullkg']*M/E*epriv)))
    save('supply_stress',sens)


def floors(g,minimum):
    # Identical annual orders for all capacity policies, scaled to the remaining cohort.
    # Keep a minimum network in service as a fraction of original maximum.
    ref=md.ModelRef
    s=ref.surv[g*10+np.arange(10)*120]
    actual=np.ceil(N*np.maximum(minimum,s)-1.e-6)
    orders=TR*s
    cab=np.ceil(actual/(48*.8))
    loss=md.rates['reference']['annual_loss']*s*N/actual
    buy=md.replenish(actual,36,loss)
    cabbuy=md.replenish(cab,60,loss*0)
    devices=buy[:,:3].sum()
    cabinets=cabbuy[:,:3].sum()
    carbon=devices*E+cab.sum()*10*8.76*EF
    bill=devices*80+cabinets*4100+actual.sum()/3000*79857*1.25+(actual.sum()*80+cab.sum()*3600)*.02+actual.sum()*14.6+orders.sum()*.4+cab.sum()*120+(cab.sum()*10*8.76+orders.sum()*.025)*.8+17e7
    return dict(gap=g,min_fraction=minimum,initial=actual[0],final=actual[-1],loans=orders.sum(),buys=devices,cabinet_years=cab.sum(),bill=bill,co2_t=carbon/1e3,avoid_pct=100*carbon/(v[g]['fullkg']*M),fraction_bill=100*bill/(v[g]['fullprice']*M))
def matched_demand():
    matched=[];size_elastic=[]
    for g in range(37):
        rem=z.surv[g*10]
        for strat,k in [('idle',1),('once',rem),('floor_40',.4),('floor_20',.2),('floor_10',.1),('adaptive',0)]:
            a=floors(g,k)
            if strat in ['idle','adaptive']:
                other=service(N,'orders_only' if strat=='idle' else 'scale_down',g)
                for key,pair in zip(['loans','bill','buys','cabinet_years'],['orders','loan_bill','bought','cabinet_years']):eq(a[key],other[pair])
            matched.append(dict(plan=strat,**a))
        for pct in [10,20,25,40,50,60,75,80,100]:
            share=pct/100
            for plan in ['constant','scale_down']:
                a=service(int(N*share),plan,g)
                b=v[g]['fullkg']*M
                size_elastic.append(dict(gap=g,plan=plan,service_fraction_pct=pct,**a,avoid_pct=a['shared_kg']/b*100,needed_if_same_fraction_of_extra_private_demand_reachable_pct=a['shared_kg']/(b*share)*100))
    save('matched_orders',matched);save('reach',size_elastic)


def first_curve(mean,z=z):
    # First replacement only: expected buys including the purchase itself.
    m=z.m;k=z.k
    t=np.arange(1,len(z.g))/m
    mu=mean/math.gamma(1+1/k)
    f=lambda a:np.exp(-(a/mu)**k)
    p=f(t-.5/m)-f(t+.5/m)
    p[0]+=1-f(.5/m)
    curve=np.r_[1.,1+np.convolve(p,z.g)[:len(p)]]
    if mean==z.L:assert np.max(np.abs(curve-z.g))<1e-12
    return curve
def adjusted(g,curve,z=z,original=v):
    # Change the successor process only when the new first purchase precedes R.
    path=original[g]['path'].copy()
    a=np.rint(z.m*((g+np.arange(12)+.5)/12)).astype(int)
    j=np.rint(z.m*(np.arange(120+g)+1)/12).astype(int)[:,None]-a
    delta=curve-z.g
    path+=(np.where(j>0,.5*(delta[j]+delta[j-1]),0.)@z.surv[a])/12
    return path
def longrun():
    first=[]
    for L in [5,5.25,5.5,5.75,6]:
        curve=first_curve(L)
        for g in range(0,28):
            q=adjusted(g,curve)
            hhkg=q[-1]*E*M
            first.append(dict(first_L=L,gap=g,cny=c.cash(q[:120]),common_net_per100=q[119]*100,common_saving_vs0=first[-g]['cny']-c.cash(q[:120]) if g else 0,full10_net_per100=q[-1]*100,full10_cny=c.cash(q),full10_tonnes=hhkg/1000,avoid_pct=100*fix['shared_kg']/hhkg,capacity_100=ceiling(hhkg),critical_share_money=1e12/(md.PEOPLE*c.cash(q)),critical_share_carbon=100*fix['shared_kg']/(md.PEOPLE*q[-1]*E)))
    save('first_life',first)
    for high in (120,240,480):
        m=c.stock(md.Model(m=high))
        orig=[sim(m,0)]
        def ratio(a):return 100*fix['shared_kg']/(M*E*adjusted(0,first_curve(a,m),m,orig)[-1])
        lo,hi=5.,6.
        for _ in range(24):
            mid=(lo+hi)/2
            if ratio(mid)>100:hi=mid
            else:lo=mid
        print('grid,5,5.5,6,crossing',high,ratio(5),ratio(5.5),ratio(6),hi,flush=True)
    print('Conditional first lifetime',[(r['first_L'],r['gap'],round(r['cny'],3),round(r['full10_net_per100'],4),round(r['avoid_pct'],4)) for r in first if r['gap'] in [0,12,24]])
    grid=[]
    for L in [3,4,5,6,7]:
        for k in [2,3,5]:
            ref=c.stock(md.Model(L,k))
            for g in range(0,28):
                r=sim(ref,g)
                t=r['fullkg']*M
                grid.append(dict(L=L,k=k,gap=g,carbon_t=t/1000,avoid_pct=100*fix['shared_kg']/t,max_W=(t-fix['device_kg'])/fix['power_kg']*10,capacity_100=ceiling(t),spend_100m=r['fullprice']*M/1e8))
    save('shape_grid',grid)
    for g in [0,3,6,9,12,15,18,21,24,27]:
        a=[r['avoid_pct'] for r in grid if r['gap']==g]
        print('gap,count >100,min,max,critical W',g,sum(j>100 for j in a),round(min(a),3),round(max(a),3),round(next(r['max_W'] for r in grid if r['gap']==g and r['L']==5 and r['k']==3),3))
def checks():
    # Matched paths with Weibull service lives in continuous time (independent method).
    rng=np.random.default_rng(27042027)
    n=400000
    def life():return 5/math.gamma(4/3)*rng.weibull(3,n)
    seq=[]
    while sum(len(a) for a in seq)<n:
        age=rng.uniform(0,44/12,size=n);r=life()-age;seq.append(r[r>0])
    R=np.concatenate(seq)[:n]
    F=(rng.integers(0,12,size=n)+.5)/12
    arr=[life() for _ in range(13)]
    def pay(t,T):
        mon=(np.floor(12*t)+.5)/12
        return np.where(t<T,181+88*2**(-(mon+103/365.25)/2),0.)
    first=read('first_life',dest)
    out=[]
    for g in (0,12,24):
        t=F+g/12
        for L in (5,5.25,5.5,6):
            a=np.minimum(t,R);b=R.copy()
            T=10+g/12
            units=np.zeros(n);cash=units.copy()
            for i,draw in enumerate(arr):
                units+=(a<T).astype(float)-(b<T).astype(float)
                cash+=pay(a,T)-pay(b,T)
                a+=draw*(np.where(t<R,L/5,1) if i==0 else 1)
                b+=draw
                if (a>=T).all() and (b>=T).all():break
            assert a.min()>=T and b.min()>=T
            row=next(r for r in first if int(r['gap'])==g and float(r['first_L'])==L)
            for key,y in [('full10_net_per100',units*100),('full10_cny',cash)]:
                true=float(row[key]);se=y.std(ddof=1)/np.sqrt(n)
                out.append(dict(n=n,gap=g,L=L,k=key,expected=true,MC_mean=y.mean(),standard_error=se,se_error=abs(y.mean()-true)/se))
    save('paired_check',out)
    assert max(r['se_error'] for r in out)<5
    print('Paired MC: max |error| in SE',max(r['se_error'] for r in out))


def source_panels():
    """Each column is computed directly from the scenario tables."""
    def rows(stem,**where):
        return [r for r in read(stem,dest) if all(r[k]==str(v) for k,v in where.items())]
    def emit(name,header,values):
        HEADERS[name]=header
        panel(name,values)
    series=rows('timing')[:28]
    months='Transition (months)'
    emit('4d',[months]+[f'Fixed fleet (million) at {j}% avoided' for j in [100,75,50,25]],
         [[int(r['gap'])]+[float(r[f'capacity_{p}'])/1e6 for p in (100,75,50,25)] for r in series])
    t=series[0]
    money=float(t['critical_share_money'])
    carbon=float(t['critical_share_carbon'])
    fractions=sorted(set([i/4 for i in range(201)]+[money,carbon]))
    emit('S3a',['Affected (%)','Household spending (billion yuan)','Reference (billion yuan)'],
         [[x,x/100*md.PEOPLE*v[0]['fullprice']/1e9,10] for x in fractions])
    emit('S3b',['Affected (%)','Personal purchases (kt CO2e)','Sharing (kt CO2e)'],
         [[x,x/100*md.PEOPLE*v[0]['fullkg']/1e6,fix['shared_kg']/1e6] for x in fractions])
    paths=[rows('matched_orders',plan=k) for k in ('idle','once','floor_20','adaptive')]
    emit('S3c',[months,'Fixed at 5 million (%)','Initial demand (%)','At least 1 million (%)','Annual adjustment (%)'],
         [[g]+[r[g]['avoid_pct'] for r in paths] for g in range(28)])
    watts=[rows('supply_stress',W=k,life=3,private=2.33,shared=2.33,net_recharge_fraction=0) for k in (5,10,15)]
    emit('S4a',[months,'5 W (%)','10 W (%)','15 W (%)'],
         [[g]+[r[g]['avoid_pct'] for r in watts] for g in range(28)])
    emit('S4b',['Mean life (years)','Purchases to avoid (%)'],
         [[r['first_L'],r['avoid_pct']] for r in rows('first_life',gap=0)])
    p=rows('price_decomposition',anchor=269,half=2)
    emit('S4c',[months,'Quantity (billion yuan)','Timing (billion yuan)','Total (billion yuan)'],
         [[0,0,0,0]]+[[r['gap'],float(r['volume_at_last_price'])*M/1e9,float(r['interim_price_premium'])*M/1e9,float(r['yuan_100m'])/10] for r in p[:27]])
    q=rows('incremental_electricity',delay=12)[0]
    x=sorted(set([i/10 for i in range(81)]+[float(q['active_threshold_pct'])]))
    emit('S4d',['Additional active electricity (%)','Net change (t CO2e)'],
         [[j,float(q['net_added_t_at_0pct'])+j*float(q['active_t'])/100] for j in x])
    # Check the text, irrespective of the font or rendering environment.
    for val,expected in [(money,29.12846),(carbon,37.40249),(float(q['active_threshold_pct']),3.26980),
            (float(series[6]['avoid_pct']),101.20545),(float(p[11]['yuan_100m']),51.85141),
            (float(paths[2][12]['bill'])/1e8,27.12595)]:
        assert abs(val-expected)<0.00001,(val,expected)
    for j in range(28):
        assert max(float(r[j]['loans']) for r in paths)-min(float(r[j]['loans']) for r in paths)<1e-4
    for L in range(3,8):
        for k in (2,3,5):
            ratio=[float(r['avoid_pct']) for r in rows('shape_grid',L=L,k=k)]
            assert len(ratio)==28 and min(np.diff(ratio))>0
    print('Verified transition thresholds, common loan paths and 15 lifetime scenarios.')

if __name__=='__main__':
    scenarios()
    matched_demand()
    longrun()
    checks()
    source_panels()
