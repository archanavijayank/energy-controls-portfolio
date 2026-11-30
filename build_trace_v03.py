import numpy as np,pandas as pd,json
from pathlib import Path
p=Path(__file__).parent
rng=np.random.default_rng(42)
sites=[('VBB',300,450,50,11),('Hornsdale',150,193.5,150,10.5),('Gambit',100,175,100,-6)]
rows=[]
for site,mw,cap,market,tz in sites:
 soc=cap*.5; prev=0
 for i,t in enumerate(pd.date_range('2026-11-01',periods=8640,freq='5min',tz='UTC')):
  h=(t.hour+t.minute/60+tz)%24; d=i//288; k=i%288
  request=market*(-.8 if 10<=h<13 else .85 if 17<=h<20 else .12*np.sin(h))
  grid=request*.55 if d%7==2 and 210<=k<225 else request
  thermal=mw*(.45 if d%5==1 and 200<=k<230 else 1)
  limit=min(market,thermal); feasible=float(np.clip(grid,-min(limit,(cap-soc)*12/.95),min(limit,soc*12*.95)))
  ramp=float(np.clip(feasible,prev-mw*.12,prev+mw*.12)); controller=ramp; equipment=controller; truth='normal'
  if d%6==3 and 212<=k<224: controller=ramp*.6; equipment=controller; truth='controller'
  if d%5==3 and 218<=k<232: equipment=controller*.55; truth='multiple' if truth=='controller' else 'equipment'
  meter=equipment+rng.normal(0,mw*.003); age=0
  if d%7==4 and 215<=k<225: meter+=mw*.12; truth='meter'
  if d%8==3 and 220<=k<226: age=600; truth='stale'
  if d%9==3 and 226<=k<230: truth='missing'; controller=np.nan
  soc=float(np.clip(soc-(equipment/.95 if equipment>=0 else equipment*.95)/12,0,cap)); prev=ramp
  rows.append([site,t.isoformat(),mw,cap,request,grid,thermal,feasible,ramp,controller,equipment,meter,age,soc,truth])
cols='site timestamp rated_mw capacity_mwh request grid thermal_limit feasible ramp_expected controller equipment meter age_seconds stored_mwh truth'.split(); df=pd.DataFrame(rows,columns=cols)
def classify(r):
 if r.age_seconds>300:return 'stale'
 if pd.isna(r.controller):return 'missing'
 tol=max(1,r.rated_mw*.015)
 a=abs(r.ramp_expected-r.controller)>tol;b=abs(r.controller-r.equipment)>tol;c=abs(r.equipment-r.meter)>tol
 return 'multiple' if a and b else 'controller' if a else 'equipment' if b else 'meter' if c else 'normal'
df['prediction']=df.apply(classify,axis=1);df.to_csv(p/'fleet_v03.csv',index=False,float_format='%.5f')
# group contiguous observed events, keep evidence snapshots and signed dispatch gap magnitude
E=[]
for site,g in df.groupby('site',sort=False):
 for _,q in g.groupby(g.prediction.ne(g.prediction.shift()).cumsum()):
  r=q.iloc[0]; typ=r.prediction
  if typ=='normal':continue
  gap=None if typ=='stale' else round(float((q.ramp_expected-q.meter).abs().sum()/12),2)
  E.append(dict(site=site,start=r.timestamp,duration=len(q)*5,type=typ,gap=gap,signals=[None if pd.isna(r[x]) else round(float(r[x]),2) for x in ['request','grid','feasible','ramp_expected','controller','equipment','meter']],priority='Evidence review' if typ in ['stale','missing'] else 'Performance review'))
