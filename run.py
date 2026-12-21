"""Run with python3 run.py. No network, no individual data. See README for definitions."""
import csv,math
from pathlib import Path
from datetime import date
import numpy as np
from model import Model,supply,gate_wave
P=Path(__file__).resolve().parent
O=P/'results'
O.mkdir(exist_ok=True)
import retail
def rows(f):
    with (P/'inputs'/f).open(encoding='utf-8-sig') as g:return list(csv.DictReader(g))
def save(stem,header,data):
    with (O/(stem+'.csv')).open('w',encoding='utf-8',newline='') as g:
        h=header.split()
        w=csv.writer(g);w.writerow(h)
        for a in data:
            assert len(a)==len(h),(stem,a)
            w.writerow([float(x) if isinstance(x,np.floating) else x for x in a])
def check(x,y,t=1.e-6): assert np.allclose(x,y,atol=t,rtol=0),(x,y)
# Fig. S1. Source units are 10,000 devices and passenger movements. Store totals in millions.
air={(int(x['year']),int(x['month'])):(float(x['domestic_10000'])-float(x['hk_mo_tw_10000']))/100 for x in rows('traffic.csv')}
Q={ym:retail.v(*ym)/100 for ym in air}
save('F1_market','year month passenger_m online_m',[(y,m,air[y,m],Q[y,m]) for y,m in air])
S=lambda x,y,ms:sum(x[y,m] for m in ms)
hist=[]
for ref in (2024,2026):
    for label,base in [('June',[6]),('May',[5]),('May_June',[5,6])]:
        for e in (0,.5,1):
            scale=S(Q,2025,base)/S(Q,ref,base)
            ratios=[air[2025,j]/air[ref,j]*S(air,ref,base)/S(air,2025,base) for j in range(7,11)]
            excess=np.array([Q[2025,j]-Q[ref,j]*scale*ratios[j-7]**e for j in range(7,11)])
            hist.append([ref,label,e,*excess,excess.sum(),100*excess[0]/excess.sum()])
save('F1_comparators','reference base elasticity jul_m aug_m sep_m oct_m four_m jul_pct',hist)
print('Seasonal range',[(min(r[k] for r in hist),max(r[k] for r in hist))for k in (3,7,8)])
# Daily flights starting on 28 June, differenced at calendar boundaries.
daily=[]
for L in range(3,8):
    m=Model(L,3,m=730)
    def c(t):
        j=(t-date(2024,8,1)).days
        return sum(m.delta((d+.5)/365,j/365) for d in range(331,min(j,696)))/365
    increments=np.diff([c(date(2025,j,1)) for j in range(7,12)])
    for f in (0, .04, .08):
        # Stress test. Move a fraction of the weight from the entire calendar to July.
        def jonly(t):
            j=(t-date(2024,8,1)).days
            return sum(m.delta((d+.5)/365,j/365) for d in range(334,365))/31
        z=(1-f)*increments+f*np.diff([jonly(date(2025,j,1)) for j in range(7,12)])
        daily.append([L,f,*z,z.sum(),100*z[0]/z.sum()])
save('F1_calendar','mean_y extra_July_weight jul aug sep oct four jul_pct',daily)
print('Calendar',[x[-1] for x in daily if x[0]==5])
assert min(x[-1] for x in hist)>max(x[-1] for x in daily if x[1]==0)

# Gate-level budget extensions use the same occupancy model and unit costs as the
# central scenario. Installed outlets and simultaneously working outlets differ.
from model import P as parameters, gates
density,existing,unit_cost = parameters['gate_scenarios'][1]
seat_blocks = int(1800 * density / 100)
_, capital, annual_maintenance, annual_energy = gates(1)
gate_total = capital+10*(annual_maintenance+annual_energy)
gate_rows = []
for held in (0,15,30):
    demand = gate_wave(minutes=40,held=held)
    assert demand == min(30, held + math.ceil(40/3))
    for working in (5,10,20):
        new = math.ceil(max(0, demand - working) / .9)
        initial = new * unit_cost
        maintenance = .03 * initial * 10
        energy = new * 8.76 * (20*.3 + .042*.7) * .8 * 10
        total = initial + maintenance + energy
        if (held,working)==(15,10):
            assert new==22 and abs(total * seat_blocks - gate_total)<.01
        gate_rows.append([held,working,demand,new,initial,maintenance,energy,total,seat_blocks*new,total*seat_blocks])
save('gate_options','stay_until_boarding existing_working_per100 required_working_per100 new_installed_per100 capital_cny_per100 maintenance_10y_cny_per100 power_10y_cny_per100 cost_10y_cny_per100 added_if_all_sites_alike cost_10y_cny_if_all_sites_alike',gate_rows)
