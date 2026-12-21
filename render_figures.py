"""Render the publication figures after running reproduce.py or model_to_plots.py.

Python 3.12, Matplotlib 3.11, NumPy 2 and Pillow. Run python render_figures.py
from this directory. No downloads. Set --lang EN or --lang ZH to select one.
"""
from __future__ import annotations
from pathlib import Path
import argparse, csv, json, sys, os
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt, font_manager as fm
from matplotlib.patches import Patch, Rectangle
from matplotlib.lines import Line2D
from matplotlib.ticker import StrMethodFormatter
from matplotlib.transforms import ScaledTranslation
HERE=Path(__file__).resolve().parent
DATA=HERE/'Figure_data'
OUT=HERE/'Figures'
MM=72/25.4
width_mm=180
W=width_mm*MM
NAVY='#0C416F'
INK='#152D44'
MID='#2679B0'
BLUE='#589AC7'
PALE='#ACD4EC'
COOL='#D6E9F5'
SLATE='#425D74'
AX='#7791A6'
GRID='#DCE6EF'
BROWN='#8A462C'
ORANGE='#DC671D'
AMBER='#F8B366'
RUST='#B64C13'
SOFT='#FFF0E1'
DASH=(0,(4.3,1.85))
DOT=(0,(1.05,1.45))
CHAIN=(0,(4.1,1.5,1.15,1.5))
LOOK={3:(MID,DASH,1.28),4:(BLUE,DOT,1.3),5:(NAVY,'-',2.05),6:(ORANGE,CHAIN,1.28),7:(BROWN,(0,(6,2)),1.22)}
ALT=[(NAVY,'-',1.9),(ORANGE,DASH,1.55),(BROWN,CHAIN,1.4)]
NET=[(NAVY,'-',1.9),(ORANGE,DASH,1.55),(MID,CHAIN,1.45)]
LANG='EN'
def t(en,cn):return cn if LANG=='ZH' else en
def rows(s):
    with (DATA/('Fig_'+s+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.reader(f))[1:]
def num(s,cols=None):
    r=rows(s)
    if cols is None:cols=range(len(r[0]))
    return np.asarray([[float(row[i]) for row in r] for i in cols])
def config(lang):
    global LANG
    LANG=lang
    fonts={f.name for f in fm.fontManager.ttflist}
    chosen='Arial' if 'Arial' in fonts else 'DejaVu Sans'
    cn=next((n for n in ['Arial Unicode MS','Microsoft YaHei','Noto Sans CJK SC','Source Han Sans SC','Hiragino Sans GB'] if n in fonts),None)
    if lang=='ZH' and not cn:raise ValueError('Install a Simplified Chinese font such as Microsoft YaHei or Noto Sans CJK SC.')
    family=[chosen,'DejaVu Sans']+([cn] if lang=='ZH' else [])
    mpl.rcParams.update({'font.family':family,'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'pb361',
     'figure.facecolor':'white','axes.facecolor':'white','savefig.facecolor':'white','font.size':7.6,
     'axes.spines.right':False,'axes.spines.top':False,'axes.spines.left':False,'axes.spines.bottom':True,
     'axes.linewidth':.63,'axes.edgecolor':AX,'axes.labelcolor':SLATE,'axes.labelsize':7.5,'axes.labelpad':4.1,
     'text.color':INK,'xtick.color':SLATE,'ytick.color':SLATE,'xtick.labelsize':7.15,'ytick.labelsize':7.15,
     'xtick.major.size':2.5,'xtick.major.width':.52,'ytick.major.size':0,'xtick.major.pad':3.1,'ytick.major.pad':4.0,
     'legend.frameon':False,'legend.fontsize':7.05,'legend.handlelength':1.7,'legend.handletextpad':.48,'legend.columnspacing':1.28,
     'legend.borderaxespad':0,'legend.borderpad':0,'lines.solid_capstyle':'round','lines.dash_capstyle':'butt','axes.axisbelow':True})
def shift(a,x,y):
    return a.transAxes+ScaledTranslation(x/72,y/72,a.figure.dpi_scale_trans)
def txt(a,x,y,msg,c=INK,fs=7.4,bold=False,ha='left',va='center',**kw):
    return a.text(x,y,msg,fontsize=fs,color=c,weight='bold' if bold else 'normal',ha=ha,va=va,zorder=8,**kw)
def head(a,i,title,y=28,left=35):
    txt(a,0,1,i,INK,10.9,True,transform=shift(a,-left,y+.25))
    txt(a,0,1,title,INK,9.05,True,transform=shift(a,-10,y))
def note(a,msg,fs=7.35):
    txt(a,0,1,msg,SLATE,fs,transform=shift(a,-10,11.3))
def key(a,labels,colors=None,lines=None,fs=7.05,spacing=1.14,handle=1.55,left=-10,dy=11.2):
    handles=([Patch(facecolor=c,edgecolor='none')for c in colors] if colors else
        [Line2D([0],[0],color=c,ls=ls,lw=w)for c,ls,w in lines])
    return a.legend(handles,labels,loc='center left',bbox_to_anchor=(0,1),bbox_transform=shift(a,left,dy),
        ncols=len(labels),fontsize=fs,handlelength=handle,columnspacing=spacing,labelcolor=SLATE)
def grid(h=133,top=45,bottom=32,gutter=69,left=44,right=15,gap=55):
    height=h*MM;fig=plt.figure(figsize=(W/72,height/72),dpi=300)
    aw=(W-left-right-gap)/2; ah=(height-top-bottom-gutter)/2
    g=fig.add_gridspec(2,2,left=left/W,right=1-right/W,top=1-top/height,bottom=bottom/height,
                      wspace=gap/aw,hspace=gutter/ah)
    return fig,[fig.add_subplot(g[i,j])for i in range(2)for j in range(2)]
def axes(a,xrange,yrange,xt,yt,xl='',yl='',lines=True):
    a.set(xticks=xt,yticks=yt,xlim=xrange,ylim=yrange,xlabel=xl,ylabel=yl)
    if lines:a.grid(axis='y',color=GRID,lw=.52)
    a.tick_params(axis='x',color=AX)
def emph(a,v):
    for tick,y in zip(a.get_xticklabels(),a.get_xticks()):
        if y in v:tick.set_color(NAVY);tick.set_weight('bold')
def line(a,x,y,style,z=3,**kw):
    c,ls,lw=style
    return a.plot(x,y,color=c,linestyle=ls,lw=lw,zorder=z,**kw)[0]
def mark(a,x,y,c=NAVY,s=24,m='o'):
    a.scatter(x,y,s=s,color=c,marker=m,zorder=6,edgecolor='white',lw=.7,clip_on=False)
def tag(a,x,y,lab,dx=0,dy=7,c=NAVY,fs=7.45,ha='center'):
    return a.annotate(lab,xy=(x,y),xytext=(dx,dy),textcoords='offset points',color=c,
                      weight='bold',fontsize=fs,va='center',ha=ha,zorder=8,annotation_clip=False)
def months():return t('Transition period (months)','缓冲期（月）')
def netkey(a):
    key(a,[t('Fixed, 3 yr','固定，3年'),t('Fixed, 5 yr','固定，5年'),t('Smaller network, 3 yr','缩减投放，3年')],lines=NET,spacing=1.12,handle=1.72)
def export(fig,ident,args):
    path=(OUT if LANG=='EN' else OUT/'ZH')/('Figure_'+ident)
    path.parent.mkdir(exist_ok=True,parents=True)
    fig.canvas.draw()
    if args.audit:
        from audit_panel_alignment import require_matplotlib_panel_alignment
        test=OUT/'QA'/LANG
        test.mkdir(exist_ok=True,parents=True)
        require_matplotlib_panel_alignment(fig,json_out=test/(path.stem+'.alignment.json'),
                 tolerance_pt=1.5,gutter_tolerance_pt=1.5,require_panel_labels=True,strict=True)
    fig.savefig(path.with_suffix('.pdf'),dpi=600,metadata={'CreationDate':None,'Title':'Figure '+ident})
    if not args.preview:
        fig.savefig(path.with_suffix('.svg'),metadata={'Date':None})
        fig.savefig(path.with_suffix('.png'),dpi=600)
        fig.savefig(path.with_suffix('.tiff'),dpi=600,pil_kwargs={'compression':'tiff_lzw'})
    plt.close(fig)

def fig3():
    fig,arr=grid(132,top=60,gutter=61,bottom=32)
    a,b,c,d=arr
    fig.text(.5,1-12/(132*MM),t('High-demand scenario     97.24 million affected travellers across China, April 2027 to March 2037',
        '高需求情景     全国9,724万名受影响旅客，2027年4月至2037年3月'),ha='center',va='center',fontsize=8.05,color=NAVY,weight='bold')
    for ax,i,label in zip(arr,'abcd',[t('When travellers replace power banks','旅客何时换购充电宝'),t('Household spending and savings','全国家庭额外支出与节省的费用'),
        t('Net additional purchases','净增购量'),t('Emissions from additional purchases','净增购带来的碳排放')]):head(ax,i,label)
    x,early,planned,extra,saved=num('3ab',[0,2,3,4,5])
    x2,y3,y5,y7=num('3c');x3,up,end,total=num('3d')
    assert np.allclose(early+planned,97.24) and np.allclose(extra+saved,extra[0])
    assert np.array_equal(x,x2) and np.array_equal(x,x3) and np.allclose(up+end,total)
    z=LANG=='ZH'
    if z:
        early*=100;planned*=100;extra*=10;saved*=10
        y3*=100;y5*=100;y7*=100;up/=10;end/=10;total/=10
    key(a,[t('Early for a flight','为乘机提前换购'),t('As planned','按原计划换购')],[NAVY,PALE])
    key(b,[t('Extra vs current rules','比现行规定多花'),t('Savings vs Apr 2027','比2027年4月查验少花')],[NAVY,AMBER])
    key(c,[t('3 yr','3年'),t('5 yr (baseline)','5年（基准）'),t('7 yr','7年')],lines=[LOOK[i]for i in (3,5,7)],handle=2.1,spacing=1.55)
    key(d,[t('Materials and production','原材料和生产'),t('End of life','废弃处理')],[MID,PALE])
    tops=[100,16,80,150] if not z else [10000,160,8000,15]
    steps=[20,4,20,30] if not z else [2000,40,2000,3]
    for ax,top,step,yl in zip(arr,tops,steps,[t('Travellers (million)','旅客人数（万人）'),t('Spending (billion yuan)','家庭支出（亿元）'),t('Power banks (million)','充电宝（万台）'),t('Emissions (kt CO₂e)','排放量（万吨 CO₂e）')]):
        axes(ax,(-1.62,28.62),(0,top),x,np.arange(0,top+.1,step),months() if ax in (c,d) else '',yl)
        if z and top>=1000:ax.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
        emph(ax,[0,12,24])
    for ax,ys,us,c1,c2 in [(a,early,planned,NAVY,PALE),(b,extra,saved,NAVY,AMBER),(d,up,end,MID,PALE)]:
        ax.bar(x,ys,width=2.66,color=c1,lw=0);ax.bar(x,us,bottom=ys,width=2.66,color=c2,lw=0)
    for n,ys in [(7,y7),(3,y3),(5,y5)]:line(c,x,ys,LOOK[n],z=5 if n==5 else 3)
    ix=np.array([0,4,8])
    mark(c,x[ix],y5[ix])
    for i in ix:
        tag(a,x[i],early[i],format(early[i],'.0f' if z else '.1f'),0,-7.9,'white',6.55)
        tag(b,x[i],extra[i],format(extra[i],'.1f' if z else '.2f'),0,-8,'white',6.48)
        if i:tag(b,x[i],extra[i]+saved[i]/2,format(saved[i],'.1f' if z else '.2f'),0,0,'#66310B',6.55)
        tag(c,x[i],y5[i],format(y5[i],',.0f' if z else '.1f'),0,-8.25 if i!=8 else -15.4,NAVY,7.1)
        tag(d,x[i],total[i],format(total[i],'.2f' if z else '.1f'),0,6.1,NAVY,7.05)
    return fig

def panel_ab(a, b):
    x, demand, *a_cols = num('4a')
    A = {e: a_cols[2*i:2*i+2] for i,e in enumerate((5,10,20))}
    g, *b_cols = num('4b')
    B = dict(zip((5,10,15,20,25,22,24), b_cols))
    assert len(x) == 31 and len(g) == 34 and A[10][0][15] == 22
    head(a, 'a', t('New charging ports needed at peak times', '高峰时每百座需要增设多少个充电接口？'), y=42)
    head(b, 'b', t('When do savings cover the cost of ports?', '机场充电服务需要覆盖多少人？'), y=42)
    existing = {5: '#D06014', 10: NAVY, 20: '#368AC2'}
    newstyles = {5: ('#589BCD', (0, (2, 1.5)), 1.35), 10: ('#2276B2', (0, (5, 1.7)), 1.43), 15: (NAVY, '-', 1.75), 20: (BROWN, (0, (4, 1.4, 1, 1.4)), 1.45), 25: ('#D56214', '-', 1.75), 22: ('#724129', (0, (1.1, 1.6)), 1.26), 24: ('#E89323', (0, (4, 1.35)), 1.17)}
    handles = [Line2D([0], [0], lw=1.8, color=c) for c in existing.values()]
    ak = a.legend(handles, [t(f'{e} existing ports', f'已有{e}个可用接口') for e in existing], loc='center left', ncols=3, bbox_to_anchor=(0, 1), bbox_transform=shift(a, -10, 26.7), labelcolor=SLATE, handlelength=1.5, fontsize=7.05, columnspacing=1.45)
    a.add_artist(ak)
    handles = [Line2D([0], [0], marker='o', color=SLATE, lw=0, ms=4.2, mew=1, mfc=c) for c in [SLATE, 'white']]
    a.legend(handles, [t('Mean availability', '按平均可用率配置'), t('At least 95% reliability', '满足需求的概率至少为95%')], loc='center left', ncols=2, bbox_to_anchor=(0, 1), bbox_transform=shift(a, -10, 11.5), labelcolor=SLATE, handlelength=1.5, fontsize=7.15, columnspacing=2.65)
    axes(a, (-0.35, 30.3), (-0.35, 34), range(0, 31, 5), range(0, 31, 5), t('Users plugged in until boarding (out of 30)', '持续占用接口至登机的人数（共30人）'), t('New ports per 100 seats', '每百座需新增的接口数（个）'))
    a.grid(False, axis='y')
    a.hlines([5, 15, 20, 25], -0.35, 30.3, color=GRID, lw=0.52, zorder=0)
    a.hlines([10, 30], [-0.35, -0.35], [15, 12.35], color=GRID, lw=0.52, zorder=0)
    a.hlines([10, 30], [17.65, 15], [30.3, 30.3], color=GRID, lw=0.52, zorder=0)
    a.vlines(15, 0, 32, color=AX, ls=(0, (1.7, 1.7)), lw=0.72, zorder=1)
    for e, colour in existing.items():
        lo, hi = A[e]
        line(a, x, lo, (colour, '-', 1.65), drawstyle='steps-mid')
        mark(a, 15, lo[15], colour, 22)
        a.scatter([15], [hi[15]], s=19.5, facecolor='white', edgecolor=colour, lw=1.2, zorder=7)
        ink = {5: '#B24F11', 10: NAVY, 20: '#216899'}[e]
        tag(a, 15, lo[15], str(int(lo[15])), 11.9, {5: -2.4, 10: -2.4, 20: -3.2}[e], ink, 7.5)
        tag(a, 15, hi[15], str(int(hi[15])), -10.7, {5: 1.25, 10: -3.2, 20: 2.35}[e], ink, 7.5)
    emph(a, [15])
    axes(b, (2, 36.65), (0, 22), [3, 6, 12, 18, 24, 30, 36], [0, 5, 10, 15, 20], t('Time without needing a personal power bank (months)', '可暂不自备充电宝的时间（月）'), t('Required coverage (%)', '需覆盖的受影响旅客比例（%）'), False)
    b.hlines([5, 10, 15, 20], 2, [36.65, 16.1, 16.1, 16.1], color=GRID, lw=0.52, zorder=0)
    nums = [25, 20, 15, 10, 5]
    ix = np.where(g == 12)[0].item()
    b.vlines(12, 0, 8.4, color=AX, ls=(0, (1.7, 1.7)), lw=0.72, zorder=1)
    for n in nums:
        line(b, g, B[n], newstyles[n])
        mark(b, 12, B[n][ix], newstyles[n][0], 15)
    emph(b, [12])
    txt(b, 0, 1, t('Household savings match ten-year airport costs', '全国家庭节省的费用等于机场十年改造和运营成本'), SLATE, 7.35, transform=shift(b, -10, 26.7))
    txt(b, 0, 1, t('12-month benchmarks', '可替代一年时的参照值'), SLATE, 7.12, transform=shift(b, -10, 11.5))
    for j, n in enumerate((22, 24)):
        txt(b, 0, 1, t(f'{n} ports  {B[n][ix]:.2f}%', f'增设{n}个  {B[n][ix]:.2f}%'), NAVY, 7.16, True, transform=shift(b, 77 + 65 * j, 11.5))
    txt(b, 18.2, 20.7, t('New per 100 seats', '每百座新增'), SLATE, 7.0, True)
    txt(b, 36.4, 20.7, t('At 12 mo', '一年'), SLATE, 7.0, True, 'right')
    b.hlines(19.42, 18.2, 36.4, color=AX, lw=0.56, zorder=0)
    for k, n in enumerate(nums):
        v = 17.86 - 2.23 * k
        line(b, [18.25, 21.65], [v, v], newstyles[n])
        txt(b, 24.85, v, t(str(n), f'{n}个'), INK, 7.25, False, 'right')
        txt(b, 36.34, v, f'{B[n][ix]:.2f}%', INK, 7.38, True, 'right')

def fig4():
    extra = 15
    hh = 145 * MM + extra
    fig, arr = grid(hh / MM, top=59 + extra, gutter=74, bottom=33, left=44, right=14, gap=58)
    a, b, c, d = arr
    fig.text(0.5, 1 - 12 / hh, t('Panels b–d assume 97.24 million affected travellers. Checks start in April 2027 in b and c.', '图b至d均假设有9,724万名受影响旅客，图b、c假设2027年4月开始查验'), ha='center', va='center', fontsize=8.05, color=NAVY, weight='bold')
    head(c, 'c', t('Airport costs vs extra household spending', '机场投入占家庭额外支出的比例'))
    panel_ab(a, b)
    key(c, [t('Equipment and installation', '设备和安装'), t('Operations', '运营'), t('Ports', '固定接口')], [NAVY, PALE, ORANGE], handle=1.2, spacing=1.15)
    equip, ops, ports, combined = num('4c', [1, 2, 3, 4])
    assert np.allclose(equip + ops + ports, combined)
    pos = np.array([3, 2, 1, 0])
    axes(c, (0, 50), (-0.38, 3.72), range(0, 51, 10), [], t('Share of extra household spending (%)', '占全国家庭额外支出的比例（%）'), '', False)
    for ys, bot, col in [(equip, np.zeros(4), NAVY), (ops, equip, PALE), (ports, equip + ops, ORANGE)]:
        c.barh(pos, ys, height=0.31, left=bot, color=col, linewidth=0)
    for m, lab, cost in zip(pos, [t('Free charging ports only', '仅增设免费充电接口'), t('Ports and sharing, steady demand', '增设接口和共享服务，需求稳定'), t('Ports and sharing, lower use, same fleet', '增设接口和共享服务，需求下降，维持投放量'), t('Ports and sharing, lower use, smaller fleet', '增设接口和共享服务，需求下降，缩减投放量')], combined):
        txt(c, 0, m + 0.37, lab, INK, 7.25)
        txt(c, 50, m + 0.37, f'{cost:.2f}%', NAVY, 7.9, True, 'right')
    limits(d)
    return fig

def fig2():
    fig,arr=grid(137,top=66,gutter=63,bottom=32)
    life,x,*targets=num('2abcd',[0,1,3,4,5,6])
    labels=[t('3 yr','3年'),t('4 yr','4年'),t('5 yr (values shown)','5年（标注数值）'),t('6 yr','6年'),t('7 yr','7年')]
    handles=[Line2D([0],[0],lw=w,ls=ls,color=co,marker='o' if n==5 else None,mec='white',mew=.5,ms=4.6)for n,(co,ls,w) in LOOK.items()]
    fig.legend([Line2D([],[],lw=0)]+handles,[t('Mean device life','充电宝平均使用年限')]+labels,
               loc='center',ncols=6,bbox_to_anchor=(.478,1-13.8/(137*MM)),handlelength=2.5,columnspacing=1.85,fontsize=8,labelcolor=INK)
    titles=[t('Early replacement','提前换购的旅客占比'),t('Air-travel use lost','旧充电宝可用于乘机的时间缩短了多久'),
         t('Extra spending per affected traveller','每名受影响旅客的额外支出'),t('Extra emissions per affected traveller','每名受影响旅客的额外碳排放')]
    yl=[t('Travellers replacing early (%)','提前换购占比（%）'),t('Mean time lost (years)','人均减少的年数（年）'),t('Extra spending (yuan)','额外支出（元）'),t('Extra emissions (kg CO₂e)','额外排放（kg CO₂e）')]
    is5=life==5
    assert np.allclose(targets[0][is5],num('1a_checks',[2])[0])
    for j,(a,values,maxy,step) in enumerate(zip(arr,targets,[100,5,200,1.8],[20,1,40,.3])):
        head(a,'abcd'[j],titles[j])
        axes(a,(-.45,27.45),(0,maxy*1.02),np.arange(0,28,3),np.arange(0,maxy+.01,step),months() if j>=2 else '',yl[j])
        emph(a,[0,12,24])
        for n in [3,4,7,6,5]:line(a,x[life==n],values[life==n],LOOK[n],z=5 if n==5 else 3)
        for m,xx in zip([0,12,24],[0,.36,.72]):
            v=values[is5&(x==m)].item()
            mark(a,m,v)
            lab=[f'{v:.1f}%',f'{v:.2f}',f'{v:.2f}',f'{v:.3f}'][j]
            txt(a,xx,1,t(str(m)+' mo',str(m)+'个月'),SLATE,7,transform=shift(a,-10,11.7))
            txt(a,xx,1,lab,NAVY,8,True,transform=shift(a,15 if LANG=='ZH' else 13,11.7))
    return fig


def fig1():
    height=148*MM
    fig=plt.figure(figsize=(W/72,height/72),dpi=300)
    aw=(W-44-14-58)/2; ah=(height-35-31-74)/2
    gs=fig.add_gridspec(2,2,left=44/W,right=1-14/W,top=1-35/height,bottom=31/height,
                     hspace=74/ah,wspace=58/aw,height_ratios=[1.14,1])
    a,b,c=[fig.add_subplot(r)for r in (gs[0,:],gs[1,0],gs[1,1])]
    head(a,'a',t('Rules for sales and air travel','销售新标与乘机要求的时间线'),y=19)
    head(b,'b',t('One traveller’s purchases','一名旅客的换购经历'))
    head(c,'c',t('Extra purchases per 100 affected travellers','每100名受影响旅客的净增购量'))
    dates=rows('1a_dates');assert [r[0]for r in dates]==['Aug 2023','Aug 2024','28 Jun 2025','11 Dec 2026','1 Apr 2027']
    checks,early=num('1a_checks',[1,2]);xs=2027.25+checks/12
    start=2023+7/12;new=2027.25;sale=start+1;fly=2025+178/365;draft=2026+344/365
    axes(a,(2021.46,2030.12),(0,155),range(2023,2031),[],lines=False)
    a.spines['bottom'].set_bounds(2023,2030)
    def band(ax,x1,x2,y,h,col):
        ax.add_patch(Rectangle((x1,y-h/2),x2-x1,h,ec='none',fc=col,zorder=2))
    for y,title in [(119,t('Sales','销售要求')),(75,t('Domestic flights','国内航班')),(28,t('Older 3C devices','旧标3C充电宝'))]:
        txt(a,2021.3,y,title,INK,8.05,True)
    a.vlines(new,4,136,lw=.84,color=SLATE,ls=(0,(2.2,2.3)),zorder=1)
    for x1,x2,lab,colour,col in [(start,sale,t('Applications\nopen','开始受理\n认证申请'),COOL,NAVY),
            (sale,new,t('3C required for sale','须取得3C认证方可销售'),PALE,NAVY),(new,2030.06,t('New sales standard (3C+)','销售执行新国标（3C+）'),NAVY,'white')]:
        band(a,x1,x2,119,23,colour);txt(a,(x1+x2)/2,119,lab,col,7.4,True,'center',multialignment='center',linespacing=1.26)
    for x,lab,side in [(start,t('Aug 2023','2023年8月'),'right'),(sale,t('Aug 2024','2024年8月'),'left'),(new,t('1 Apr 2027','2027年4月1日'),'center')]:
        txt(a,x,143,lab,NAVY,7.6,True,side);a.vlines(x,130.5,137,color=AX,lw=.76)
    band(a,fly,new,75,18,PALE)
    txt(a,(fly+new)/2,75,t('3C mark required','须有3C标识'),NAVY,7.55,True,'center')
    txt(a,fly-.11,75,t('28 Jun 2025','2025年6月28日'),SLATE,7.5,False,'right')
    txt(a,draft-.095,55,t('Draft published  11 Dec 2026','2026年12月11日发布征求意见稿'),SLATE,7.42,False,'right')
    a.vlines(draft,57,66,color=BROWN,lw=.85)
    mark(a,draft,64.4,BROWN,26,'^')
    band(a,xs[0],xs[-1],75,18,'#FFE1C0')
    txt(a,(xs[0]+xs[-1])/2,94,t('10 possible starts for checks','10个假设的查验起始日'),RUST,7.8,True,'center')
    a.vlines(xs,71.3,78.7,color=ORANGE,lw=.9,zorder=4)
    for j,style in zip([0,4,8],ALT):mark(a,xs[j],75,style[0],35)
    a.annotate('',xy=(xs[4],56.5),xytext=(xs[0],56.5),arrowprops={'arrowstyle':'<->','color':RUST,'lw':.84,'shrinkA':0,'shrinkB':0})
    txt(a,xs[4]+.10,56.5,t('12-month transition','缓冲期12个月'),RUST,7.36,True)
    band(a,start,new,28,18,MID)
    txt(a,(start+new)/2,28,t('Bought from Aug 2023 to Mar 2027','2023年8月至2027年3月购入'),'white',7.63,True,'center')
    a.fill_between(xs,12,12+early*.265,color=COOL,linewidth=0)
    line(a,xs,12+early*.265,(MID,'-',1.2))
    for j in [0,4,8,9]:
        txt(a,xs[j]+(.06 if j in [0,9] else -.015),21,f'{early[j]:.0f}%',NAVY,7.15,True,'left' if j in [0,9] else 'center')
    txt(a,(xs[0]+xs[-1])/2,5.3,t('Share needing early replacement','仍需提前换购的旅客占比'),SLATE,7.17,False,'center')
    note(b,t('Each power bank lasts 4.5 years','每台充电宝可用4.5年'))
    axes(b,(2025,2037.5),(0,120),range(2025,2038,2),[],t('Year','年份'),'',False)
    rec=rows('1b')
    def decimal_year(item):
        mon,yr=item.split();return int(yr)+{'Jul':.5,'Jan':0}[mon]
    for j,(row,y,lab) in enumerate(zip(rec,[92,38],[t('Current rules','现行规定'),t('Checks from Apr 2027','2027年4月起查验')])):
        points=[decimal_year(val)for val in row[1:]if val!='None']
        txt(b,2025,y+16,lab,INK,7.75,True)
        txt(b,2037.25,y+16,t(f'{len(points)-1} replacements',f'换购{len(points)-1}台'),NAVY if j==0 else RUST,7.7,True,'right')
        for k,(x1,x2) in enumerate(zip(points,points[1:]+[2037.25])):
            band(b,x1,x2,y,17,PALE if k==0 else NAVY if k<3 else ORANGE)
            b.vlines(x1,y-8.5,y+8.5,color='white',lw=.7,zorder=4)
            if k!=3:txt(b,(x1+x2)/2,y,'3C' if k==0 else '3C+',NAVY if k==0 else 'white',7.4,True,'center')
    b.vlines([2027.5,2030],63,83.5,color=AX,ls=DOT,lw=.7)
    b.annotate('',xy=(2027.5,71),xytext=(2030,71),arrowprops={'arrowstyle':'<->','lw':.8,'color':RUST,'shrinkA':0,'shrinkB':0})
    txt(b,2030.32,71,t('2.5 years earlier','提前2.5年换购'),RUST,7.5,True)
    b.vlines([2027.5,2036.875],21,29.5,color=[MID,ORANGE],lw=.8)
    txt(b,2027.5,14.5,t('First check, Jul 2027','2027年7月首次查验'),NAVY,7.05,True,'center')
    txt(b,2037.35,14.5,t('One extra purchase','多买1台'),RUST,7.1,True,'right')
    key(c,[t('Apr 2027','2027年4月'),t('Apr 2028','2028年4月'),t('Apr 2029','2029年4月')],lines=ALT,handle=2.1,spacing=1.56)
    m,*series=num('1c')
    axes(c,(2027,2038.5),(0,102),np.arange(2027,2038,2),range(0,101,20),t('Year','年份'),t('Net additional purchases','净增购量（台）'))
    c.set_xticklabels([str(v)for v in range(2027,2038,2)])
    c.grid(False,axis='y');c.hlines([20,40,60,80,100],2027,2037.25,color=GRID,lw=.52,zorder=0)
    for values,style in zip(series,ALT):
        line(c,2027.25+m/12,values,style)
        mark(c,2037.25,values[-1],style[0],22)
        txt(c,2037.59,values[-1],f'{values[-1]:.0f}',RUST if style[0]==ORANGE else style[0],8,True)
    txt(c,2028.65,91,t(f'{series[0][12]:.0f} after one year',f'第一年多买{series[0][12]:.0f}台'),NAVY,7.36,True)
    return fig


def figS1():
    fig,arr=grid(133,top=44,gutter=60,bottom=32)
    a,b,c,d=arr
    for ax,i,lab in zip(arr,'abcd',[t('Domestic air travel in mainland China','中国内地国内航班客运量'),t('Online power bank sales','充电宝线上销量'),
        t('Sales above seasonal estimates','实际销量超出季节性估计的部分'),t('Power banks surrendered at security','旅客安检时自愿放弃的充电宝')]):head(ax,i,lab)
    yr,mo,trips,sales=num('S1ab')
    style=[(MID,DASH,1.32),(ORANGE,'-',1.95),(NAVY,DOT,1.32)]
    markers=['s','o','^']
    monlab=t(['May','Jun','Jul','Aug','Sep','Oct'],['5月','6月','7月','8月','9月','10月'])
    for ax,vals,lims,ticks,yl in [(a,trips,(45,75),range(45,76,5),t('Passenger trips (million)','旅客运输量（百万人次）')),
             (b,sales,(2.5,6.15),np.arange(2.5,6.01,.5),t('Online sales (million units)','线上销量（百万台）'))]:
        axes(ax,(4.78,10.22),lims,range(5,11),ticks,'',yl)
        ax.set_xticklabels(monlab)
        for i in [0,2,1]:
            jj=yr==2024+i
            line(ax,mo[jj],vals[jj],style[i],marker=markers[i],mec='white',mew=.58,ms=[4.2,5,4.8][i])
        hh=[Line2D([0],[0],color=col,lw=wd,ls=ls,marker=m,mec='white',mew=.5,ms=4.45)for (col,ls,wd),m in zip(style,markers)]
        ax.legend(hh,['2024','2025','2026'],ncols=3,loc='center left',bbox_to_anchor=(0,1),bbox_transform=shift(ax,-10,11.2),
                  handlelength=2.3,columnspacing=2.32,labelcolor=SLATE)
    for m in (6,7):
        y=sales[(yr==2025)&(mo==m)].item()
        tag(b,m,y,f'{y:.2f}',-5 if m==6 else 0,8.5,RUST,7.3)
    vals=num('S1c',[3,4,5,6]).T
    assert len(vals)==18 and rows('S1c')[0][:3]==['2024','June','0.0']
    key(c,[t('2024 pattern, June baseline','2024年走势，6月为基准'),t('17 other estimates','其他17种估计')],lines=[(NAVY,'-',1.88),(BLUE,'-',.83)],handle=1.87)
    axes(c,(6.86,10.14),(0,2.34),range(7,11),np.arange(0,2.2,.5),t('Month in 2025','2025年月份'),t('Excess sales (million units)','超出估计的销量（百万台）'))
    c.set_xticklabels(monlab[2:])
    for s in vals[1:]:line(c,range(7,11),s,('#90BCDD','-',.69),z=2)
    line(c,range(7,11),vals[0],(NAVY,'-',1.95),marker='o',ms=4.7,mec='white',mew=.6)
    note(d,t('Beijing Capital and Daxing airports combined','北京首都机场和大兴机场合计'))
    days,qty=num('S1d',[1,2])
    assert list(days)==[0,3,12]
    axes(d,(-.55,2.55),(0,19000),range(3),range(0,18000,4000),t('Date reported in 2025','2025年统计日期'),t('Power banks surrendered','自弃充电宝（台）'))
    d.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
    d.set_xticklabels(t(['28 Jun','1 Jul','10 Jul'],['6月28日','7月1日','7月10日']))
    d.bar(range(3),qty,width=.55,color=NAVY)
    for j,y in enumerate(qty):tag(d,j,y,f'{y:,.0f}+',0,6.65,NAVY,7.8)
    return fig

def figS2():
    fig,arr=grid(137,top=47,gutter=74,bottom=32)
    a,b,c,d=arr
    for ax,i,lab in zip(arr,'abcd',[t('Savings from on-site solar power','机场自用光伏电力节省的费用'),t('Revenue from electricity exports','光伏余电上网的收益'),
      t('Share of annual savings needed for ports','接口费用占全年节电收益的比例'),t('When would sharing cut emissions?','共享充电宝何时能实现净减排？')]):head(ax,i,lab)
    key(a,[t('Ports only','仅增设充电接口'),t('Ports and sharing','增设接口和共享服务')],lines=ALT[:2],spacing=1.6,handle=2.05)
    styles=[(MID,DOT,1.45),(BROWN,CHAIN,1.35),(NAVY,'-',1.82),(ORANGE,DASH,1.58)]
    key(b,['0.10','0.20','0.30','0.40'],lines=styles,handle=1.9,spacing=.91)
    txt(b,1,1,t('yuan/kWh','元/千瓦时'),SLATE,7.1,transform=shift(b,0,11.2),ha='right')
    key(c,[t('Jinggangshan','井冈山机场'),t('Pudong','浦东机场')],[NAVY,BLUE],spacing=2.05)
    netkey(d)
    x,pa,pb=num('S2a');x2,*export_vals=num('S2b');disc,jgs,pvg=num('S2c');x4,*vals=num('S2d')
    axes(a,(-1,102),(0,10),range(0,101,25),range(0,11,2),t('New electricity demand met by solar (%)','光伏满足新增用电需求的比例（%）'),t('Ten-year costs covered (%)','可抵付十年成本的比例（%）'))
    for y,style in zip([pa,pb],ALT):
        line(a,x,y,style)
        mark(a,x[-1],y[-1],style[0],20)
        tag(a,x[-1],y[-1],f'{y[-1]:.1f}%',1,-21 if y[-1]>3 else 19,NAVY if y is pa else RUST,7.5,'right')
    axes(b,(-1,102),(0,100),range(0,101,25),range(0,101,25),t('Share of 60 GWh sold to the grid (%)','60 GWh发电量中的上网比例（%）'),t('Port costs covered (%)','可抵付接口成本的比例（%）'))
    for y,style in zip(export_vals,styles):line(b,x2,y,style)
    axes(c,(-.56,2.56),(0,30),range(3),[0,10,20,30],t('Discount rate (%)','贴现率（%）'),t('Annual savings needed (%)','所需节电收益占比（%）'))
    c.set_xticklabels([f'{x:.0f}'for x in disc])
    for values,dx,colour in [(jgs,-.175,NAVY),(pvg,.175,BLUE)]:
        pos=np.arange(3)+dx
        c.bar(pos,values,width=.306,color=colour)
        for j,v in zip(pos,values):tag(c,j,v,f'{v:.1f}',0,6.8,NAVY,7.3)
    axes(d,(-1.5,101.5),(0,100),range(0,101,25),range(0,101,25),t('Standby power supplied by solar (%)','光伏承担柜机待机用电的比例（%）'),t('Extra purchases to avoid (%)','需避免的净增购量占比（%）'))
    for y,style in zip(vals,NET):line(d,x4,y,style)
    for ix,dx in zip([0,50,100],[12,1,-12]):
        v=vals[0][ix]
        mark(d,x4[ix],v)
        tag(d,x4[ix],v,f'{v:.1f}%',dx,-9 if ix==100 else 9,NAVY,7.36)
    emph(d,[0,50,100])
    return fig

def limits(d):
    x,*bounds=num('4d')
    head(d,'d',t('How large a fleet could offset its emissions?', '若要抵消排放，最多能投放多少台？'))
    styles=[(NAVY,'-',1.95),(MID,DASH,1.45),(BLUE,'-',1.65),(BROWN,DOT,1.45)]
    key(d,[t('100% avoided','避免100%'),'75%','50%','25%'],lines=styles)
    axes(d,(-.15,27.5),(0,6.5),range(0,28,3),range(0,7,1),months(),t('Maximum fleet (million)','固定投放上限（万台）'),False)
    if LANG=='ZH':d.set_yticklabels([str(100*i) for i in range(7)])
    d.hlines(5,0,27,color=ORANGE,ls=DASH,lw=1.1)
    txt(d,26.9,5.52,t('5 million devices','投放500万台'),RUST,7.25,False,'right')
    for j,(y,style) in enumerate(zip(bounds,styles)):
        line(d,x,y,style)
        if j in (0,2):
            for i in (12,24):
                mark(d,i,y[i],style[0],17)
                if j==0 or i==12:
                    tag(d,i,y[i],t(f'{y[i]:.2f}',f'{y[i]*100:.0f}'),3,7,NAVY if j==0 else MID,7.2,'left')
    emph(d,[12])

def figS3():
    fig,(a,b,c,d)=grid(144,top=48,gutter=78,left=45,gap=58)
    x,y,ya=num('S3a')
    u,z,zb=num('S3b')
    assert np.allclose(x,u)
    lo=x[np.argmin(abs(y-ya))]
    hi=x[np.argmin(abs(z-zb))]
    head(a,'a',t('When does extra spending reach 10 billion?', '全国家庭何时多花100亿元？'))
    head(b,'b',t('Could sharing offset its emissions?', '共享服务能抵消自身排放吗？'))
    note(a,t('Extra spending under immediate enforcement','立即查验时全国家庭的额外支出'))
    note(b,t('Five million shared devices for ten years','维持500万台共享充电宝十年'))
    for ax,yy,bar,cut,top,unit in [(a,y,ya[0],lo,18,'billion yuan'),(b,z,zb[0],hi,165,'kt')]:
        xx=t('Affected share of all travellers (%)','受影响人数占全部乘机人数的比例（%）')
        yl=t('Extra spending (billion yuan)','全国家庭额外支出（亿元）') if ax is a else t('Extra emissions (kt CO₂e)','家庭净增购排放（万吨CO₂e）')
        axes(ax,(0,50),(0,top),[0,10,20,30,40,44,50],range(0,17,4) if ax is a else range(0,161,40),xx,yl,False)
        if LANG=='ZH':ax.set_yticklabels([str(i) for i in (range(0,161,40) if ax is a else range(0,17,4))])
        ax.axvspan(lo,hi,color=SOFT,lw=0,zorder=0)
        ax.hlines(bar,0,50,color=ORANGE,ls=DASH,lw=1.1)
        ax.vlines(cut,0,bar,color=BROWN,lw=.9,ls=DOT)
        v44=yy[np.flatnonzero(x==44)[0]]
        ax.vlines(44,0,v44,color=MID,lw=.85,ls=DASH)
        line(ax,x,yy,(NAVY,'-',1.75));mark(ax,cut,bar,ORANGE,23);mark(ax,44,v44,NAVY,21)
        txt(ax,1,bar+top*.075,t('10 billion yuan','100亿元') if ax is a else t('113.4 kt','11.34万吨'),RUST,7.45)
        txt(ax,cut-1.35 if ax is a else (lo+hi)/2,bar+top*.07,f'{cut:.2f}%',RUST,7.5,True,'right' if ax is a else 'center')
        emph(ax,[44])
    head(c,'c',t('The same loans with different fleet sizes','借用次数相同时，投放方式有何影响？'),y=37)
    styles=[(ORANGE,'-',1.65),(MID,DASH,1.55),(BROWN,DOT,1.45),(NAVY,'-',1.85)]
    key(c,[t('Fixed 5 million','固定500万台'),t('Year 1 size','首年规模'),t('Annual, ≥1 million','至少100万台'),t('Annual','按年调整')],lines=styles,fs=6.85,spacing=.92,handle=1.15,left=-15,dy=15)
    x,*series=num('S3c')
    axes(c,(-.2,27.45),(0,230),range(0,28,3),range(0,201,50),months(),t('Extra purchases to avoid (%)','需避免的净增购量占比（%）'),False)
    c.axhspan(100,230,facecolor=SOFT,edgecolor='none',zorder=0)
    c.axhline(100,ls=DASH,color=BROWN,lw=.84)
    txt(c,.6,197,t('Above 100%','超过100%'),BROWN,7.4,True)
    for y,style in zip(series,styles):
        line(c,x,y,style);mark(c,12,y[12],style[0],14)
    emph(c,[12])
    head(d,'d',t('Standby power and device life', '柜机待机功耗与共享设备寿命'),y=37)
    netkey(d)
    v,fix,fix5,small=num('S3d')
    axes(d, (-0.25, 20.22), (0, 144), range(0, 21, 5), range(0, 141, 20), t('Standby power per cabinet (W)', '单台柜机待机功率（W）'), t('Extra purchases to avoid (%)', '需避免的净增购量占比（%）'))
    d.axhspan(100, 144, color=SOFT, zorder=0.3, lw=0)
    d.axhline(100, color=BROWN, ls=(0, (3, 2)), lw=0.7)
    txt(d, 0.55, 128, t('Break-even impossible', '无法抵消全部排放'), BROWN, 7.3, True)
    for y0, style in zip([fix, fix5, small], NET):
        line(d, v, y0, style)
    n = np.flatnonzero(v == 10)[0]
    d.vlines(10, 0, fix[n], color=AX, lw=0.7, ls=DOT, zorder=1)
    mark(d, 10, fix[n])
    tag(d, 10, fix[n], f'{fix[n]:.0f}%', -10, 7, NAVY)
    emph(d, [10])
    return fig

def figS4():
    fig,(a,b,c,d)=grid(144,top=45,gutter=76,left=46,gap=59)
    head(a,'a',t('Cabinet standby power','柜机待机功耗'))
    styles=[(MID,DASH,1.55),(NAVY,'-',1.95),(ORANGE,CHAIN,1.55)]
    key(a,['5 W','10 W','15 W'],lines=styles)
    yl=t('Extra purchases to avoid (%)','需避免的净增购量占比（%）')
    axes(a,(0,27.5),(0,300),range(0,28,3),range(0,301,50),months(),yl,False)
    a.axhline(100,color=BROWN,ls=DOT,lw=1)
    g,*series=num('S4a')
    for y,style in zip(series,styles):
        line(a,g,y,style);mark(a,12,y[12],style[0],18)
    emph(a,[12])
    head(b,'b',t('Longer use of the first replacement','提前换购的第一台新设备用得更久'))
    note(b,t('Immediate enforcement, 10 W per cabinet','立即查验，每台柜机待机功率10瓦'))
    x,y=num('S4b')
    axes(b,(4.83,6.17),(0,142),x,[0,25,50,75,100,125],t('Mean life of first early replacement (years)','提前换购的首台新设备平均寿命（年）'),yl,False)
    b.set_xticklabels([f'{j:g}' for j in x])
    b.axhline(100,color=BROWN,ls=DOT,lw=1,zorder=1)
    for j,v in zip(x,y):
        b.bar(j,v,width=.15,fc=ORANGE if j==5.5 else NAVY,ec='none',zorder=3)
        if j in (5,5.5,6):tag(b,j,v,f'{v:.1f}%',0,8,RUST if j==5.5 else NAVY)
    head(c,'c',t('Why households spend less','全国家庭节省的支出来自哪里？'))
    key(c,[t('Fewer purchases','少买设备'),t('Timing of purchases','购买时间变化')],[NAVY,'#F9C293'])
    x,y,p,total=num('S4c')
    assert np.allclose(total,p+y)
    axes(c,(0,27.5),(0,10.8),range(0,28,3),range(0,11,2),months(),t('Savings (billion yuan)','全国家庭节省的支出（亿元）'),False)
    if LANG=='ZH':c.set_yticklabels([str(i) for i in range(0,101,20)])
    c.fill_between(x,y,total,color='#F9C293',lw=0)
    c.fill_between(x,0,y,color=NAVY,lw=0)
    line(c,x,total,(BROWN,'-',.98));mark(c,12,total[12],BROWN,18)
    tag(c,12,total[12],t(f'{total[12]:.3f} billion',f'{total[12]*10:.2f}亿元'),-2,10,BROWN,7.6,'right')
    emph(c,[12])
    head(d,'d',t('How much charging is additional?', '有多少充电用电是新增的？'))
    key(d,[t('Net decrease','净减排'),t('Net increase','净增排')],lines=[(NAVY,'-',1.8),(ORANGE,'-',1.8)])
    x,y=num('S4d')
    axes(d,(0,8.1),(-1700,2400),range(9),[-1500,-750,0,750,1500,2250],t('Additional share of active electricity (%)','充电时用电量中真正新增的比例（%）'),t('Net emissions change (t CO₂e)','十年净排放变化（吨CO₂e）'),False)
    i=np.argmin(abs(y));p=x[i]
    d.axhline(0,lw=.85,color=SLATE,ls=DASH)
    d.vlines(p,-1700,0,color=SLATE,lw=.8,ls=DOT)
    line(d,x[:i+1],y[:i+1],(NAVY,'-',1.85));line(d,x[i:],y[i:],(ORANGE,'-',1.85))
    mark(d,p,0,BROWN,22);tag(d,p,0,f'{p:.2f}%',-5,9,BROWN,7.75,'right')
    for j in (1,5):
        val=y[np.flatnonzero(x==j)[0]]
        mark(d,j,val,NAVY if j==1 else ORANGE,18)
        tag(d,j,val,f'{val:+,.0f}',4,-8,NAVY if j==1 else RUST,7.25,'left')
    return fig

BUILD={'1':fig1,'2':fig2,'3':fig3,'4':fig4,'S1':figS1,'S2':figS2,'S3':figS3,'S4':figS4}
def main():
    global OUT
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=OUT)
    p.add_argument('--lang',choices=['EN','ZH','both'],default='EN')
    p.add_argument('--fig',nargs='+',choices=BUILD.keys(),default=list(BUILD))
    p.add_argument('--preview',action='store_true',help='Only create vector PDF files.')
    p.add_argument('--audit',action='store_true',help='Optional. Requires Nature Figure audit_panel_alignment on the Python path.')
    args=p.parse_args()
    OUT=args.out.resolve()
    for lang in (['EN','ZH'] if args.lang=='both' else [args.lang]):
        config(lang)
        for ident in args.fig:
            print(lang,ident,flush=True)
            export(BUILD[ident](),ident,args)

if __name__=='__main__':main()

