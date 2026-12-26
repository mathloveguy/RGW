// All gas rates refer to methane mass, never wet gas volume.
'use strict'
const fields=['block','hours','base_kg_h','trial_kg_h','base_fugitive_kg_h','trial_fugitive_kg_h','engine_kg_h','boiler_kg_h']
const settings={
  capture:[155000,0,1e10,'Collection bid ($)'],
  fixed:[21000,0,1e9,'Collection service ($/yr)'],
  price:[0.0862,0,5,'Electricity ($/kWh)'],
  fuel:[9,0,250,'Fuel saved ($/GJ)'],
  heat:[65000,0,1e10,'Heat connection ($)'],
  service:[4000,0,1e9,'Heat service ($/yr)'],
  years:[10,1,30,'Life (years)'],
  rate:[10,0,100,'Real discount rate (%)'],
  decline:[4,0,100,'Annual gas decline (%)'],
  kwh:[4.35,0,8,'Net power (kWh/kg)'],
  variable:[0.025,0,3,'Power upkeep ($/kWh)'],
  gj:[0.046,0,0.055,'Fuel displaced (GJ/kg)'],
  treat:[0.035,0,10,'Heat treatment ($/kg)'],
  aux:[0.2,0,10,'Collection load (kWh/kg)'],
  auxPrice:[0.0862,0,5,'Collection power ($/kWh)'],
  powerSlip:[1.6,0,100,'Power methane slip (%)'],
  heatSlip:[1,0,100,'Boiler methane slip (%)'],
  flareSlip:[1,0,100,'Flare methane slip (%)'],
  buyer:[20,0,100,'Buyer share of gains (%)']
}
const defaults=Object.fromEntries(Object.entries(settings).map(([k,x])=>[k,x[0]]))
function parse(text){
  const lines=text.trim().split(/\r?\n/).map(l=>l.split(',').map(v=>v.trim()))
  if(lines.shift().join(',')!==fields.join(','))throw Error('Use the exact header in the CSV template.')
  if(!lines.length||lines.length>8760)throw Error('Enter 1 to 8,760 blocks.')
  const ids=new Set()
  let sum=0
  const blocks=lines.map(([id,...values],i)=>{
    if(!/^[a-zA-Z0-9][a-zA-Z0-9_-]{0,45}$/.test(id)||ids.has(id))throw Error('Use unique short block IDs. Check line '+(i+2)+'.')
    ids.add(id)
    if(values.length!==7||values.some(v=>!/^\d+(\.\d+)?$/.test(v)||+v>1e6))throw Error('Missing or invalid rate on line '+(i+2)+'. Use nonnegative numbers.')
    const [hours,base,trial,air0,air1,engine,boiler]=values.map(Number)
    if(!hours)throw Error('Block hours must be positive.')
    sum+=hours
    return {id,hours,base,trial,air0,air1,engine,boiler}
  })
  if(Math.abs(sum-8760)>1e-5)throw Error('Annual block hours sum to '+sum+'. Expected 8,760 including outages.')
  return blocks
}
const options=['Existing','Heat only','Collection','Both']
const cases=[{name:'Quoted',lift:1,tariff:1,cost:1},{name:'80% gain',lift:.8,tariff:1,cost:1},
  {name:'Combined stress',lift:.8,tariff:.8,cost:1.2},
  {name:'Stress with flat gas',lift:.8,tariff:.8,cost:1.2,decay:0},
  {name:'Stress with faster decline',lift:.8,tariff:.8,cost:1.2,decay:2}]
