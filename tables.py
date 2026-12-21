"""Display formatting and numeric tables for the English manuscript."""
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'Tables'
OUT.mkdir(exist_ok=True)
HEADINGS = {'1': ['Transition (months)', 'Checks start', 'Buying early (million)', 'Extra per person (yuan)',
       'Extra spending (billion yuan)', 'Savings (billion yuan)', 'Extra units (million)',
       'Emissions (kt CO₂e)'],
 '2': ['Purpose', 'Capacity (MW)', 'Capital cost (million yuan)', 'Share of extra spending (%)',
       'Roof area (1,000 m²)', 'Mean per airport (m²)', 'Net savings (million yuan)',
       'Avoided (kt CO₂e)'],
 'S1': ['Comparison year', 'Base period', 'July excess (million)', 'July–Oct excess (million)',
        'July share (%)', 'Aug–Oct share (%)'],
 'S10': ['Solar share of standby power (%)', 'Devices and standby power (kt CO₂e)',
         'Share of additional purchases to prevent (%)'],
 'S11': ['Annual passenger movements', 'Airports', 'Traffic share (%)', 'New ports',
         'Capacity (kW)', 'Roof area (m²)', 'Capital cost (1,000 yuan)'],
 'S2': ['Checks start (year–month)', 'Buying early (%)', 'Years of use lost for travel',
        'Extra units per 100', 'Extra cost (yuan each)', 'Extra emissions (kg CO₂e each)'],
 'S3': ['Share affected (%)', 'Travellers (million)', 'Extra spending (billion yuan)',
        'Extra emissions (kt CO₂e)', 'Extra units (million)'],
 'S4': ['Notice (months)', 'Planned purchases', 'Early replacements avoided',
        'Net purchases avoided', 'Savings (yuan)', 'Emissions avoided (kg CO₂e)'],
 'S5': ['Staying until boarding', '19 min', '31 min', '40 min', '42 min',
        'Additions for mean availability', 'Additions for 95% reliability'],
 'S6': ['Cost item', 'Steady demand', 'Fewer loans, same fleet', 'Fewer loans, smaller fleet'],
 'S7': ['Mean life (years)', 'Spending 1 year', 'Emissions 1 year', 'Spending 2 years',
        'Emissions 2 years'],
 'S8': ['Stage', 'Who leads or pays', 'What to do', 'What to check'],
 'S9': ['Savings benchmark', 'Seats', 'New ports', 'Ten-year cost (1,000 yuan)', '0%', '3%', '5%']}
COST_LABELS = ['Initial power banks', 'Scheduled replacements', 'Loss and damage', 'Cabinets and replacements',
 'Cabinet installation', 'Staff', 'Spare parts', 'Logistics', 'Redistribution',
 'Platform and communications', 'Standby and charging electricity', 'Lending subtotal',
 'Charging ports at gates', 'Total', 'Lending as a share of extra spending (%)',
 'Total as a share of extra spending (%)']


def read(stem, folder='Data'):
    with (ROOT / folder / (stem+'.csv')).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def save(key, rows):
    with (OUT / ('Table_'+key+'.csv')).open('w', encoding='utf-8-sig', newline='') as stream:
        w = csv.writer(stream)
        w.writerow(HEADINGS[key])
        for row in rows:
            assert len(row) == len(HEADINGS[key])
            w.writerow(row)


def num(r, k, divisor=1, digits=2):
    return f'{float(r[k])/divisor:,.{digits}f}'


def interval(values, digits):
    return f'{min(values):.{digits}f}–{max(values):.{digits}f}'


def date_label(iso):
    names = {'04':'Apr','07':'Jul','10':'Oct','01':'Jan'}
    return f'1 {names[iso[5:7]]} {iso[:4]}'


