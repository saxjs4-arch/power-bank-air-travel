"""Renewal and fleet models for the power bank policy scenarios."""
import math
from math import ceil
from pathlib import Path
import json
import numpy as np

HERE = Path(__file__).resolve().parent
P = json.loads((HERE/'inputs'/'parameters.json').read_text(encoding='utf-8'))
PEOPLE = P['unique_passengers']
CARRY = P['carry_fraction']
LOAN_TAKEUP = P['conditional_exposure']  # Applies only to the hypothetical borrowing budget.
SEG = P['passenger_segments']
N = P['initial_units']
TRIPS = SEG * CARRY * LOAN_TAKEUP / 2
DAYS = 365
SLOTS, FILL = P['slots'], P['fill']
EF = P['electricity_kg_per_kWh']
rates = P['service_rates']

def gates(level):
    density,existing,unit=P['gate_scenarios'][level]
    ports=1800*density/100*ceil((29-existing)/.9-1e-8)
    cap=ports*unit
    return ports,cap,.03*cap,ports*8.76*(20*.3+.042*.7)*.8

class Model:
    """Stationary, one-for-one stock at the sales cutoff, conditional on incompatibility.
    f is rounded to the nearest lifetime step. Residual-life cells use midpoints.
    k=0 is a deterministic lifetime. A single cohort is followed through all successor purchases.
    """
    def __init__(self,L=5,k=3,m=120,age=None,compliant_share=0.):
        self.L,self.k,self.m=L,k,m
        self.age=age
        self.scale=L/math.gamma(1+1/k) if k else L
        def S(t):
            return np.exp(-(np.maximum(0.,t)/self.scale)**k) if k else np.array(t<L,float)
        self.S=S
        x=(np.arange(10*L*m)+0.5)/m
        if age is None: w=S(x)
        else:
            if not k: raise ValueError('use the exact deterministic cohort calculation')
            w=S(x+age-.5/m)-S(x+age+.5/m)
        self.t=x
        self.w=w/w.sum()
        # Optional early supply, 1 July 2026 to 31 March 2027.
        # This is a sub-density of exposed owners, so do not renormalize.
        if compliant_share:
            assert age is None and 0 <= compliant_share <= 1
            self.w=(1-compliant_share)*self.w+compliant_share*S(x+.75)/w.sum()
        self.surv=np.cumsum(self.w[::-1])[::-1]
        if not compliant_share: self.surv[0]=1.0  # exact normalisation at zero lead
        self.meanr=np.cumsum((x*self.w)[::-1])[::-1]
        n=20*m
        t=np.arange(1,n+1)/m
        f=S(t-.5/m)-S(t+.5/m)
        f[0]+=1-S(.5/m)
        g=np.ones(n+1)
        for j in range(1,n+1): g[j]+=np.dot(f[:j],g[j-1::-1])
        self.g=g # includes the first purchase at time zero
    def purchases(self,j):
        # Number including purchase now, over [now,now+j/m). Exclude the end point.
        if j<=0: return 0.
        if self.k==0: return math.ceil(j/(self.L*self.m))
        return .5*(self.g[j-1]+self.g[j])
    def delta(self,d,H):
        """Extra cumulative purchases, counting all successor devices over [0,H)."""
        i,h=round(self.m*d),round(self.m*H)
        if h<=i:return 0.
        if i>=len(self.t):return 0.
        base=np.dot(self.w[i:h],self.g[:h-i][::-1])
        difference=self.surv[i]*self.purchases(h-i)-base
        assert difference > -1e-9
        return 0.0 if abs(difference)<1e-12 else float(difference)
    def calc(self,d):
        i=round(d*self.m)
        surv=self.surv[i]
        lost=max(0.,self.meanr[i]-surv*d)
        out={'drawn_forward':surv,'service_years_lost':lost,'service_equivalents':lost/self.L,
             'net_first_12m':self.delta(d,d+1),'net_to_2032':self.delta(d,5),
             'net_to_2037':self.delta(d,10),'net_to_2042':self.delta(d,15),
             'net_to_2047':self.delta(d,20),'net_10y_after_rule':self.delta(d,d+10)}
        return {k:float(v) for k,v in out.items()}
    def repeated(self,period):
        # Every update newly excludes all preceding vintages, zero lead and full reset.
        # Model long-run average, not a description of the Chinese rules.
        return self.purchases(period*self.m)/period-1/self.L


