import numpy as np,pandas as pd
rng=np.random.default_rng(42)
n=2016; e=300.; eta=np.sqrt(.9); prev=0.; rows=[]
for i,t in enumerate(pd.date_range('2026-11-01',periods=n,freq='5min')):
 h=t.hour+t.minute/60; price=45-45*np.exp(-((h-12)/3)**2)+110*np.exp(-((h-18.5)/2)**2)+rng.normal(0,5)
 request=-45 if 10<=h<15 else 45 if 17<=h<21 else 0
 scenario='normal'; avail=50.; thermal=50.; missing=False
 if 500<=i<512: scenario='equipment_availability'; avail=25
 if 1110<=i<1122: scenario='thermal_derating'; thermal=20
 if 1350<=i<1356: scenario='missing_telemetry'; missing=True
 if 1650<=i<1662: scenario='unexplained_deviation'
 # illustrative reserve energy floor, not a contractual requirement
 floor=150.; cap=450.; start=e
 feasible=np.clip(request,-min(50,(cap-e)*12/eta),min(avail,thermal,max(0,(e-floor)*12*eta)))
 if scenario=='normal' and abs(feasible-request)>1e-6: scenario='energy_constraint'
 target=float(np.clip(request,-50,avail))
 actual=float(feasible if scenario!='unexplained_deviation' else feasible*.5)
 e+=(-actual*eta if actual<0 else -actual/eta)/12
 rows.append([t,'VBB_INSPIRED_SYNTHETIC',price,300,450,250,50,avail,thermal,start,request,target,prev, np.nan if missing else actual,e,scenario,missing])
 prev=np.nan if missing else actual
cols=['interval_start_AEST','facility','synthetic_price_AUD_MWh','rated_MW','capacity_MWh','reserve_MW','market_limit_MW','available_export_MW','thermal_limit_MW','initial_energy_MWh','requested_MW','target_end_MW','actual_start_MW','actual_end_MW','modeled_energy_end_MWh','injected_scenario','telemetry_missing']
df=pd.DataFrame(rows,columns=cols); df.to_csv(str(__import__('pathlib').Path(__file__).parent / 'bess_7day_synthetic.csv'),index=False,float_format='%.4f')
print(df.injected_scenario.value_counts());print(df.groupby('injected_scenario')[['requested_MW','target_end_MW','actual_end_MW']].mean()); print(df.initial_energy_MWh.min(),df.initial_energy_MWh.max())
