const {screenSite,offer,verifiedEconomics}=require('./contract')
const sites=require('./sites.json')
const s=sites.data.find(s=>s.id==='60701')
const defaults={price:75,variable:35,fixed:75000,gain:5,uptime:85,paid:100,share:0,mode:'monthly'}
const lean={share:10,paid:95,price:65,gain:3,uptime:80,fixed:26000}
const variants={full:{},royalty:{share:10},unpaid:{share:10,paid:95},low_price:{share:10,paid:95,price:65},
  low_gain:{share:10,paid:95,gain:3},combined:{...lean,fixed:75000},
  lean,lean_volume:{...lean,gain:5},lean_high:{...lean,price:75,gain:5},lean_low:{...lean,price:50},lean_flat:{...lean,gain:0}}
console.log('case,gain_pct,uptime_pct,price_USD_MWh,paid_pct,royalty_pct,charge_USD_yr,MWh,margin_USD_yr,floor_USD_MWh,break_even_MWh,fixed_limit_USD_yr,fee_if_verified,operator_after_fee,provider_after_20800_cost,sites_positive_fixed,positive_intake_t,adjusted_paid_MWh,adjusted_surplus,adjusted_fee,adjusted_owner,adjusted_provider,price_for_full_fee,adjusted_both_positive_sites')
for(const [name,patch] of Object.entries(variants)){
  const p={...defaults,...patch}
  const r=screenSite(s,sites,p)
  const f=offer(r.operating,p.fixed,20800,true)
  const adjusted=x=>verifiedEconomics(x,p,sites.mwh,20800,[1.5,2.5,.25])
  const risk=adjusted(r)
  const adjustedCount=sites.data.map(x=>screenSite(x,sites,p)).filter(x=>x&&adjusted(x).provider>0).length
  const cohort=sites.data.map(x=>screenSite(x,sites,p)).filter(x=>x&&x.netGain>0)
  console.log([name,p.gain,p.uptime,p.price,p.paid,p.share,p.fixed,...[
    r.mwh,r.netGain,r.floor,r.minMWh,r.operating,...(name.startsWith('lean')?[f.fee,f.owner,f.provider]:[null,null,null])
    ].map(v=>v===null?'':v.toFixed(2)),cohort.length,cohort.reduce((a,b)=>a+b.intake,0).toFixed(2),
    ...(name.startsWith('lean')?[risk.paid,risk.operating,risk.fee,risk.owner,risk.provider,risk.priceForCap].map(v=>v?.toFixed(2)??'').concat(adjustedCount):Array(7).fill(''))].join(','))
}