def main():
    t = read('Table1_fixed')
    save('1', [[r['gap_months'], date_label(r['start']), num(r,'early_people',1e6),
                 num(r,'extra_cny'), num(r,'extra_cny_total',1e9,3), num(r,'saved_vs_now_cny',1e9,3),
                 num(r,'extra_units',1e6), num(r,'extra_tonnes',1e3,1)] for r in t])
    save('2', [[r['purpose'], num(r,'MW',1,1 if i<3 else 0), num(r,'capital_m',1,0),
                num(r,'share_pct'), num(r,'area_thousand_m2',1,0), num(r,'mean_m2',1,0),
                num(r,'net_m',1,0) if r['net_m'] else '—', num(r,'avoided_kt',1,0)]
               for i,r in enumerate(read('solar_capacity'))])
    sales = read('F1_comparators','results')
    rows = []
    for x in sales[::3]:
        g = [r for r in sales if r['reference']==x['reference'] and r['base']==x['base']]
        ranges = [interval([float(r[k]) for r in g],2) for k in ('jul_m','four_m','jul_pct')]
        rows.append([x['reference'],x['base'].replace('_','–'),*ranges,
                     interval([100-float(r['jul_pct']) for r in g],2)])
    save('S1',rows)
    save('S2', [[r['start'][:7], num(r,'early_per100'), num(r,'travel_years_lost'),
                  num(r,'extra_per100'), num(r,'extra_cny'), num(r,'kg_CO2e',1,3)] for r in t])
    scale = [r for r in read('F2_scale') if r['stock']=='from_aug23' and r['start']=='2027-04-01'
             and (float(r['share_pct']) in (5,10,20,30,40,44,50,100) or float(r['cny_bn'])==10)]
    save('S3', [[num(r,'share_pct'),num(r,'people_m'),num(r,'cny_bn',1,3),
                 num(r,'CO2e_kt',1,1),num(r,'units_m')] for r in scale])
    keys = ['scheduled_per100','avoided_early_per100','avoided_net_per100','saved_cny_per100','avoided_kg_per100']
    save('S4', [[r['months']]+[num(r,k).replace(",", "") for k in keys] for r in read('S_point_of_sale')])
    rows = []
    for held in range(0,31,5):
        x = {int(r['minutes']):r for r in read('F3_ports') if int(r['held'])==held}
        rows.append([held,*[x[m]['working'] for m in (19,31,40,42)],x[40]['additions_mean'],x[40]['additions_95']])
    save('S5',rows)
    budget = {r['item']:r for r in read('S_budget_cny')}
    gate = [k for k in budget if k.startswith('gate_')]
    groups = [['initial_devices'],['device_renewal'],['lost_device_replacement'],
              ['initial_cabinets','cabinet_renewal'],['installation'],['staffing'],['spares'],
              ['logistics'],['redistribution'],['platform_setup','connectivity','platform_annual'],
              ['energy'],[k for k in budget if k not in gate],gate,list(budget)]
    plans = ['constant','orders_only','scale_down']
    rows = [[label]+[f'{sum(float(budget[k][plan]) for k in group)/1e6:,.0f}' for plan in plans]
            for label,group in zip(COST_LABELS,groups)]
    inv = {r['plan']:r for r in read('F3_investment') if r['gap_months']=='0'}
    for label,k in zip(COST_LABELS[-2:],['loan_pct','combined_pct']):
        rows.append([label]+[num(inv[plan],k) for plan in plans])
    save('S6',rows)
    rows = []
    for life in range(3,8):
        data = [r for r in read('S_lifetime') if r['group']=='from_aug23' and int(r['L'])==life]
        keys = ['cny_drop12_pct','kg_drop12_pct','cny_drop24_pct','kg_drop24_pct']
        rows.append([life]+[interval([float(r[k]) for r in data],1) for k in keys])
    save('S7',rows)
    # S8 describes proposed actions. It is text, not a model output.
    save('S8',[list(r.values()) for r in read('policy_actions','inputs')])
    sites = read('S9_sites')
    rows = []
    for j in range(0,12,3):
        r = sites[j]
        rows.append([r['site'].split('_')[0],num(r,'example_seats',1,0),num(r,'outlets',1,0),
                     num(r,'undiscounted_cost_CNY_10y',1000,1)]+
                    [num(v,'required_share_of_annual_saving_pct') for v in sites[j:j+3]])
    save('S9',rows)
    save('S10', [[num(r,'PV_share',.01,0),num(r,'devices_and_standby_kt',1,1),
                  num(r,'break_even_displacement_pct',1,1)] for r in read('S9_CO2')])
    # In the published table, per-airport budgets of 100,000 CNY or more are shown to 10,000 CNY.
    rows = []
    for r in read('solar_by_traffic'):
        v = float(r['cost_thousand'])
        if r['tier']!='National total':
            v = round(v, -1) if v >= 100 else round(v)
        rows.append([r['tier'], r['airports'], num(r,'share',1,1), num(r,'ports',1,0),
                     num(r,'kW',1,0),num(r,'area_m2',1,0),f'{v:,.0f}'])
    save('S11',rows)


if __name__ == '__main__':
    main()