def replenish(target,period,annual_loss):
    # Start of each month: remove expired assets, remove oldest surplus, buy only the gap.
    # Loss over a month is realized before the next month. No replenishment after year ten.
    cohort=np.zeros(period)
    out=np.zeros((10,5)) # initial, scheduled, loss replacement, lost, surplus removed
    for m in range(120):
        y=m//12; need=target[y]
        if m:
            due=cohort[-1]
            survivors=cohort[:-1]
            h=1-(1-annual_loss[y-1 if m%12==0 else y])**(1/12)
            lost=sum(survivors)*h
            cohort[1:]=survivors*(1-h);cohort[0]=0
            out[y,3]+=lost
            excess=max(0,cohort.sum()-need)
            out[y,4]+=excess
            for j in range(period-1,0,-1):
                if excess<=1e-8:break
                drop=min(excess,cohort[j]);cohort[j]-=drop;excess-=drop
            buy=max(0,need-cohort.sum())
            out[y,1]+=min(due,buy);out[y,2]+=max(0,buy-due)
            cohort[0]=buy
        else:out[y,0]=cohort[0]=need
        assert abs(cohort.sum()-need)<1e-4
    return out
fields = 'initial_devices device_renewal lost_device_replacement initial_cabinets cabinet_renewal installation staffing spares logistics redistribution connectivity energy platform_setup platform_annual rent gate_capital gate_maintenance gate_energy'.split()
def supply(tier='reference',mode='constant',rent=0,paid=0,scale=1,start_year=0,**edits):
    assert mode in ('constant','scale_down','orders_only')
    r=rates[tier]|edits
    shape=scale*np.array([ModelRef.surv[round((start_year+y)*ModelRef.m)] for y in range(10)])
    # Peak stock held to the beginning-of-year need. Hardware downsizing is assumed feasible.
    fleet=np.ceil(N*(shape if mode=='scale_down' else np.ones(10))-1e-6)
    orders=TRIPS*(np.ones(10) if mode=='constant' else shape)
    cab=np.ceil(fleet/(SLOTS*FILL))
    rate=np.divide(orders,TRIPS*fleet/N,out=np.zeros(10),where=fleet>0)
    pu=replenish(fleet,r['months'],r['annual_loss']*rate)
    cu=replenish(cab,r['cabmonths'],np.zeros(10))
    assert np.abs(cu[:,2]).max()<1e-4
    ports,cap,maint,power=gates(r['gates'])
    mat=[];years=[]
    for y,(n,k,o) in enumerate(zip(fleet,cab,orders)):
        bu,du,lu=pu[y,:3]
        bc,dc=cu[y,:2]
        wh=k*r['standby']*8760+o*r['charge_wh']
        values=[bu*r['unit'],du*r['unit'],lu*r['unit'],bc*r['shell'],dc*r['shell'],(bc+dc)*r['setup'],
            n/r['load']*r['wage']*(1+r['uplift']),(n*r['unit']+k*r['shell'])*r['spare'],
            n*r['ship'],o*r['extra_transfer']*r['transfer_price'],k*r['telecom']*12,
            wh/1000*.8,r['IT_setup']*(y==0),r['IT_run'],k*paid*rent*12,
            cap*(y==0),maint,power]
        mat.append(values)
        years.append(dict(year=str(y+1),active_devices=n,cabinets=k,loans=o,staff_FTE=n/r['load'],
            devices_bought=bu+du+lu,scheduled_units=du,loss_units=lu,surplus_units=pu[y,4],cabinets_bought=bc+dc,
            **dict(zip(fields,values)),total_yuan=sum(values)))
    cost=np.sum(mat,axis=0)
    return dict(cost=cost,rows=years,total=cost.sum(),buys=pu[:,:3].sum(),cabs=cab[0],orders=orders.sum(),positions=ports)

ModelRef=Model()

def block(req,minutes,ports):
    """Erlang B. Offered load = requests per hour * mean hours per session."""
    b=1.
    load=req*minutes/60.
    for j in range(1,ports+1):b=load*b/(j+load*b)
    return b
def size(req,minutes,target=.95):
    n=0
    while block(req,minutes,n)>1-target:n+=1
    return n

def cost_port(active_fraction=.30,marginal_share=0,additional_kg=0,years=10,grid=EF):
    # 40E1USBCM-VW product profile. Excludes upstream wiring unless specified.
    fixed=1.06+.0199+.00939+.233
    power_w=.042*(1-active_fraction)+1.927*active_fraction*marginal_share
    return fixed+years*DAYS*24*power_w/1000*grid+additional_kg

def gate_wave(D=30,window=90,minutes=31,held=15):
    """Worst peak number of usable positions to serve EVERY request.
    D arrivals at equal intervals, H users retain the point until boarding.
    Others release after minutes. Longest holds can fall first.
    """
    assert 0<=held<=D and window>0 and D>0
    peak_short=math.ceil(minutes*D/window-1e-12)
    return min(D,held+peak_short)

