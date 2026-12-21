"""Check that all manuscript displays use the same baseline. No files are changed."""
from pathlib import Path
import math, csv
R=Path(__file__).resolve().parent
def rows(stem):
    with (R/(stem+'.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def check(x,y):
    assert math.isclose(float(x),float(y),abs_tol=1e-8,rel_tol=1e-9),(x,y)
t=rows('Data/Table1_fixed')
f=rows('Data/F1_national')
dates=list(range(0,28,3))
assert len(t)==10 and len(f)==50
assert {(int(x['mean_years']),int(x['gap_months'])) for x in f}=={(l,g) for l in range(3,8) for g in dates}
for x in f:check(x['kg_CO2e'],.0233*float(x['extra_per100']))
base=[x for x in f if x['mean_years']=='5']
g=rows('Data/F2_thresholds')
c=rows('Data/F2_scale')
paths=rows('Data/S_purchase_paths')
for i,(x,r) in enumerate(zip(t,base)):
    assert x['start']==r['start'] and x['stock']=='from_aug23'
    assert int(x['gap_months'])==dates[i]
    for k in ['early_per100','travel_years_lost','extra_per100','extra_cny','kg_CO2e']:
        check(x[k],r[k])
    check(x['people'],221000000*.44)
    check(x['early_people'],97240000*float(r['early_per100'])/100)
    check(float(x['early_people'])+float(x['before_checks_people'])+float(x['after_checks_before_flight_people']),97240000)
    check(float(x['upstream_tonnes'])+float(x['end_of_life_tonnes']),x['extra_tonnes'])
    check(float(x['saved_vs_now_cny'])+float(x['extra_cny_total']),t[0]['extra_cny_total'])
    offers=[a for a in rows('Data/F3_investment') if a['start']==x['start']]
    assert len(offers)==5
    for a in offers:
        check(a['household_cny'],x['extra_cny_total'])
        check(a['combined_pct'],100*(float(a['gate_cny'])+float(a['loan_cny']))/float(x['extra_cny_total']))
        check(a['combined_pct'],float(a['gate_pct'])+float(a['loan_pct']))
    for total,single,conv in [('extra_cny_total','extra_cny',1),('extra_units','extra_per100',100),('extra_tonnes','kg_CO2e',1000)]:
        check(x[total],float(r[single])*float(x['people'])/conv)
    u=next(a for a in g if a['start']==x['start'] and a['stock']==x['stock'] and a['anchor']=='269')
    check(u['threshold_pct'],1e12/(221000000*float(r['extra_cny'])))
    check(u['cny'],r['extra_cny'])
    end=next(a for a in paths if a['start']==x['start'] and a['month']=='120')
    check(end['net_per100'],x['extra_per100'])
    if int(x['gap_months'])%12==0:
        for a in c:
            if a['start']!=x['start'] or a['stock']!=x['stock']:continue
            check(a['cny_bn'],float(a['people_m'])*float(x['extra_cny'])/1000)
            check(a['CO2e_kt'],float(a['people_m'])*float(x['kg_CO2e']))
            check(a['units_m'],float(a['people_m'])*float(x['extra_per100'])/100)
s=[x for x in rows('Data/S_lifetime') if x['group']=='from_aug23' and int(x['L'])>=3]
assert len(s)==15 and all(float(x[k])>0 for x in s for k in ['cny_drop12_pct','kg_drop12_pct','cny_drop24_pct','kg_drop24_pct'])
a=rows('QA/independent_samples')
assert len(a)==40 and all(int(x['simulated_paths'])==400000 and float(x['in_SE'])<5 for x in a)
assert len(rows('Data/S_point_of_sale'))==3
assert len(rows('results/gate_options'))==9
observed_months = [r['月份'] for r in rows('results/retail_rebuilt') if r['主流线上销量_万台']]
assert observed_months == [f'{2024+i//12}-{i%12+1:02d}' for i in range(4,34)]
assert max(abs(float(v['相对差_%'])) for v in rows('results/cumulative_check')) <= 0.20
assert len(rows('results/F1_comparators')) == 18
assert len(rows('results/recent_buyers')) == 15
assert len(rows('Data/battery_materials')) == 20
assert len(rows('Data/solar_capacity')) == 5
assert len(rows('Data/solar_by_traffic')) == 4
marginal = rows('marginal_savings_by_lifetime')
assert len(marginal) == 15
assert {(int(v['mean_years']), int(v['shape'])) for v in marginal
        if v['declines_throughout']=='False'} == {(6,5),(7,5)}
grid = {(r['grid'],r['start']):float(r['extra_cny']) for r in rows('Data/S_grids')}
err = max(abs(grid['120',r['start']] - grid['480',r['start']]) for r in t)
assert err < .001
mc = max(float(r['abs_diff']) for r in a if r['quantity']=='extra_cny')
assert mc < .18
print(f'Across ten dates: maximum spending differences in CNY per traveller '
      f'{err:.6f} (grid) and {mc:.6f} (Monte Carlo).')
for label in ['1','2'] + ['S'+str(j) for j in range(1,12)]:
    name = 'Table_'+label+'.csv'
    def cells(folder):
        with (R/folder/name).open(encoding='utf-8-sig',newline='') as f:
            return list(csv.reader(f))
    observed, expected = cells('Tables'), cells('reference_tables')
    assert len(observed)==len(expected),name
    for j,(left,right) in enumerate(zip(observed,expected),1):
        assert left==right,(name,j,left,right)
print('Passed: 10 dates, 50 lifetime/date pairs, 15 lifetime/shape pairs, '
      '40 independent comparisons and 13 table files (12 quantitative and 1 policy table).')
