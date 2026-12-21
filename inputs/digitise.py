"""Re-read chart coordinates. Only needed to audit the supplied chart_coordinates.csv.
Pass the original June RUNTO chart (source R06, PNG) as the first argument.
"""
from pathlib import Path
import numpy as np
from PIL import Image
import csv,sys
a=np.asarray(Image.open(sys.argv[1]).convert('RGB'),float)
assert a.shape==(430,1080,3)
red_y,red_x=np.where(a[:,:,0]-a[:,:,1]>43)
pts=[]
# Seeds only locate the centre of each open marker. Fit the visible circle over the central columns.
for i,y0 in enumerate([147,84,105,111,125,135,141,147,166,154,154,165,193]):
    x0=87.5+78.75*i
    hit=(abs(red_x+.5-x0)<4.2)&(abs(red_y+.5-y0)<8)
    x,y=red_x[hit]+.5,red_y[hit]+.5
    xx,yy,c=np.linalg.lstsq(np.stack([2*x,2*y,np.ones_like(y)],1),x*x+y*y,rcond=None)[0]
    assert abs(xx-x0)<3 and abs(y0-yy)<2 and 4<np.sqrt(c+xx**2+yy**2)<7
    col=round(x0)
    intensity=(255-np.median(a[144:398,col-8:col+9,0],axis=1))/250
    j=np.where(intensity>.4)[0][0]
    bar_top=j+144+1-intensity[j]-intensity[j-1]
    pts.append([f'{2025+(i+5)//12}-{(i+5)%12+1:02d}',round(bar_top,4),round(yy,4)])
with Path(__file__).with_name('chart_coordinates.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.writer(f)
    w.writerow(['month','bar_top_px','yoy_centre_px'])
    w.writerows(pts)
