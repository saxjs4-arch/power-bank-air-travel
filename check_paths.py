"""Optional independent, paired Monte Carlo check of purchases and cash.
No new empirical observations and no changes to the output of the renewal model.
"""
from pathlib import Path
import csv,math
import numpy as np
R=Path(__file__).resolve().parent
(R/'QA').mkdir(exist_ok=True)
def read(f):
    with (R/'Data'/f).open(encoding='utf-8-sig') as stream:return list(csv.DictReader(stream))
rng=np.random.default_rng(27042027)
n=400000
s=5/math.gamma(4/3)
def life():return s*rng.weibull(3,n)
def at_april():
    # Uniform acquisition intensity over 44 months. Retain the devices still in use.
    seq=[]
    while sum(len(a) for a in seq)<n:
        age=rng.uniform(0,44/12,size=n)
        r=life()-age
        seq.append(r[r>0])
    return np.concatenate(seq)[:n]
def payment(t):
    pm=(np.floor(12*t)+.5)/12
    return np.where(t<10,181+88*2**(-(pm+103/365.25)/2),0.)
stats=[]
for group in ['from_aug23']:
    res=at_april()
    schedule=(rng.integers(0,12,size=n)+.5)/12
    cases=read('Table1_fixed.csv')
    for delay in range(0,28,3):
        row=next(r for r in cases if int(r['gap_months'])==delay and r.get('mean_years','5')=='5' and r.get('stock','from_aug23')=='from_aug23')
        flight=schedule+delay/12
        a=np.minimum(flight,res);b=res.copy()
        units=np.zeros(n);money=units.copy()
        while a.min()<10:
            money+=payment(a)-payment(b)
            units+=(a<10).astype(float)-(b<10).astype(float)
            step=life()
            a+=step;b+=step
        for k,x in [('early_per100',100*(flight<res)),('travel_years_lost',np.maximum(res-flight,0)),('extra_per100',100*units),('extra_cny',money)]:
            se=x.std(ddof=1)/math.sqrt(n); est=x.mean(); target=float(row[k])
            diff=abs(est-target)
            stats.append([group,delay,n,k,target,est,se,diff,diff/se])
            assert diff<5*se+0.001
print('Independent simulation checks',len(stats),'max absolute deviation in simulation SE',max(t[-1] for t in stats))
print('Max CNY difference',max(t[-2] for t in stats if t[3]=='extra_cny'))
with (R/'QA'/'independent_samples.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('group delay_months simulated_paths quantity renewal monte_carlo simulation_SE abs_diff in_SE'.split())
    w.writerows(stats)

