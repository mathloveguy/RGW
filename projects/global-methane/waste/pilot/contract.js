// Historical gas and power are availability screens. A signed PPA sets marginal value.
'use strict'
function screenSite(s,sites,p){
  const {price,variable,fixed,gain,uptime,paid,share,mode}=p
  for(const [k,v] of Object.entries({price,variable,fixed,gain,uptime,paid,share})){
    if(!Number.isFinite(v)||v<0||v>(['gain','uptime','paid','share'].includes(k)?100:1e10))
      throw Error('Check costs and enter percentages between 0 and 100.')
  }
  if(!(Number.isFinite(sites.mwh)&&sites.mwh>0&&sites.mwh<=10))throw Error('Net power yield must be above 0 and at most 10 MWh per tonne.')
  let volume,months=null
  if(s.local){
    months=s.local.map((b,i)=>{
      const rating=b.limit*sites.hours[i]*uptime/100
      const usable=Math.min(b.deliverable,rating)
      const available=usable-b.committed-b.flare*sites.mwh
      const extra=b.t*gain/100*sites.mwh
      const accepted=Math.min(extra,Math.max(0,available))
      return {month:i+1,rating,usable,committed:b.committed,flare:b.flare*sites.mwh,
        available,extra,accepted,blocked:extra-accepted}
    })
    const annual=months.reduce((a,b)=>a+b.available,0)
    const used=months.reduce((a,b)=>a+b.accepted,0)
    volume=Math.max(0,Math.min(used,annual))/sites.mwh
  }else if(mode==='monthly'){
    if(!s.monthly)return null
    const rated=s.monthly.limit*uptime/100,prior=s.monthly.used
    const blocks=sites.hours.map((hours,i)=>{
      const frac=hours/8760
      const spare=(hours*rated-prior[i])/sites.mwh-s.flare*frac
      return Math.min(s.t*gain/100*frac,Math.max(0,spare))
    })
    const annual=Math.max(0,(rated*8760-prior.reduce((a,b)=>a+b,0))/sites.mwh-s.flare)
    volume=Math.min(annual,blocks.reduce((a,b)=>a+b,0))
  }else{
    volume=Math.min(s.t*gain/100,Math.max(0,(s.MW*8760*uptime/100-
    (mode==='annual'?s.net:Math.max(s.net,s.prior)))/sites.mwh-s.flare))
  }
  const mwh=volume*sites.mwh,retained=paid/100*(1-share/100)
  const margin=price*retained-variable
  const operating=mwh*margin
  const floor=mwh*retained>0?(variable+fixed/mwh)/retained:null
  const minMWh=margin>0?fixed/margin:null
  return {...s,months,intake:volume,mwh,netGain:operating-fixed,floor,minMWh,operating}
}

// Optional offer in place of a fixed charge. The provider pays all fixed costs.
function offer(operating,cap,cost,verified){
  if(![operating,cap,cost].every(Number.isFinite)||cap<0||cost<0||cost>1e10)
    throw Error('Check the annual delivery cost.')
  const fee=verified===true?Math.min(cap,.8*Math.max(0,operating)):0
  return {fee,owner:operating-fee,provider:fee-cost,maxExpense:.8*fee}
}

// Four window errors, consistent with ../validation/validate.py. This is the
// economic sensitivity if an independent site-wide methane test also passes.
function verifiedEconomics(r,p,conversion,cost,errors){
  const [gas,power,variable]=errors
  if(errors.length!==3||!errors.every(x=>Number.isFinite(x)&&x>=0&&x<=1e7))
    throw Error('Use nonnegative error bounds for all three signals.')
  const kg=r.intake*1000-4*gas*8760
  const paid=Math.min(r.mwh*p.paid/100-4*power*8.76,Math.max(0,kg)*conversion/1000)
  const expense=r.mwh*p.variable+4*variable*8760
  const retained=paid*(1-p.share/100)
  const operating=retained*p.price-expense
  const eligible=kg>0&&paid>0&&operating>0
  const terms=offer(operating,p.fixed,cost,eligible)
  const priceForCap=retained>0?(p.fixed/.8+expense)/retained:null
  return {kg,paid,expense,operating,priceForCap,...terms}
}

// Invert the actual monthly constraint. With a positive marginal spread,
// both affine bounds on the surplus rise with intake once intake is creditable.
function minimumGain(s,sites,p,cost,errors){
  if(p.fixed<=0)return null
  function enough(gain){
    const r=screenSite(s,sites,{...p,gain})
    if(!r)return false
    return verifiedEconomics(r,p,sites.mwh,cost,errors).operating>=p.fixed/.8
  }
  if(!enough(100))return null
  let low=0,high=100
  for(let i=0;i<40;i++){
    const mid=(low+high)/2
    if(enough(mid))high=mid
    else low=mid
  }
  return high
}

// Private monthly records use direct gas and outlet limits instead of US profiles.
function parseOutlet(text){
  const rows=text.trim().split(/\r?\n/).map(l=>l.split(',').map(x=>x.trim()))
  if(rows.shift().join(',')!=='month,collected_t_CH4,flare_t_CH4,committed_MWh,net_MW,deliverable_MWh'||rows.length!==12)
    throw Error('Use the six-column site template with all 12 months in order.')
  const local=rows.map(([month,...values],i)=>{
    if(!/^\d{1,2}$/.test(month)||+month!==i+1||values.length!==5||values.some(x=>!/^\d+(\.\d+)?$/.test(x)||+x>1e8))
      throw Error('Check month '+(i+1)+'. Enter nonnegative decimals and no blank cells.')
    const [t,flare,committed,limit,deliverable]=values.map(Number)
    if(flare>t)throw Error('Flared methane exceeds collection in month '+month+'.')
    return {t,flare,committed,limit,deliverable}
  })
  return {name:'Local outlet',state:'Local',id:'LOCAL',epa:'',local}
}
if(typeof module!=='undefined')module.exports={screenSite,offer,verifiedEconomics,minimumGain,parseOutlet}
