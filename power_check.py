from pathlib import Path
import math,csv
here=Path(__file__).resolve().parent
def read(filename,origin='Data'):
    with (here/origin/(filename+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(name,rows):
    with (here/'Data'/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader();w.writerows(rows)
fix=read('Table1_fixed')
assert [int(t['gap_months']) for t in fix]==list(range(0,28,3))
assert all(math.isclose(float(r['extra_units'])*2.33/1e3,float(r['extra_tonnes'])) for r in fix)
assert math.isclose(float(fix[0]['extra_cny_total']),97240000*float(fix[0]['extra_cny']))
assert all(float(fix[i]['extra_cny_total'])>float(fix[i+1]['extra_cny_total']) for i in range(9))
fleet_energy=next(x for x in read('S_budget_cny') if x['item']=='energy')
for r in fix:
    n=int(r['gap_months'])//3
    print(r['gap_months'],r['start'],' '.join(f'{float(r[k])/m:,.{i}f}' for k,m,i in [('early_per100',1,1),('travel_years_lost',1,2),('extra_cny',1,2),('extra_per100',1,2),('extra_cny_total',1e8,2),('extra_units',1e4,0),('extra_tonnes',1e4,2)]),'|quarter difference|',round((float(fix[n-1]['extra_cny_total'])-float(r['extra_cny_total']))/1e8,3) if n else '')
for i,j in [(0,1),(0,2),(0,4),(4,8),(0,8),(0,9),(2,4),(8,9)]:
    print(i,j,[(k,round((float(fix[i][k])-float(fix[j][k]))/m,4)) for k,m in [('extra_cny_total',1e8),('extra_units',1e4),('extra_tonnes',1e4)]])
b={r['item']:float(r['constant']) for r in read('S_budget_cny')}
gates=b['gate_capital']+b['gate_maintenance']+b['gate_energy']
both=sum(b.values())
cap=b['gate_capital']+b['initial_devices']+b['initial_cabinets']+b['installation']/2
eb=b['gate_energy']+b['energy']
eg=b['gate_energy']
annual=60e6
out=[]
print('Daytime overlap scenario 50pct')
for plan,cost,energy in [('seats',gates,eg),('both_fixed',both,eb),('loans_only',both-gates,eb-eg),('both_decline_fixed',float(read('F3_plans')[1]['total_cny']),eg+float(fleet_energy['orders_only'])),('both_adaptive',float(read('F3_plans')[2]['total_cny']),eg+float(fleet_energy['scale_down']))]:
    annualK=energy/.8/10
    print(plan,'annual kWh',annualK,'elec fraction',100*energy/cost, 'zero-cost residual',(cost-energy)/1e8,'kwh share of 60GWh',annualK/annual,'matched benefit, half 0.30',annualK*5*.30/1e4,annualK*5*.30/cost*100)
    for overlap in [0,.25,.5,.75,1]:
        for delta in [.30,.5,.8]:
            benefit=annualK*10*overlap*delta
            out.append(dict(plan=plan,cost_CNY=cost,kWh_per_y=annualK,fraction_pv=overlap,value_per_kWh=delta,saving_CNY_10y=benefit,covered_percent=100*benefit/cost,remaining_cost_CNY=cost-benefit))
save('S9_onsite',out)
export=[]
for key,cost in [('port_install',b['gate_capital']),('ports_10y',gates),('5000k_devices_initial',b['initial_devices']),('seats_and_first_devices',b['initial_devices']+b['gate_capital']),('seats_devices_cabinets_and_installation',cap),('both_fixed_10y',both)]:
    print(key, 'CNY millions',cost/1e6, 'export threshold GWh at 0.3/yr', cost/.30/1e7,'pct from 18m 10y',18e6/cost*100,'pct from 180m 10y',180e6/cost*100,'10yr revenue at 740m? 7.4m/yr equivalents',cost/74e6)
    for value in [.1,.2,.3,.4]:
        for f in [0,.05,.1,.2,.5,1.]:
            v=10*annual*f*value
            export.append(dict(category=key,cost_CNY=cost,annual_generation_kWh=annual,export_fraction=f,retained_net_CNY_kWh=value,retained_10y_CNY=v,coverage_pct=100*v/cost,threshold_annual_exports_kWh=cost/value/10))
save('S9_export',export)
proj=7.4e6
print('1万 seats',gates/68.4, 'capital',b['gate_capital']/68.4,'ratio 1w to P',100*gates/68.4/(proj*10),b['gate_capital']/68.4/(proj*10),'7.4m/yr',proj*10/(gates/150480),'f5%',proj*10*.05/(gates/150480))
print('Annual allocation needed for 10k seats at different discount rates')
for rate in [0,.03,.05]:
    F=sum((1+rate)**(-t) for t in range(1,11)); cash=(b['gate_capital']/F+(gates-b['gate_capital'])/10)/68.4
    print(rate,cash,cash/proj*100)
print('carbon')
c=next(r for r in read('F3_carbon') if r['plan']=='constant' and r['benchmark']=='main44' and r['life']=='3' and float(r['W'])==10)
priv=float(fix[0]['extra_tonnes'])/1000;device=float(c['devices_kt']);kWh=130209*10*8.76*10
assert math.isclose(float(c['standby_kt']),kWh*.5777/1e6)
print(kWh,'required prop PV',max(0,1-(priv-device-kWh*.052/1e6)/((.5777-.052)*kWh/1e6)))
co=[]
for f in [0,.1,.25,.5,.75,1]:
    total=device+(.5777*(1-f)+.052*f)*kWh/1e6
    print(f,total,total/priv*100)
    co.append(dict(PV_share=f,cabinet_standby_kWh=kWh,device_kt=device,devices_and_standby_kt=total,private_incremental_kt=priv,break_even_displacement_pct=100*total/priv))
save('S9_CO2',co)
# Treat energy savings and receipts from electricity exports as alternative funding sources.
# No claim about the actual number of seats or unrestricted funds at either site.
regional=[]
for site,seats,savings,exported in [('Jinggangshan_2023_realised',1000,180000,678000),('Pudong_phase_II_reported_benchmark',10000,7400000,0)]:
    for additions in [22,24]:
        per=seats/684000*additions/22
        initial=per*b['gate_capital']
        recurrent=(gates-b['gate_capital'])*per/10
        for rate in [0,.03,.05]:
            factor=sum((1+rate)**(-year) for year in range(1,11))
            ann=initial/factor+recurrent
            row=dict(site=site,example_seats=seats,installed_per_100=additions,outlets=int(seats*additions/100),initial_CNY=initial,recurring_CNY_per_yr=recurrent,
                  undiscounted_cost_CNY_10y=initial+recurrent*10,discount_rate=rate,annual_equivalent_CNY=ann,
                  reported_annual_saving_ref_CNY=savings,required_share_of_annual_saving_pct=100*ann/savings,
                  alternative_min_net_export_receipt_CNY_kWh=ann/exported if exported else None)
            regional.append(row)
            if additions==22: print('PV regional',site,initial,initial+recurrent*10,rate,ann,100*ann/savings,ann/exported if exported else None)
save('S9_sites',regional)
case=regional[0]
hardware=[]
for devices in [0,1000]:
    cabinet_count=math.ceil(devices/(48*.80))
    initial=case['initial_CNY']+devices*80+cabinet_count*(3600+500)
    hardware.append(dict(seats=1000,ports=220,loan_units=devices,cabinets=cabinet_count,initial_CNY=initial,
              annual_net_CNY_per_export_kWh_10yr_capex_only=initial/(678000*10),share_of_savings_pct_10yr_capex_only=100*initial/(180000*10)))
save('S9_hardware',hardware)
print('Regional fractions',678000/1956000)
print('JGS export break-even, local hardware, first year and 10-year level',case['initial_CNY']/678000,case['initial_CNY']/678000/10)
print('Regional savings sensitivity based on 25-yr projected mean',case['annual_equivalent_CNY']/(2860000/25))
save('Table1_ZH',[{'缓冲月数':t['gap_months'],'假设查验日':t['start'],'假设携带率（%）':float(t['carry_pct']),'原有携带人群（万人）':float(t['people'])/1e4,'缓冲期内按原计划换购（万人）':round(float(t['before_checks_people'])/1e4,2),'查验开始后至首次乘机前按原计划换购（万人）':round(float(t['after_checks_before_flight_people'])/1e4,2),'为乘机提前换购（万人）':round(float(t['early_people'])/1e4,2),'比立即查验少花（亿元）':round(float(t['saved_vs_now_cny'])/1e8,2),'提前换购占比（%）':round(float(t['early_per100']),2),'原设备平均提前退出乘机使用（年）':round(float(t['travel_years_lost']),2),
'人均额外购机支出（元）':round(float(t['extra_cny']),2),'每百人净增购量（台）':round(float(t['extra_per100']),2),'额外支出（亿元）':round(float(t['extra_cny_total'])/1e8,2),'净增购量（万台）':round(float(t['extra_units'])/1e4,2),'新增排放（万吨CO2e）':round(float(t['extra_tonnes'])/1e4,3),'各自跟踪十年额外支出（亿元）':round(float(t['full10_cny'])*float(t['people'])/1e8,2)} for t in fix])
assert abs(cap-1084336900)<1e-3
assert all(abs(x["remaining_cost_CNY"]+x["saving_CNY_10y"]-x["cost_CNY"])<1.e-4 for x in out)
assert abs(eb-188720798.56896)<.01
print('All checks passed.')
