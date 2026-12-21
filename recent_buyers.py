"""Monthly purchase cohorts for the July to October 2025 sensitivity check."""
from pathlib import Path
import copy
import csv
import numpy as np
from model import Model

def setup(m,w):
    y=copy.copy(m)
    y.w=w
    y.surv=np.cumsum(w[::-1])[::-1]
    y.meanr=np.cumsum((w*m.t)[::-1])[::-1]
    return y

def exposures(m,months_from_buy,window=3):
    """At 1 April 2027 compare a stationary stock and a buy-date cohort.
    Use every natural replacement since first purchase. For the within-window
    subdistribution keep only devices whose most recent purchase was in the window.
    Zero advance compliance before the test and common device life distributions.
    """
    if not months_from_buy:
        return m,setup(m,(m.S(m.t)-m.S(m.t+window/12))/m.S(m.t).sum()),window/12/m.L
    n=round(m.m*months_from_buy/12)
    b=n-round(m.m*window/12)
    assert b>0
    # Expected mass of renewal purchases on the grid incl initial purchase at 0.
    u=np.diff(m.g[:n+1],prepend=0.)
    u[-1]*=.5
    v=u.copy()
    v[:b]=0.
    v[b]*=.5
    # Each renewal contributes once if that unit survives to the cutoff.
    # The convolution distributes its residual lifetime among future cells.
    f=-np.diff(m.S(np.arange(n+len(m.t)+1)/m.m))
    def resid(z):return np.convolve(z,f)[n:n+len(m.t)]
    full=resid(u)
    norm=full.sum()
    assert abs(norm-1)<2e-5
    recent=resid(v)
    assert np.all(recent<=full+1e-12)
    return setup(m,full/norm),setup(m,recent/norm),v.sum()

def outcomes(y,delay=0):
    flights=delay+(np.arange(12)+.5)/12
    ind=np.rint(flights*y.m).astype(int)
    early=y.surv[ind].mean()
    lost=np.mean(y.meanr[ind]-y.surv[ind]*flights)
    t=np.arange(1,121)/12
    q=np.array([np.mean([y.delta(f,h) for f in flights]) for h in t])
    prices=181+(269-181)*np.exp2(-(t-1/24+103/365.25)/2)
    return early,lost,q[-1],np.dot(prices,np.diff(q,prepend=0))


def main():
    model = Model(5, 3)
    rows = []
    for year in (2027, 2028, 2029):
        for month in (None, 7, 8, 9, 10):
            age = 28 - month if month else 0
            cohort, _, _ = exposures(model, age)
            early, lost, q, cost = outcomes(cohort, year - 2027)
            if month is None:
                reference = cost
            rows.append([year, f'2025-{month:02}' if month else 'stationary',
                         100*early, lost, 100*q, cost, 2.33*q, 100*(cost/reference-1)])
    with (Path(__file__).parent/'results/recent_buyers.csv').open('w',newline='',encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow("april_start purchase_month early_per100 travel_years_forgone extra_per100 extra_cny_person kg_CO2e_person pct_above_mixed_ages".split())
        writer.writerows(rows)


if __name__ == '__main__':
    main()
