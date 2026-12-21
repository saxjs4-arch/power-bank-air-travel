"""New photovoltaic capacity, gate energy, financing and airport allocation (Note 9)."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'Data'
YEARS = 10
CAPEX, OPEX, HOURS, TARIFF = 3.0, 0.046, 1000, 0.80
GRID, PV = 0.5777, 0.0520  # kg CO2e/kWh
DISCOUNT, LIFE = 0.05, 25
AREA = 7  # square metres per kW
# Supplementary Note 9, airport traffic shares from the 2025 CAAC bulletin.
TIERS = [('10 million or more', 41, .837), ('2 to <10 million', 38, .104),
         ('Below 2 million', 191, .059)]
AIRPORTS = sum(n for _, n, _ in TIERS)


def read(stem):
    with (DATA / (stem + '.csv')).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def write(stem, data):
    with (DATA / (stem + '.csv')).open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)


def margin(capex=CAPEX, hours=HOURS, tariff=TARIFF):
    crf = DISCOUNT / (1 - (1 + DISCOUNT) ** -LIFE)
    return hours / 1000 * tariff - capex * crf - OPEX  # CNY/W/year


def compute():
    budget = {r['item']: float(r['constant']) for r in read('S_budget_cny')}
    ports = sum(v for k, v in budget.items() if k.startswith('gate_'))
    both = sum(budget.values())
    private = float(read('Table1_fixed')[0]['extra_cny_total'])
    watts = [
        ('Meet demand from ports', budget['gate_energy'] / TARIFF / YEARS * 1000 / HOURS),
        ('Meet demand from ports and cabinets',
         (budget['gate_energy'] + budget['energy']) / TARIFF / YEARS * 1000 / HOURS),
        ('Cover the cost of ports', ports / YEARS / margin()),
        ('Cover both services', both / YEARS / margin()),
        ('Invest all extra household spending', private / CAPEX)]
    data = []
    for i, (purpose, w) in enumerate(watts):
        kwh = w * HOURS / 1000
        data.append(dict(purpose=purpose, MW=w/1e6, capital_m=w*CAPEX/1e6,
                         share_pct=w*CAPEX/private*100, area_thousand_m2=w*AREA/1e6,
                         mean_m2=w*AREA/1000/AIRPORTS,
                         net_m=w*margin()*YEARS/1e6 if i < 4 else '',
                         avoided_kt=kwh*YEARS*(GRID-PV)/1e6))
    write('solar_capacity', data)
    # Per-airport means in the first three rows, national totals in the last.
    # S11 allocates the capacity displayed in Table 2, rounded to 0.1 MW.
    total_kw = round(data[2]["MW"], 1) * 1000
    count = budget['gate_capital'] / 1000
    allocation = []
    for name, n, share in TIERS + [('National total', AIRPORTS, 1)]:
        frac = share / n if n != AIRPORTS else 1
        kw = total_kw * frac
        allocation.append(dict(tier=name, airports=n, share=share*100, ports=count*frac,
                               kW=kw, area_m2=kw*AREA, cost_thousand=kw*CAPEX))
    write('solar_by_traffic', allocation)
    margins = {'annualised_25_years': margin(),
               'charge_all_capital_in_10_years': TARIFF - CAPEX/YEARS - OPEX,
               'tariff_0.60': margin(tariff=.60), 'self_use_65pct': .65*margin(),
               'third_party_net_0.30': .30, 'high_cost': margin(3.5,800,.60),
               'low_cost': margin(2.59,1200,.80)}
    write('solar_sensitivity', [dict(scenario=k, CNY_W_year=v, MW=ports/YEARS/v/1e6)
                                 for k,v in margins.items()])
    port_kwh = budget['gate_energy']/TARIFF
    write('solar_emissions', [dict(port_kWh_10y=port_kwh, grid_tonnes=port_kwh*GRID/1000,
          solar_tonnes=port_kwh*PV/1000, port_saving_tonnes=port_kwh*(GRID-PV)/1000,
          other_load_saving_tonnes=(watts[2][1]/1000*HOURS*YEARS-port_kwh)*(GRID-PV)/1000,
          simple_payback_years=CAPEX/(TARIFF*HOURS/1000-OPEX))])


if __name__ == '__main__':
    compute()
