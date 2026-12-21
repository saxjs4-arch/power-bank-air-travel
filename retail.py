"""Offline reproduction with Python 3 and numpy. Units for online volumes: 10,000 devices.
Only printed data and coordinates in the sales chart are used to rebuild the RUNTO series.
The models are conditional scenarios. No retail contrast is an identifying estimator.
"""
from pathlib import Path
import csv,math
import numpy as np
P=Path(__file__).resolve().parent/'results'
P.mkdir(exist_ok=True)
def read(file):
    with (P.parent/'inputs'/file).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(file,header,rows):
    with (P/file).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)
r=read('chart_coordinates.csv')
months=[a['month'] for a in r]
bars=np.array([float(x['bar_top_px']) for x in r])
dots=np.array([float(x['yoy_centre_px']) for x in r])
# R04 to R10 and R05/R06 original plots. Pairs are month: (observed quantity, year-on-year percent).
printed={4:(323.7,-4.2),5:(312.3,-10.6),6:(320.5,-27.5),7:(346.8,-37.9),
         8:(356.7,-29.9),9:(334.9,-35.1),10:(299.1,-33.3)}
values,methods,refs={},{},{}
def add(y,m,u,how,src):
    key=f'{y}-{m:02d}'
    assert key not in values
    values[key],methods[key],refs[key]=u,how,src
for m,(v,p) in printed.items():
    s=f'R{m:02d}'+('+R07b' if m==7 else '')
    add(2026,m,v,'月报数值',s)
    add(2025,m,v/(1+p/100),'由次年同比倒算',s)
add(2026,3,323.7/.99,'由4月环比倒算','R04')
# Chart position is affine in quantity and in percentage points. Use labelled anchors.
anchors={0:-.3,1:37.4,6:3.5,7:-.3,8:-11.1,10:-4.2,11:-10.6,12:-27.5}
yb=[i for i,key in enumerate(months) if key in values]
barfit=np.polyfit(bars[yb],[values[months[i]] for i in yb],1)
dotfit=np.polyfit(dots[list(anchors)],list(anchors.values()),1)
barvol=np.polyval(barfit,bars)
yoy=np.polyval(dotfit,dots)
write('digitisation_check.csv',['月份','蓝柱读图_万台','另有月报值或倒算值_万台','柱差_万台','同比读图_%','另有标注_%','同比差_百分点'],
      ([k,round(barvol[i],2),round(values[k],2) if k in values else '',round(barvol[i]-values[k],2) if k in values else '',round(yoy[i],2),anchors.get(i,''),round(yoy[i]-anchors[i],3) if i in anchors else ''] for i,k in enumerate(months)))
for i,key in enumerate(months):
    if key not in values:
        add(*map(int,key.split('-')),barvol[i],'图读','R06图')
    if i<10:
        p=anchors.get(i,yoy[i])
        yy,mm=map(int,key.split('-'))
        method='由次年同比倒算' if i in (0,1) else '含图读的同比倒算'
        add(yy-1,mm,values[key]/(1+p/100),method,refs[key]+'+R05图+R06图')
add(2024,5,values['2025-05']/.915,'由次年同比倒算','R05+R05图')
calendar=[f'{y}-{m:02d}' for y in range(2024,2027) for m in range(1,13)]
assert len(values)==30
write('retail_rebuilt.csv',['月份','主流线上销量_万台','数值性质','来源代码'],
      ([k,round(values[k],1) if k in values else '',methods.get(k,'未取得同口径数值'),refs.get(k,'')] for k in calendar))
def v(y,m):return values[f'{y}-{m:02d}']
def total(y,ms):return sum(v(y,m) for m in ms)
checks=[]
for n,t,change,code in [(6,1874.8,-10.6,'R06'),(7,2221.6,-16.3,'R07b'),(10,3212.3,-22.0,'R10')]:
    for y,bench in [(2026,t),(2025,t/(1+change/100))]:
        a=total(y,range(1,n+1))
        checks.append([y,n,round(a,2),round(bench,2),round(a-bench,2),round(100*(a/bench-1),3),code])
write('cumulative_check.csv',['年份','累计至月','逐月加总_万台','累计披露或同比倒算_万台','差值_万台','相对差_%','来源'],checks)
assert max(abs(x[5]) for x in checks)<1
assert abs(2221.6-1874.8-v(2026,7))<1e-5
assert max(abs(barvol[i]-values[months[i]]) for i in yb)<1.5
assert max(abs(yoy[i]-p) for i,p in anchors.items())<.5
# print('Series:',[(k,round(values[k],1)) for k in sorted(values)])
print('Cumulative checks within report family:',checks)
