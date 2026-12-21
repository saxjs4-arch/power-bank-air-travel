"""Supplementary Figure S1. Historical sales and passenger traffic."""
import csv
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import StrMethodFormatter
from matplotlib.colors import LinearSegmentedColormap, Normalize

P = Path(__file__).resolve().parent
DEST = P / 'Figures'
DEST.mkdir(exist_ok=True)


def read(stem, folder='results'):
    with (P / folder / (stem + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


navy, blue, light = '#103F70', '#257EB9', '#81BADF'
orange, brown, ink = '#DE671D', '#894120', '#152E48'
grid = '#DAE5EF'
mpl.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'DejaVu Sans'],
    'pdf.fonttype': 42, 'svg.fonttype': 'none', 'svg.hashsalt': 'powerbanks',
    'axes.spines.right': False, 'axes.spines.top': False, 'axes.edgecolor': ink,
    'axes.linewidth': .6, 'axes.labelcolor': ink, 'text.color': ink,
    'xtick.color': ink, 'ytick.color': ink, 'font.size': 7,
    'xtick.labelsize': 6.7, 'ytick.labelsize': 6.7,
    'xtick.major.size': 2.4, 'ytick.major.size': 2.4,
    'xtick.major.pad': 3, 'ytick.major.pad': 3,
    'legend.fontsize': 6.7, 'legend.frameon': False, 'legend.columnspacing': 1.25,
    'legend.handlelength': 1.55, 'legend.handletextpad': .45,
    'axes.labelpad': 4, 'axes.labelsize': 7.2, 'lines.linewidth': 1.35,
})


def canvas(titles):
    fig, axes = plt.subplots(2, 2, figsize=(180 / 25.4, 130 / 25.4))
    fig.subplots_adjust(top=.848, bottom=.108, left=.098, right=.964, hspace=.690, wspace=.34)
    for i, (ax, title) in enumerate(zip(axes.flat, titles)):
        ax.grid(axis='y', color=grid, linewidth=.50)
        ax.set_axisbelow(True)
        ax.text(-.205, 1.331, 'abcd'[i], transform=ax.transAxes, weight='bold', fontsize=9.3)
        ax.text(0, 1.331, title, transform=ax.transAxes, weight='bold', fontsize=7.65)
    return fig, list(axes.flat)


def legend(ax, n=3, **kwargs):
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1.082), ncols=n,
              borderaxespad=0, borderpad=0, **kwargs)


def line(ax, x, y, color, label, mark='o', style='-', **kwargs):
    ax.plot(x, y, color=color, label=label, marker=mark, mec='white',
            mew=.45, ms=4.25, ls=style, **kwargs)


def export(fig, axes, index):
    fig.canvas.draw()
    q = np.array([a.get_window_extent().bounds for a in axes])
    assert max(np.ptp(q[:, 2]), np.ptp(q[:, 3]), np.ptp(q[:2, 1]),
               np.ptp(q[2:, 1]), np.ptp(q[::2, 0]), np.ptp(q[1::2, 0])) < .05
    fig.savefig(DEST / f'Figure_{index}.pdf', dpi=600)
    fig.savefig(DEST / f'Figure_{index}.svg', dpi=600)
    fig.savefig(DEST / f'Figure_{index}.png', dpi=600)
    fig.savefig(DEST / f'Figure_{index}.tiff', dpi=600, pil_kwargs={'compression': 'tiff_lzw'})
    plt.close(fig)


def historical():
    fig, axes = canvas(['Domestic air travel in mainland China', 'Online power bank sales',
                        'Sales above seasonal estimates', 'Devices left at two Beijing airports'])
    a, b, c, d = axes
    market = read('F1_market')
    assert len(market) == 18
    for ax, key, ylabel, ylim in [(a, 'passenger_m', 'Passenger trips (million)', (46, 73)),
                                  (b, 'online_m', 'Online sales (million units)', (2.7, 6))]:
        for yr, col, mark, ls in [('2024', blue, 's', '--'), ('2025', orange, 'o', '-'),
                                  ('2026', navy, '^', ':')]:
            rows = [r for r in market if r['year'] == yr]
            months = [int(r['month']) for r in rows]
            assert months == list(range(5, 11))
            y = [float(r[key]) for r in rows]
            assert min(y) > ylim[0] and max(y) < ylim[1]
            line(ax, months, y, col, yr, mark, ls, lw=1.65 if yr == '2025' else 1.3)
        ax.set(xticks=range(5, 11), xticklabels=['May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct'],
               ylabel=ylabel, ylim=ylim, xlim=(4.78, 10.22), xlabel='Calendar month')
        legend(ax)
    controls = read('F1_comparators')
    sales = np.array([[float(r[k + '_m']) for k in ['jul', 'aug', 'sep', 'oct']]
                      for r in controls])
    assert sales.shape == (18, 4) and sales.min() > 0 and sales.max() < 2.4
    selected = [i for i, r in enumerate(controls) if r['reference'] == '2024'
                and r['base'] == 'June' and float(r['elasticity']) == 0]
    assert len(selected) == 1
    for i, y in enumerate(sales):
        if i != selected[0]:
            c.plot(range(7, 11), y, color=light, lw=.77, alpha=.86)
    line(c, range(7, 11), sales[selected[0]], navy, '2024, June baseline', lw=1.65)
    c.set(xlim=(6.8, 10.2), xticks=range(7, 11), xticklabels=['Jul', 'Aug', 'Sep', 'Oct'],
          ylim=(0, 2.4), ylabel='Sales difference (million units)', xlabel='Month in 2025')
    legend(c, 2, handles=[Line2D([], [], color=light, label='Other benchmarks'),
                          Line2D([], [], color=navy, label='2024, June baseline')])
    # Only the comparable two-airport series. The separately listed Capital
    # records overlap this total. Storage and interception are other outcomes.
    combined = [r for r in read('airports', 'inputs') if r['机场'] == '北京首都与大兴合计'
                and r['统计量'] == '旅客自弃件数']
    assert [r['日期或时段'] for r in combined] == ['2025-06-28', '2025-07-01', '2025-07-10']
    assert all('下限' in r['报道限定'] for r in combined)
    daily = [int(r['件数或边界']) for r in combined]
    d.bar(range(3), daily, color=navy, width=.49)
    d.set(xlim=(-.55, 2.55), ylim=(0, 19000), yticks=range(0, 18000, 4000),
          xticks=range(3), xticklabels=['28 Jun', '1 Jul', '10 Jul'],
          xlabel='Reported date in 2025', ylabel='Devices left at security')
    d.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
    d.text(0, 1.095, 'Capital and Daxing airports combined', transform=d.transAxes,
           fontsize=6.8, color=ink)
    for j, value in enumerate(daily):
        d.text(j, value + 580, f'{value:,}+', fontsize=7, weight='bold', color=navy, ha='center')
    export(fig, axes, 'S1')


if __name__=='__main__':
    historical()