pd.DataFrame(E).to_csv(p/'fleet_v03_events.csv',index=False)
print(pd.crosstab(df.truth,df.prediction));print('events',len(E),pd.Series([e['type'] for e in E]).value_counts().to_dict()); print('baseline',((df.feasible-df.meter).abs()>1).sum())
html='''<!doctype html><html><meta charset=utf-8><title>Dispatch Decision Trace 0.3</title><style>body{font:15px system-ui;background:#101722;color:#e4edf6;margin:0;padding:28px}main{max-width:1150px;margin:auto}section{background:#1b2838;padding:20px;border-radius:12px;margin:16px 0}h1{font-size:30px}small{color:#a7b8ca}select,button{background:#26384b;color:white;padding:10px;border:1px solid #536678;border-radius:6px}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:10px;border-bottom:1px solid #39495b}tr[data-id]{cursor:pointer}tr[data-id]:hover{background:#30465b}.bar{height:9px;background:#65b9ff;border-radius:5px} .grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}@media(max-width:800px){.grid{display:block}section{overflow:auto}}</style><main><small>INDEPENDENT PRODUCT EXPERIMENT / SYNTHETIC DATA</small><h1>Dispatch Decision Trace · Fleet intelligence</h1><p>3 reference sites · 818.5 MWh · 25,920 five-minute observations · November 2026 (UTC)</p><section><label>Site <select id=site><option>All</option><option>VBB</option><option>Hornsdale</option><option>Gambit</option></select></label> <label>Event <select id=kind><option>All</option><option>controller</option><option>equipment</option><option>multiple</option><option>meter</option><option>stale</option><option>missing</option></select></label><p id=summary></p><small>Evidence-quality events require separate review. Ranking by absolute power difference integrated over time is illustrative, not safety priority.</small></section><div class=grid><section><h2>Investigation queue</h2><table><thead><tr><th>Site / event</th><th>Duration</th><th>Gap MWh*</th></tr></thead><tbody id=list></tbody></table></section><section><h2>Decision trace</h2><div id=detail>Select an event.</div><button id=export>Export selected event</button><p><small>*Absolute tracking difference, not actual lost energy or revenue. Trace shows first interval of event. A mismatch does not establish root cause.</small></p></section></div><p><small>Read-only simulation; not Tesla software. No actual facility telemetry. No safety or grid-compliance decisions supported.</small></p></main><script>const events=DATA;let chosen;const $=x=>document.getElementById(x);function show(i){chosen=events[i];let e=chosen;let names=['Commercial request','Grid instruction','Feasible power','Ramp-adjusted expectation','Controller command','Equipment response','Site meter'];$('detail').innerHTML=`<h3>${e.site} · ${e.type}</h3><p>${e.start} · ${e.duration} min</p>`+names.map((n,j)=>`<p>${n}: <b>${e.signals[j]===null?'Missing':e.signals[j]+' MW'}</b><div class=bar style="width:${Math.min(100,Math.abs(e.signals[j]||0)/300*100)}%"></div></p>`).join('')+`<p>${({stale:'Verify timestamps and restore fresh evidence.',missing:'Retrieve controller logs before localization.',controller:'Compare controller configuration and execution records.',equipment:'Review equipment event records and response.',multiple:'Investigate both observed mismatches; do not assume one cause.',meter:'Reconcile meter timestamps and measurement aggregation.'})[e.type]}</p>`;} function render(){let a=events.map((e,i)=>({...e,i})).filter(e=>($('site').value==='All'||e.site===$('site').value)&&($('kind').value==='All'||e.type===$('kind').value)).sort((a,b)=>(b.gap??-1)-(a.gap??-1));$('summary').textContent=a.length+' grouped review events';$('list').innerHTML=a.map(e=>`<tr data-id=${e.i}><td>${e.site}<br><small>${e.type} · ${e.start.slice(5,16)}</small></td><td>${e.duration} min</td><td>${e.gap??'Unknown'}</td></tr>`).join('');if(a.length)show(a[0].i);else{chosen=null;$('detail').textContent='No matching events';}}$('list').onclick=e=>{let r=e.target.closest('tr[data-id]');if(r)show(+r.dataset.id)};$('site').onchange=$('kind').onchange=render;$('export').onclick=()=>{if(!chosen)return;let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(chosen,null,2)],{type:'application/json'}));a.download='synthetic-event.json';a.click();URL.revokeObjectURL(a.href)};render();</script></html>'''.replace('DATA;',json.dumps(E,allow_nan=False)+';')
(p/'dispatch_decision_trace_v03.html').write_text(html)
