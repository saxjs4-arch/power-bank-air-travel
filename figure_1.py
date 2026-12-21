"""Figure 1. Policy timeline, purchase example and cumulative net purchases."""
import csv
from pathlib import Path

import matplotlib as mpl
mpl.use('Agg')
import numpy as np
from matplotlib import font_manager as fm, pyplot as plt
from matplotlib.patches import Polygon, Rectangle

HERE = Path(__file__).resolve().parent
DATA = HERE / 'Data'
navy, mid, light, pale, amber, clay, ink, grid = '#103B6A', '#2479B5', '#8FC4E5', '#DCEBF6', '#D9681C', '#884225', '#162E47', '#D9E5F0'
warm = '#FBE9D9'


def load(name):
    with (DATA / name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def yr(y, m, d=1):
    return y + (m - 1) / 12 + (d - 1) / 365


face='Arial' if any(f.name == 'Arial' for f in fm.fontManager.ttflist) else 'DejaVu Sans'
mpl.rcParams.update({'font.family': [face, 'DejaVu Sans'], 'pdf.fonttype': 42, 'svg.fonttype': 'none', 'text.color': ink,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .62, 'axes.edgecolor': ink,
                     'axes.labelcolor': ink, 'axes.labelsize': 7.3, 'axes.labelpad': 4, 'font.size': 7,
                     'xtick.color': ink, 'ytick.color': ink, 'xtick.labelsize': 6.8, 'ytick.labelsize': 6.8,
                     'xtick.major.pad': 3, 'ytick.major.pad': 3, 'xtick.major.size': 2.4, 'ytick.major.size': 2.4,
                     'legend.fontsize': 6.65, 'legend.frameon': False, 'legend.handlelength': 1.8, 'legend.handletextpad': .45})

H = 150
fig = plt.figure(figsize=(180 / 25.4, H / 25.4))
gs = fig.add_gridspec(2, 2, left=.095, right=.971, top=1 - 14 / H, bottom=13 / H, wspace=.30, hspace=.50, height_ratios=[1, 1.12])
a, b, c = fig.add_subplot(gs[0, :]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])


def head(ax, letter, title):
    w = ax.get_position().width
    ax.text(-.076 / w, 1.09, letter, size=10.1, va='center', weight='bold', fontfamily='DejaVu Sans', transform=ax.transAxes)
    ax.text(-.0015 / w, 1.09, title, weight='bold',size=8.1, va='center', transform=ax.transAxes)


def bar(ax, x0, x1, y, h, color, text=None, tc=ink, size=6.6, **kw):
    ax.add_patch(Rectangle((x0, y - h / 2), x1 - x0, h, facecolor=color, edgecolor=kw.pop('edgecolor', 'none'), lw=kw.pop('lw', 0), **kw))
    if text:
        ax.text((x0 + x1) / 2, y, text, ha='center', va='center', color=tc, size=size)


# a 时间线
head(a, 'a', 'When the rules for sale and air travel change')
T0, T1 = yr(2027, 4), yr(2029, 7)
a.set(xlim=(2021.55, 2030.12), ylim=(.25, 3.9), yticks=[], xticks=range(2023, 2031))
a.spines['left'].set_visible(False); a.spines['bottom'].set_bounds(2023, 2030)
for y, name in ((3.25, 'Sales'), (2.25, 'Air travel'), (.95, 'Older 3C\npower banks')):
    a.text(2021.6, y, name, va='center', size=7, linespacing=1.25)