function dispatch(supply,engine,boiler,power,heat){
  // Sort by marginal value above flaring. Each kg can go to one sink.
  let e=0,h=0
  if(power>=heat){
    if(power>0)e=Math.min(engine,supply)
    if(heat>0)h=Math.min(boiler,supply-e)
  }else{
    if(heat>0)h=Math.min(boiler,supply)
    if(power>0)e=Math.min(engine,supply-h)
  }
  return {e,h,f:Math.max(0,supply-e-h)}
}
function run(blocks,p,c){
  const elec=p.price*c.tariff, power=(elec-p.variable)*p.kwh, heat=p.fuel*c.tariff*p.gj-p.treat
  const pv=Array.from({length:p.years},(_,i)=>(1+p.rate/100)**(-i-1))
  const annuity=pv.reduce((a,b)=>a+b,0)
  const plans=options.map((name,id)=>{
    const add=id>=2, warm=id%2!==0
    const cap=((add?p.capture:0)+(warm?p.heat:0))*c.cost
    const fixed=(add?p.fixed:0)+(warm?p.service:0)
    let total=-cap
    const rows=[]
    for(let i=0;i<p.years;i++){
      const decline=Math.max(0,1-(c.decay??1)*p.decline/100)**i
      let e=0,h=0,f=0,extra=0,load=0,air=0
      for(const b of blocks){
        const weight=b.hours*decline
        // Preserve adverse effects in full.
        const smaller=d=>add?Math.min(d,d*c.lift):0
        const gain=smaller(b.trial-b.base), avoided=smaller(b.air0-b.air1)
        const d=dispatch((b.base+gain)*decline,b.engine,warm?b.boiler:0,power,heat)
        e+=d.e*b.hours;h+=d.h*b.hours;f+=d.f*b.hours
        extra+=weight*gain;load+=weight*Math.max(0,gain)*p.aux
        // Smaller paired improvement. Stack losses are outside this boundary.
        air+=weight*Math.min(gain,avoided)
      }
      const stack=(e*p.powerSlip+h*p.heatSlip+f*p.flareSlip)/100
      const cash=e*power+h*heat-load*p.auxPrice-fixed
      total+=pv[i]*cash
      rows.push({year:i+1,e,h,f,extra,air,stack,load,cash,total})
    }
    return {id,name,cap,fixed,total,rows}
  })
  const better=(a,b)=>a.total>=b.total?a:b
  const ref=better(plans[0],plans[1]), chosen=better(plans[2],plans[3])
  function compare(plan){
    const npv=plan.total-ref.total
    const rows=plan.rows.map((r,i)=>{
      const b=ref.rows[i]
      return {year:r.year,engine_delta_kg:r.e-b.e,boiler_delta_kg:r.h-b.h,flare_delta_kg:r.f-b.f,
        extra_kg:r.extra,aux_kWh:r.load,air_bound_kg:r.air,stack_delta_kg:r.stack-b.stack,
        net_CH4_t:(r.air-(r.stack-b.stack))/1000,cash_USD:r.cash-b.cash,cumulative_PV_USD:r.total-b.total}
    })
    // Customer keeps a share of positive after-service cash, operator bears losses.
    // A forgone heat investment is not revenue to the provider.
    const forgone=plan.id===2 && ref.id===1 ? ref.cap : 0
    const retained=forgone+rows.reduce((s,r,i)=>s+Math.max(0,r.cash_USD)*pv[i]*p.buyer/100,0)
    return {name:plan.name,ref:ref.name,rows,npv,annual:npv/annuity,
      incrementalCapital:plan.cap-ref.cap,capLimit:p.capture*c.cost+npv,
      sellerLimit:p.capture*c.cost+npv-retained,buyerPV:retained,
      sellerPV:npv-retained,net:rows[0].net_CH4_t,
      totalMethane:rows.reduce((s,r)=>s+r.net_CH4_t,0),
      series:[ref.cap-plan.cap,...rows.map(r=>r.cumulative_PV_USD)]}
  }
  return {scenario:c.name,factor:c.cost,all:plans.map(compare),winner:chosen.id,ref:ref.id}
}
function evaluate(text,overrides={}){
  const p={...defaults,...overrides}
  if(overrides.auxPrice===undefined)p.auxPrice=p.price
  for(const [k,[,min,max,label]] of Object.entries(settings)){
    if(!Number.isFinite(p[k])||p[k]<min||p[k]>max||(k==='years'&&!Number.isInteger(p[k])))throw Error('Check '+label+' ('+min+' to '+max+').')
  }
  const blocks=parse(text)
  const results=cases.map(c=>run(blocks,p,c))
  // Choose a single installation against all scenarios before any investment.
  const worst=id=>Math.min(...results.map(x=>x.all[id].sellerPV))
  const viable=id=>results.every(x=>{
    const v=x.all[id]
    return v.rows.every(row=>row.net_CH4_t>0 && row.extra_kg>0 && row.air_bound_kg>0) && v.buyerPV>0 && v.sellerPV>0
  })
  const id=viable(2)!==viable(3)?(viable(2)?2:3):(worst(2)>=worst(3)?2:3)
  const casesForChoice=results.map(x=>x.all[id])
  return {p,blocks,results,id,pass:viable(id),chosen:casesForChoice[0],scenarios:casesForChoice}
}
function report(a){
  const keys=Object.keys(a.chosen.rows[0])
  const rows=[['scenario','design','counterfactual','selected_at_quote','annual_equivalent_USD','NPV_USD',
    'collection_bid_limit_USD','seller_limit_after_overrun_USD','buyer_PV_USD',...keys,...Object.keys(settings)]]
  for(const out of a.results){
    for(const plan of out.all.slice(2)){
      for(const r of plan.rows)rows.push([out.scenario,plan.name,plan.ref,Number(plan.name===a.chosen.name),
        plan.annual,plan.npv,plan.capLimit,plan.sellerLimit,plan.buyerPV,...Object.values(r),...Object.keys(settings).map(k=>a.p[k])])
    }
  }
  return rows.map(row=>row.map(v=>typeof v==='number'?+v.toFixed(6):v).join(',')).join('\r\n')+'\r\n'
}
if(typeof module!=='undefined')module.exports={evaluate,parse,dispatch,report,settings,defaults}
