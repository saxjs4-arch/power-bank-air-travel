"""Figures 2, 3, 4 and S2. The input filename prefixes predate exhibit renumbering."""
import csv,sys
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt,font_manager as fm
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import StrMethodFormatter
out=Path(__file__).resolve().parent
(out/'Figures').mkdir(exist_ok=True)
def load(name):
    with (out/'Data'/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def sub(x,**kw):
    return [r for r in x if all(r[k]==str(v) for k,v in kw.items())]
def v(x,k):return np.array([float(r[k]) for r in x])
navy,mid,light,amber,clay,ink='#103B6A','#2479B5','#8FC4E5','#D9681C','#884225','#162E47'
grid='#D9E5F0'; dates=[2027,2028,2029]; dcols=[navy,amber,clay]; dsty=['-','--','-.']
face = 'Arial' if any(f.name == 'Arial' for f in fm.fontManager.ttflist) else 'DejaVu Sans'
def T(e,z):return z if zh else e
def canvas(titles,foot=False):
    fig,axs=plt.subplots(2,2,figsize=(180/25.4,(145 if foot else 136)/25.4))
    fig.subplots_adjust(left=.095,right=.971,top=1-20/float(145 if foot else 136),
                      bottom=(24/145 if foot else 15/136),wspace=.38,hspace=.70)
    for i,(ax,(en,cn)) in enumerate(zip(axs.flat,titles)):
        ax.set_axisbelow(True)
        ax.grid(axis='y',color=grid,lw=.5)
        ax.text(-.212,1.353,'abcd'[i],size=10.1,va='center',weight='bold',fontfamily='DejaVu Sans',transform=ax.transAxes)
        ax.text(-.008,1.345,T(en,cn),size=8.2,weight=('normal' if zh else 'bold'),va='center',transform=ax.transAxes)
    return fig,axs.flatten()
def legend(ax,n=3,**kw):
    ax.legend(loc='lower left',bbox_to_anchor=(0,1.078),ncols=n,borderaxespad=0,borderpad=0,**kw)
def ticks(ax,xx,yy,xt,yt,xl,yl):
    ax.set_xticks(xt);ax.set_yticks(yt)
    ax.set_xlim(xx);ax.set_ylim(yy);ax.set_xlabel(xl);ax.set_ylabel(yl)
def dname(y):return T('Apr '+str(y),str(y)+' 年 4 月')
def export(fig,axs,i):
    fig.canvas.draw()
    area=np.array([a.get_window_extent().bounds for a in axs])
    assert max(np.ptp(area[:,2]),np.ptp(area[:,3]),np.ptp(area[:2,1]),np.ptp(area[2:,1]),np.ptp(area[::2,0]),np.ptp(area[1::2,0]))<.01
    name=out/'Figures'/f'Figure_{i}'
    fig.savefig(name.with_suffix('.pdf'),dpi=600)
    fig.savefig(name.with_suffix('.svg'),dpi=600)
    if '--draft' not in sys.argv:
        fig.savefig(name.with_suffix('.png'),dpi=600)
        fig.savefig(name.with_suffix('.tiff'),dpi=600,pil_kwargs={'compression':'tiff_lzw'})
    plt.close(fig)
def one():
    """National reference population, evaluated at the same ten dates as Table 1."""
    w=load('F1_national')
    fig,arr=plt.subplots(2,2,figsize=(180/25.4,136/25.4))
    fig.subplots_adjust(left=.098,right=.975,top=.820,bottom=.106,wspace=.32,hspace=.59)
    axs=arr.flatten()
    specs=[
        ('early_per100','Early replacement','Share replacing early (%)',102,20),
        ('travel_years_lost','Years of use lost for air travel','Mean years lost',5.05,1),
        ('extra_cny','Extra spending per traveller','Extra spending (yuan)',200,40),
        ('kg_CO2e','Extra emissions per traveller','Extra emissions (kg CO₂e)',1.8,.3)]
    styles=[(3,'#589BC5',(0,(2.7,1.6))),(4,'#2077AD',(0,(5,1.6,1.1,1.6))),
            (5,navy,'-'),(6,'#DA7426',(0,(4.2,1.55))),(7,clay,(0,(1.0,1.2)))]
    for i,(ax,(key,title,yl,top,step)) in enumerate(zip(axs,specs)):
        ax.set_axisbelow(True)
        ax.grid(axis='y',color=grid,lw=.48)
        ax.text(-.194,1.132,'abcd'[i],size=10.5,va='center',fontweight='bold',fontfamily='DejaVu Sans',transform=ax.transAxes)
        ax.text(-.005,1.135,title,weight='bold',fontsize=8.2,va='center',transform=ax.transAxes)
        for L,color,dash in styles:
            rr=sub(w,mean_years=L)
            x=v(rr,'gap_months')
            y=v(rr,key)
            assert np.array_equal(x,np.arange(0,28,3))
            assert np.all(np.isfinite(y)) and np.all(y>=0) and np.max(y)<top
            ax.plot(x,y,color=color,ls=dash,lw=1.95 if L==5 else 1.34,
                    dash_capstyle='round',solid_capstyle='round',zorder=4 if L==5 else 2)
            if L==5:
                sel=np.isin(x,[0,12,24])
                ax.scatter(x[sel],y[sel],color=navy,s=20,edgecolor='white',linewidth=.52,zorder=5,clip_on=False)
        ticks(ax,(-.20,27.22),(0,top),np.arange(0,28,3),np.arange(0,top+.001,step),'Transition period (months)',yl)
        ax.tick_params(labelsize=7.1)
    handles=[Line2D([],[],color=c,ls=ls,lw=1.95 if L==5 else 1.42,
                marker='o' if L==5 else None,markersize=4.1,markeredgewidth=.5,markeredgecolor='white',
                label=str(L)+' yr'+(' (baseline)' if L==5 else ''))for L,c,ls in styles]
    fig.text(.098,.948,'Mean device life',va='center',size=7.7,color=ink)
    fig.legend(handles=handles,loc='center left',bbox_to_anchor=(.268,.948),ncols=5,
               borderaxespad=0,handlelength=2.65,handletextpad=.55,columnspacing=1.9,fontsize=7.5)
    export(fig,axs,2)
def two():
    fig,ax=canvas([('When travellers replace a power bank',''),('Extra spending and savings',''),
                   ('Net additional purchases',''),('Emissions from additional purchases','')])
    a,b,c,d=ax
    t=load('Table1_fixed')
    x=v(t,'gap_months')
    early=v(t,'early_people')/1e6
    full=v(t,'people')/1e6
    cost=v(t,'extra_cny_total')/1e9
    save=v(t,'saved_vs_now_cny')/1e9
    assert np.allclose(save+cost,cost[0])
    a.grid(False,axis="y"); b.grid(False,axis="y")
    a.bar(x,early,2.7,label='Early for a flight',color=navy)
    a.bar(x,full-early,2.7,bottom=early,label='As planned',color=light)
    b.bar(x,cost,2.7,label='Extra vs current rules',color=navy)
    b.bar(x,save,2.7,bottom=cost,label='Saved vs immediate checks',color='#F4AB65')
    ref=load('F1_national')
    for yr,co,ls in [(3,mid,'--'),(5,navy,'-'),(7,clay,'-.')]:
        data=sub(ref,mean_years=yr)
        y=full*v(data,'extra_per100')/100
        c.plot(x,y,lw=1.7,ls=ls,label=f'{yr} yr',color=co)
        if yr==5:
            assert np.allclose(y,v(t,'extra_units')/1e6)
            c.scatter(x[::4],y[::4],s=22,color=co,edgecolor='white',lw=.55,zorder=5)
    prod=v(t,'upstream_tonnes')/1e3
    d.bar(x,prod,2.2,label='Materials and production',color=mid)
    d.bar(x,v(t,'end_of_life_tonnes')/1e3,2.2,bottom=prod,label='End of life',color=clay)
    for k in [0,4,8]:
        a.text(x[k],early[k]-6.7,f'{early[k]:.1f}',ha='center',va='center',color='white',fontsize=6.12)
        b.text(x[k],cost[k]-1.05,f'{cost[k]:.1f}',ha='center',va='center',color='white',fontsize=6.02)
        y=v(t,'extra_tonnes')[k]/1e3
        d.text(x[k],y+4.5,f'{y:.1f}',ha='center',color=navy,fontsize=6.45)
    for z,top,step,label in [(a,104,20,'Travellers (million)'),(b,16.1,4,'Spending (billion yuan)'),
                           (c,70,10,'Extra units (million)'),(d,160,40,'Extra emissions (kt CO₂e)')]:
        ticks(z,(-1.95,28.95),(0,top),x,np.arange(0,top+1,step),'Transition period (months)',label)
        if z in [a,c]:z.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
        legend(z,3 if z==c else 2,columnspacing=1.15,handlelength=1.5)
    export(fig,ax,3)

def three():
    fig,ax=canvas([('New ports needed per 100 seats','每百座需要加装多少个充电接口'),
                    ('How many need to defer a purchase?','免费充电要惠及多少受影响旅客'),
                    ('Costs relative to household spending','机场投入相当于家庭额外支出的多少'),
                    ('When would lending cut emissions?','共享服务何时能减少排放')])
    a,b,c,d=ax
    req=sub(load('F3_ports'),minutes=40)
    x=v(req,'held')
    for f,co,ls,name in [('additions_mean',navy,'-',T('Mean availability','按平均可用率配置')),
                          ('additions_95',amber,'--',T('≥95% reliability','满足需求概率至少 95%'))]:
        y=v(req,f)
        a.step(x,y,where='mid',color=co,lw=1.6,ls=ls,label=name)
        a.scatter([15],[y[15]],s=21,zorder=4,color=co,edgecolors='white',lw=.5)
    ticks(a,(0,30),(0,30),range(0,31,5),range(0,31,5),T('Users staying until boarding (out of 30)','占用接口直到登机的人数（共 30 人）'),T('New ports per 100 seats','每百座新增接口（个）'))
    legend(a,2)
    for n,co,ls in [(22,navy,'-'),(24,amber,'--')]:
        cov=sub(load('F3_coverage'),additional_ports=n)
        rr=[r for r in cov if r['postponement_months']!='until_normal_replacement' and int(r['postponement_months'])>=3]
        x=v(rr,'postponement_months');y=v(rr,'required_coverage_pct')
        b.plot(x,y,color=co,ls=ls,lw=1.5,label=f'{n} new ports per 100 seats')
        if n==22:
            b.scatter(x[[0,3,9]],y[[0,3,9]],color=navy,s=21,edgecolor='white',lw=.4,zorder=5,clip_on=False)
            b.plot([3,12,12],[y[9],y[9],0],color=mid,ls=':',lw=.85,zorder=2)
    ticks(b,(2.5,36),(0,21),[3,6,12,18,24,30,36],range(0,21,5),'Delay in purchase (months)','Share of travellers (%)')
    legend(b,2,handlelength=1.3,columnspacing=1.1)
    rr=load('F3_plans')
    data=[r for r in sub(load('F3_investment'),gap_months=0) if r['plan']!='ports24']
    x=np.arange(4);bottom=np.zeros(4)
    for key,co,name in [('equipment_cny',navy,'Equipment and installation'),('operations_cny','#64A9D6','Operation'),('gates_cny',amber,'Ports')]:
        vals=v(rr,key)
        y=np.r_[vals[0] if key=='gates_cny' else 0.,vals]*100/v(data,'household_cny')
        c.bar(x,y,width=.60,bottom=bottom,color=co,label=name)
        bottom+=y
    assert np.allclose(bottom,v(data,'combined_pct'))
    for i,y in enumerate(bottom):
        c.text(i,y+1.3,f'{y:.2f}%',ha='center',fontsize=7)
    ticks(c,(-.55,3.55),(0,51),x,np.arange(0,51,10),'Service offered','Share of extra spending (%)')
    c.set_xticklabels(['Ports only','Steady loans','Fewer loans','Fewer units'])
    legend(c,3,handlelength=1.2,columnspacing=1.1)
    carbon=sub(load('F3_carbon'),benchmark='main44')
    d.axhspan(100,140,facecolor='#FBF0E8',zorder=-2)
    d.axhline(100,color=clay,lw=.85,ls=(0,(3,2)))
    for p,yr,co,ls,lab in [('constant',3,navy,'-',T('Fixed, 3 yr','固定，3 年')),('constant',5,amber,'--',T('Fixed, 5 yr','固定，5 年')),('scale_down',3,mid,'-.',T('Smaller fleet, 3 yr','缩减，3 年'))]:
        rr=sub(carbon,plan=p,life=yr)
        d.plot(v(rr,'W'),v(rr,'required_displacement_pct'),lw=1.65,ls=ls,color=co,label=lab)
    ticks(d,(0,20),(0,140),range(0,21,5),range(0,141,20),T('Standby power per cabinet (W)','每台柜机的待机功率（W）'),T('Purchases to avoid (%)','净增购量须减少的比例（%）'))
    legend(d,3,handlelength=1.42,columnspacing=1.05)
    export(fig,ax,4)
def solar():
    fig,ax=canvas([('Savings from on-site power','就地供电能节省多少费用'),('Revenue from electricity exports','余电上网可承担多少接口费用'),
                   ('Share of annual savings needed','改造所需的年度节电收益比例'),('When would lending cut emissions?','借用服务何时有助于减排')])
    a,b,c,d=ax
    for plan,col,ls,name in [('seats',navy,'-',T('Ports','仅加接口')),('both_fixed',amber,'--',T('Ports and loans','接口和借用服务'))]:
        r=sub(load('S9_onsite'),plan=plan,value_per_kWh=0.3)
        a.plot(v(r,'fraction_pv')*100,v(r,'covered_percent'),color=col,lw=1.75,ls=ls,label=name)
    legend(a,2)
    ticks(a,(0,100),(0,10),range(0,101,25),range(0,11,2),T('New demand met by solar (%)','光伏满足新增用电的比例（%）'),T('Ten-year cost covered (%)','十年费用覆盖比例（%）'))
    for k,col,ls in [(.1,mid,':'),(.2,clay,'-.'),(.3,navy,'-'),(.4,amber,'--')]:
        r=sub(load('S9_export'),category='ports_10y',retained_net_CNY_kWh=k)
        b.plot(100*v(r,'export_fraction'),v(r,'coverage_pct'),color=col,lw=1.55,ls=ls,label=f'{k:.2f}')
    ticks(b,(0,100),(0,100),range(0,101,25),range(0,101,25),T('Share of 60 GWh exported (%)','年发电 6,000 万度中上网的比例（%）'),T('Port costs covered (%)','接口费用覆盖比例（%）'))
    legend(b,4,columnspacing=1.15,handlelength=1.65)
    for i,(site,col,name) in enumerate([('Jinggangshan_2023_realised',navy,T('Jinggangshan','井冈山')),('Pudong_phase_II_reported_benchmark',mid,T('Pudong','浦东'))]):
        r=sub(load('S9_sites'),site=site,installed_per_100=22)
        y=v(r,'required_share_of_annual_saving_pct')
        x=np.arange(3)+(i-.5)*.35
        c.bar(x,y,.32,color=col,label=name)
        for z,h in zip(x,y):c.text(z,h+.76,f'{h:.1f}',ha='center',color=col,fontsize=6.8)
    legend(c,2)
    ticks(c,(-.55,2.55),(0,30),range(3),range(0,31,10),T('Discount rate (%)','折现率（%）'),T('Annual savings needed (%)','所需节电收益比例（%）'))
    c.set_xticklabels(['0','3','5'])
    carbon=sub(load('F3_carbon'),benchmark='main44',W=10.0)
    rr=[]
    for plan,yr,col,ls,lab in [('constant',3,navy,'-',T('Fixed, 3 yr','固定，3 年')),('constant',5,amber,'--',T('Fixed, 5 yr','固定，5 年')),('scale_down',3,mid,'-.',T('Smaller fleet, 3 yr','缩减，3 年'))]:
        rec=sub(carbon,plan=plan,life=yr)[0]
        x=np.arange(0,101,dtype=float)
        y=(float(rec['devices_kt'])+float(rec['standby_kt'])*(1-(1-.052/.5777)*x/100))*100/(float(rec['private_units'])*2.33/1e6)
        d.plot(x,y,color=col,lw=1.7,ls=ls,label=lab)
        if plan=='constant' and yr==3:
            assert np.allclose(y[[0,10,25,50,75,100]],v(load('S9_CO2'),'break_even_displacement_pct'))
            d.scatter(x[[0,50,100]],y[[0,50,100]],s=21,color=navy,edgecolor='white',lw=.4,zorder=4,clip_on=False)
        for u,z in zip(x,y):rr.append([plan,yr,u,z])
    with (out/'Data/S9_curves.csv').open('w',newline='') as f:
        csv.writer(f).writerows([['plan','life_years','standby_PV_pct','required_displacement_pct'],*rr])
    ticks(d,(0,100),(0,100),range(0,101,25),[0,25,50,75,100],T('Solar share of standby power (%)','柜机待机用电中光伏的比例（%）'),T('Purchases to avoid (%)','净增购量须减少的比例（%）'))
    legend(d,3,handlelength=1.42,columnspacing=1.05)
    export(fig,ax,'S2')
if __name__ == '__main__':
    zh=False
    mpl.rcParams.update({'font.family':[face,'DejaVu Sans'],'font.sans-serif':[face,'DejaVu Sans'],
        'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'governance31','text.color':ink,
        'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.62,'axes.edgecolor':ink,
        'axes.labelcolor':ink,'axes.labelsize':7.3,'axes.labelpad':4,'font.size':7,
        'xtick.color':ink,'ytick.color':ink,'xtick.labelsize':6.8,'ytick.labelsize':6.8,
        'xtick.major.pad':3,'ytick.major.pad':3,'xtick.major.size':2.4,'ytick.major.size':2.4,
        'legend.fontsize':6.65,'legend.frameon':False,'legend.handlelength':1.8,'legend.handletextpad':.45,
        'legend.columnspacing':1.3})
    one()
    two()
    three()
    solar()
