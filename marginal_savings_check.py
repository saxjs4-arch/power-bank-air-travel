"""Savings for each additional quarter in the 15 lifetime scenarios of Table S7."""
from pathlib import Path
import copy, csv
import numpy as np

HERE = Path(__file__).resolve().parent
from model import Model

GAPS = list(range(0, 28, 3))


def setup(m, w):
    y = copy.copy(m)
    y.w = w
    y.surv = np.cumsum(w[::-1])[::-1]
    y.meanr = np.cumsum((w * m.t)[::-1])[::-1]
    return y


def price(h, anchor=269, half=2):
    t = (np.arange(h) + .5) / 12 + 103 / 365.25
    return 181 + (anchor - 181) * np.exp2(-t / half)


def cash(q):
    return float(np.diff(q, prepend=0.) @ price(len(q)))


def extra_cny(m, g, h=120, first=1 / 12):
    flights = (g + np.arange(12) + .5) / 12
    w = np.array([first] + [(1 - first) / 11] * 11)
    q = np.zeros(h)
    for j in range(g, h):
        q[j] = sum(p * m.delta(t, (j + 1) / 12) for t, p in zip(flights, w) if 12 * t < j + 1)
    return cash(q)


def stock(m, months=44):
    a = m.S(m.t) - m.S(m.t + months / 12)
    return setup(m, a / a.sum())


rows = []
for L in range(3, 8):
    for k in (2, 3, 5):
        z = stock(Model(L, k))
        cost = [extra_cny(z, g) for g in GAPS]
        step = -np.diff(cost)
        rows.append(dict(
            mean_years=L, shape=k,
            **{f'saving_{a}_{b}_months': round(s, 4) for a, b, s in zip(GAPS, GAPS[1:], step)},
            one_year_reduction_pct=round(100 * (1 - cost[4] / cost[0]), 2),
            declines_throughout=bool(np.all(np.diff(step) < 0)),
        ))

with (HERE / 'marginal_savings_by_lifetime.csv').open('w', encoding='utf-8-sig', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0]))
    wr.writeheader()
    wr.writerows(rows)

for r in rows:
    steps = ' '.join(f'{v:6.2f}' for key, v in r.items() if key.startswith('saving_'))
    print(f"L={r['mean_years']} k={r['shape']}  {steps}  one year -{r['one_year_reduction_pct']:.1f}%  "
          f"{'declines throughout' if r['declines_throughout'] else 'NOT monotone'}")
print(sum(r['declines_throughout'] for r in rows), 'of', len(rows), 'combinations decline throughout')
