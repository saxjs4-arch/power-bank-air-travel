"""Convert regenerated model outputs to the publication figures' source tables.

All percentages are expressed on a 0–100 scale. The timeline and illustrative
purchase dates are scenario definitions. Modelled curves are regenerated.
"""
from pathlib import Path
from datetime import date
import csv
import shutil
import math
from model import gate_wave, PEOPLE, CARRY

ROOT=Path(__file__).resolve().parent
OUTPUT=ROOT/'Figure_data'
EXISTING=(5,10,20)
ADDITIONS=(5,10,15,20,25,22,24)  # last two are benchmarks
PLANS=(('constant',3),('constant',5),('scale_down',3))

def records(stem,folder='Data',**filters):
    with (ROOT/folder/(stem+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return [r for r in csv.DictReader(f)
                if all(r[key]==str(val) for key,val in filters.items())]

def save(key,rows):
    OUTPUT.mkdir(exist_ok=True)
    with (OUTPUT/('Fig_'+key+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f)
        w.writerow(HEADERS[key])
        for row in rows:
            assert len(row)==len(HEADERS[key])
            w.writerow(row)

def fields(row,keys):
    return [row[k]for k in keys.split()]

def chance(n,gap):
    """Independent 90% availability of each newly installed port."""
    return sum(math.comb(n,k)*.9**k*.1**(n-k)for k in range(gap,n+1))

def additions(demand,working):
    gap=max(0,demand-working)
    mean=(10*gap+8)//9
    reliable=next(n for n in range(gap,71)if chance(n,gap)>=.95)
    assert reliable==0 or chance(reliable-1,gap)<.95
    return mean,reliable

def port_budget(n):
    # Ten years at 6,840 blocks of 100 seats, ignoring extensive rewiring.
    annual_kwh=8.76*(20*.30+.042*.70)
    return n*6840*(1000+10*(30+annual_kwh*.80))

def charging():
    old=records('F3_ports',minutes=40)
    assert len(old)==31
    short=[]
    for h,r in enumerate(old):
        need=gate_wave(30,90,40,h)
        assert (h,need)==(int(r['held']),int(r['working']))
        row=[h,need]
        for e in EXISTING:
            row.extend(additions(need,e))
        assert row[4:6]==[int(r['additions_mean']),int(r['additions_95'])]
        short.append(row)
    for r in records('gate_options','results'):
        i=EXISTING.index(int(r['existing_working_per100']))
        assert short[int(r['stay_until_boarding'])][2+2*i]==int(r['new_installed_per100'])
    assert short[15]==[15,29,27,30,22,24,10,12]
    save('4a',short)

    base={(int(r['additional_ports']),int(r['postponement_months'])):r
          for r in records('F3_coverage') if r['postponement_months'].isdigit()}
    group=PEOPLE*CARRY
    share=[]
    for m in range(3,37):
        saving=float(base[22,m]['saving_per_user_cny'])
        # The share is a threshold, not a predicted change in purchases.
        pct=[100*port_budget(n)/(group*saving)for n in ADDITIONS]
        for n in (22,24):
            assert math.isclose(pct[ADDITIONS.index(n)],float(base[n,m]['required_coverage_pct']),abs_tol=1e-10)
        share.append([m,*pct])
    assert [round(x,2)for x in share[9][1:]]==[1.14,2.27,3.41,4.54,5.68,5.00,5.45]
    assert math.isclose(port_budget(5),58910880.0384)
    save('4b',share)
    print('Fig. 4a: 15 staying, (mean, 95%) for 5, 10, 20 existing:',short[15][2:])
    print('Fig. 4b: one-year thresholds (%):',dict(zip(ADDITIONS,share[9][1:])))

def panel_data():
    life=records('F1_national')
    fixed=records('Table1_fixed')
    save('1a_dates',DATES)
    save('1b',PURCHASES)
    save('1a_checks',[fields(r,'start gap_months early_per100')for r in fixed])
    paths={(r['start'],int(r['month'])):r['net_per100']for r in records('S_purchase_paths')}
    save('1c',[[m]+[paths[y,m]for y in ['2027-04-01','2028-04-01','2029-04-01']]for m in range(121)])
    save('2abcd',[fields(r,'mean_years gap_months start early_per100 travel_years_lost extra_cny kg_CO2e')for r in life])
    by_life={(int(r['mean_years']),r['start']):float(r['extra_per100']) for r in life}
    ab,c,d=[],[],[]
    for r in fixed:
        x=r['gap_months']
        pop=float(r['people'])/1e6
        early=float(r['early_people'])/1e6
        ab.append([x,r['start'],early,pop-early,float(r['extra_cny_total'])/1e9,float(r['saved_vs_now_cny'])/1e9])
        c.append([x]+[pop*by_life[y,r['start']]/100 for y in (3,5,7)])
        d.append([x]+[float(r[k])/1e3 for k in ('upstream_tonnes','end_of_life_tonnes','extra_tonnes')])
    save('3ab',ab)
    save('3c',c)
    save('3d',d)
    charging()
    plans={r['plan']:r for r in records('F3_plans')}
    investment={r['plan']:r for r in records('F3_investment',gap_months=0)}
    costs=[]
    for k,title in zip(('ports22','constant','orders_only','scale_down'),('Ports only','Steady use','Less use','Fewer units')):
        item=investment[k]
        spend=float(item['household_cny'])
        equipment,ops=([float(plans[k][f])*100/spend for f in ('equipment_cny','operations_cny')] if k in plans else [0,0])
        costs.append([title,equipment,ops,item['gate_pct'],item['combined_pct']])
    save('4c',costs)
    carbon={(r['plan'],int(r['life']),float(r['W'])):r for r in records('F3_carbon',benchmark='main44')}
    watts=sorted({w for _,_,w in carbon})
    save('S3d',[[w]+[carbon[k,y,w]['required_displacement_pct']for k,y in PLANS]for w in watts])

    save('S1ab',[fields(r,'year month passenger_m online_m')for r in records('F1_market','results')])
    save('S1c',[[r['reference'],r['base'].replace('May_June','May–June')]+[float(r['elasticity'])]+fields(r,'jul_m aug_m sep_m oct_m')
                 for r in records('F1_comparators','results')])
    surrenders=records('airports','inputs',机场='北京首都与大兴合计',统计量='旅客自弃件数')
    assert len(surrenders)==3 and all('下限' in r['报道限定'] for r in surrenders)
    save('S1d',[[r['日期或时段'],(date.fromisoformat(r['日期或时段'])-date(2025,6,28)).days,r['件数或边界']]for r in surrenders])

    def columns(key,series,xkey,ykey):
        values=[{float(r[xkey]):r[ykey]for r in group}for group in series]
        assert values[0] and all(set(v)==set(values[0])for v in values)
        save(key,[[x*100]+[v[x]for v in values] for x in sorted(values[0])])
    columns('S2a',[records('S9_onsite',plan=p,value_per_kWh=0.3) for p in ('seats','both_fixed')],'fraction_pv','covered_percent')
    columns('S2b',[records('S9_export',category='ports_10y',retained_net_CNY_kWh=k)for k in (.1,.2,.3,.4)],'export_fraction','coverage_pct')
    columns('S2c',[records('S9_sites',site=site,installed_per_100=22)for site in ('Jinggangshan_2023_realised','Pudong_phase_II_reported_benchmark')],'discount_rate','required_share_of_annual_saving_pct')
    def offset(plan,life,pc):
        r=carbon[plan,life,10.]
        kwh_factor=1-(1-.052/.5777)*pc/100
        return (float(r['devices_kt'])+float(r['standby_kt'])*kwh_factor)*100/(float(r['private_units'])*2.33/1e6)
    curves = [[pc] + [offset(plan, life, pc) for plan, life in PLANS] for pc in range(101)]
    save('S2d', curves)
    # Keep the long-form source file in sync with the plotted series.
    with (ROOT/'Data'/'S9_curves.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['plan', 'life_years', 'standby_PV_pct', 'required_displacement_pct'])
        for column, (plan, life) in enumerate(PLANS, 1):
            writer.writerows([plan, life, float(row[0]), row[column]] for row in curves)

def publication_tables():
    target=ROOT/'Publication_tables'
    target.mkdir(exist_ok=True)
    for p in (ROOT/'Tables').glob('Table_*.csv'):
        published_csv(p,target/p.name)


HEADERS = {'1a_checks': ['Checks start', 'Transition (months)', 'Early replacement (%)'],
 '1a_dates': ['Date or month', 'Event', 'Scope', 'Evidence type'],
 '1b': ['Scenario', 'Original device', 'First purchase', 'Second purchase', 'Third purchase'],
 '1c': ['Months elapsed', 'Apr 2027', 'Apr 2028', 'Apr 2029'],
 '2abcd': ['Mean life (years)',
           'Transition (months)',
           'Checks start',
           'a  Buying early (%)',
           'b  Air-travel use lost (years)',
           'c  Extra cost (yuan)',
           'd  Emissions (kg CO₂e)'],
 '3ab': ['Transition (months)',
         'Checks start',
         'Early (million people)',
         'As planned (million people)',
         'Extra spending (billion yuan)',
         'Savings (billion yuan)'],
 '3c': ['Transition (months)', '3 years (million)', '5 years (million)', '7 years (million)'],
 '3d': ['Transition (months)', 'Upstream (kt CO₂e)', 'End of life (kt CO₂e)', 'Total (kt CO₂e)'],
 '4a': ['Staying until boarding (of 30)',
        'Working ports needed',
        '5 existing, mean',
        '5 existing, ≥95%',
        '10 existing, mean',
        '10 existing, ≥95%',
        '20 existing, mean',
        '20 existing, ≥95%'],
 '4b': ['Time without needing a personal device (months)',
        '5 new ports (%)',
        '10 new ports (%)',
        '15 new ports (%)',
        '20 new ports (%)',
        '25 new ports (%)',
        '22 new ports (%)',
        '24 new ports (%)'],
 '4c': ['Plan', 'Equipment and installation (%)', 'Operations (%)', 'Ports (%)', 'Combined (%)'],
 'S3d': ['Standby power (W per cabinet)',
        'Fixed network, 3 years (%)',
        'Fixed network, 5 years (%)',
        'Smaller network, 3 years (%)'],
 'S1ab': ['Year', 'Month', 'Trips (million)', 'Devices sold (million)'],
 'S1c': ['Reference year',
         'Base period',
         'Traffic elasticity',
         'July',
         'August',
         'September',
         'October'],
 'S1d': ['Date', 'Days since start', 'Power banks surrendered (lower bound)'],
 'S2a': ['Solar share (%)', 'Ports (%)', 'Ports and sharing (%)'],
 'S2b': ['Output exported (%)', '0.10 yuan (%)', '0.20 yuan (%)', '0.30 yuan (%)', '0.40 yuan (%)'],
 'S2c': ['Discount rate (%)', 'Jinggangshan (%)', 'Pudong (%)'],
 'S2d': ['Solar share of standby (%)',
         'Fixed network, 3 years (%)',
         'Fixed network, 5 years (%)',
         'Smaller network, 3 years (%)']}

DATES = [['Aug 2023', '3C applications open', 'Sales', 'Certification'],
 ['Aug 2024', '3C required for sale', 'Sales', 'Certification'],
 ['28 Jun 2025', '3C mark required', 'Domestic flights', 'Carriage rule'],
 ['11 Dec 2026', 'Draft published', 'Domestic flights', 'Proposal'],
 ['1 Apr 2027', 'New sales standard', 'Sales', 'Scheduled date']]

PURCHASES = [['Current rules', 'Jul 2025', 'Jan 2030', 'Jul 2034', 'None'],
 ['Apr 2027 checks', 'Jul 2025', 'Jul 2027', 'Jan 2032', 'Jul 2036']]

LABELS = {
    'Years of use lost for travel':'Air-travel use lost (years)',
    'Fewer loans, same fleet':'Lower demand, same network',
    'Fewer loans, smaller fleet':'Lower demand, smaller network',
    'Lending subtotal':'Power bank sharing subtotal',
    'Charging ports at gates':'Free charging ports',
    'Lending as a share of extra spending (%)':'Sharing as a share of extra spending (%)',
    'Lending trial':'Sharing trial',
    'b  Travel use lost (years)':'b  Air-travel use lost (years)',
    'Steady loans':'Steady use', 'Fewer loans':'Less use',
    'Fixed fleet, 3 years (%)':'Fixed network, 3 years (%)',
    'Fixed fleet, 5 years (%)':'Fixed network, 5 years (%)',
    'Smaller fleet, 3 years (%)':'Smaller network, 3 years (%)',
    'Ports and loans (%)':'Ports and sharing (%)',
    'Devices (lower bound)':'Power banks surrendered (lower bound)',
}
def published_csv(original, output):
    with original.open(encoding='utf-8-sig',newline='') as file:
        rows=list(csv.reader(file))
    updated=[[LABELS.get(c,c) for c in row] for row in rows]
    if rows==updated:
        shutil.copyfile(original,output)
    else:
        with output.open('w',encoding='utf-8-sig',newline='') as file:
            csv.writer(file).writerows(updated)


if __name__=="__main__":
    panel_data()
    publication_tables()