bar(a, yr(2023, 8), yr(2024, 8), 3.25, .44, pale, '3C applications', size=6.0)
bar(a, yr(2024, 8), T0, 3.25, .44, light, '3C certification required for sale')
bar(a, T0, 2030.06, 3.25, .44, navy, 'New standard required for sale (3C+)', 'white')
bar(a, yr(2025, 6, 28), T0, 2.25, .44, light, '3C mark required to fly')
bar(a, T0, T1, 2.25, .44, warm, edgecolor=amber, lw=.6)
bar(a, T1, 2030.06, 2.25, .44, navy)
for k in range(10):
    x = T0 + k / 4
    if k in (0, 4, 8):
        a.scatter([x], [2.25], s=30, color=[navy, amber, clay][k // 4], edgecolor='white', lw=.6, zorder=5)
    else:
        a.plot([x, x], [2.17, 2.33], color=amber, lw=.8)
a.text(T0 + .08, 2.64, 'Ten possible dates for checks to start', ha='left', va='center', size=6.6, color=amber)
a.annotate('', (T0 + 1, 1.78), (T0, 1.78), arrowprops=dict(arrowstyle='<->', color=ink, lw=.7, shrinkA=0, shrinkB=0))
a.text(T0 + 1.08, 1.78, 'Transition (12 months shown)', va='center', size=6.6)
a.scatter([yr(2026, 12, 11)], [1.92], marker='^', s=22, color=amber, zorder=5)
a.text(yr(2026, 12, 11) - .1, 1.74, 'Draft rules\nDecember 2026', ha='right', va='center', size=6.4, linespacing=1.2)
bar(a, yr(2023, 8), T0, .95, .44, mid, 'Bought between August 2023 and March 2027', 'white')
rows = load('Table1_fixed.csv')
gx = np.array([T0 + float(r['gap_months']) / 12 for r in rows]); share = np.array([float(r['early_per100']) / 100 for r in rows])
a.add_patch(Polygon(np.r_[np.c_[gx, .73 + .44 * share], np.c_[gx[::-1], np.full(len(gx), .73)]], facecolor=light, edgecolor='none'))
a.text(T0 + .08, .86, f'{100 * share[0]:.0f}%', va='center', size=6.6)
a.text(T1 + .06, .86, f'{100 * share[-1]:.0f}%', va='center', size=6.6)
a.text(T0 + .08, .55, 'Share still needing early replacement', va='center', size=6.6)
a.plot([T0, T0], [.42, 3.66], color=ink, lw=.7, ls=(0, (3, 2)), zorder=1)
a.text(T0, 3.78, 'New standard takes effect on 1 April 2027', ha='center', va='center', size=6.6)

# b 一名旅客（示例：2025年7月购入，每台使用4.5年，2027年7月首次接受查验）
head(b, 'b', 'One traveller’s purchases')
b.set(xlim=(2025, 2038.6), ylim=(.55, 3.12), yticks=[], xticks=range(2025, 2038, 2))
b.spines['left'].set_visible(False); b.spines['bottom'].set_bounds(2025, 2037)
BUY, LIFE, F, END, XR = 2025.5, 4.5, 2027.5, yr(2037, 4), 2038.6
R = BUY + LIFE
for x, y0 in ((R, 1.39), (R + LIFE, 1.70)):
    for seg in ([y0, 2.30], [.96, 1.13]):
        b.plot([x, x], seg, color='#9AA9BA', lw=.6, ls=(0, (1, 2)), zorder=0)
bar(b, BUY, R, 2.72, .26, light, '3C, bought in 2025')
b.text(R + .35, 2.72, 'Current rules, 2 purchases', va='center', size=6.8)
for k in range(2):
    bar(b, R + k * LIFE, min(R + (k + 1) * LIFE, XR), 2.43, .26, navy, '3C+', 'white', edgecolor='white', lw=.8)
bar(b, BUY, F, 1.55, .26, light)
bar(b, F, R, 1.55, .26, 'white', 'At home', edgecolor=mid, lw=.6, ls=(0, (2.5, 1.8)))
b.text(R + .15, 1.55, 'Apr 2027 checks, 3 purchases', va='center', size=6.35)
for k in range(3):
    bar(b, F + k * LIFE, min(F + (k + 1) * LIFE, XR), 1.26, .26, amber if k == 2 else navy, None if k == 2 else '3C+', 'white',
        edgecolor='white', lw=.8)
b.plot([F, F], [1.13, 1.86], color=amber, lw=.9)
b.text(F, 1.98, 'First check', ha='center', va='center', size=6.1, color=amber)
for x in (R, R + LIFE):
    b.annotate('', (x - (R - F), 1.0), (x, 1.0), arrowprops=dict(arrowstyle='->', color=ink, lw=.65, shrinkA=0, shrinkB=0))
    b.text(x - (R - F) / 2, .82, '2.5 yr earlier', ha='center', va='center', size=6.5)
b.plot([END, END], [1.0, 2.9], color=ink, lw=.7, ls=(0, (3, 2)), zorder=6)
b.text(XR, .82, 'One extra unit', ha='right', va='center', size=6.1, color=amber)
b.text(XR, 3.04, 'End of March 2037', ha='right', va='center', size=6.5)

# c 累计Net increase量
head(c, 'c', 'Extra purchases per 100 affected travellers')
paths = load('S_purchase_paths.csv')
c.hlines(range(0, 101, 20), 2027, yr(2037, 4), color=grid, lw=.5, zorder=0)
for start, col, ls, lab in (('2027-04-01', navy, '-', 'Apr 2027'), ('2028-04-01', amber, '--', 'Apr 2028'), ('2029-04-01', clay, '-.', 'Apr 2029')):
    r = [x for x in paths if x['start'] == start]
    x = T0 + np.array([float(v['month']) for v in r]) / 12; y = np.array([float(v['net_per100']) for v in r])
    c.plot(x, y, color=col, ls=ls, lw=1.9 if col == navy else 1.45, label=lab)
    c.scatter(x[-1:], y[-1:], s=21, color=col, edgecolor='white', lw=.5, zorder=5, clip_on=False)
    c.text(x[-1] + .25, y[-1], f'{y[-1]:.0f}', va='center', size=6.8, color=col)
    if col == navy:
        c.text(x[12] + .4, y[12], f'{y[12]:.0f} after one year', size=6.6, va='center')
c.text(yr(2037, 4)-.6, 68, 'Net increase', ha='center', va='center', size=6.6)
c.text(2030.7, 8, 'Planned purchases narrow the gap', size=6.6, va='center')
c.set(xlim=(2027, 2038.3), ylim=(0, 114), xticks=range(2027, 2038, 2), yticks=range(0, 101, 20), ylabel='Net additional purchases')
c.spines['bottom'].set_bounds(2027, 2037); c.spines['left'].set_bounds(0, 100)
c.legend(loc='center left', bbox_to_anchor=(.0, 108 / 114), ncols=3, columnspacing=1.1, handlelength=1.6, borderaxespad=0, borderpad=0)

fig.canvas.draw()
out = HERE / 'Figures'
out.mkdir(exist_ok=True)
for ext in ('pdf', 'svg'):
    fig.savefig(out / f'Figure_1.{ext}')
fig.savefig(out / 'Figure_1.png', dpi=600)
fig.savefig(out / 'Figure_1.tiff', dpi=600, pil_kwargs={'compression': 'tiff_lzw'})
print('saved', out / 'Figure_1.*')
plt.close(fig)
