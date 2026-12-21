"""Indicative metal requirements for 10 Ah devices. No recovery credits."""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent / 'Data'
# Molar masses, g/mol. NMC424 = LiNi0.4Co0.2Mn0.4O2. LCO = LiCoO2.
Li, Ni, Co, Mn, O, P, F = 6.94, 58.693, 58.933, 54.938, 15.999, 30.974, 18.998
cathode_g = 10000 / 165
electrolyte_li_g = 1.75 * Li / (Li + P + 6*F)
with (DATA/'Table1_fixed.csv').open(encoding='utf-8-sig') as source, \
        (DATA/'battery_materials.csv').open('w', encoding='utf-8', newline='') as dest:
    w = csv.writer(dest)
    w.writerow('start chemistry extra_units capacity_GWh cathode_g_each lithium_g_each cobalt_g_each lithium_tonnes cobalt_tonnes'.split())
    for r in csv.DictReader(source):
        n = float(r['extra_units'])
        for name, co, mm in [('NMC424',.2,Li+.4*Ni+.2*Co+.4*Mn+2*O),
                             ('LCO',1,Li+Co+2*O)]:
            li_g = cathode_g * Li / mm + electrolyte_li_g
            co_g = cathode_g * co * Co / mm
            w.writerow([r['start'],name,n,37*n/1e9,cathode_g,li_g,co_g,n*li_g/1e6,n*co_g/1e6])
