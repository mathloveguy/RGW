const {evaluate,report}=require('./model')
const fs=require('node:fs')
const input=fs.readFileSync('example.csv','utf8')
const examples={
  national:{},
  spare_engine:{price:.2096},
  high_power:{price:.2096},
  reuse:{price:.2096,heat:20000,service:1500},
  saturated:{price:.2096,heat:20000,service:1500}
}
let table=['case,chosen,scenario,reference,net_year1_t,net_life_t,annual_equiv_USD,provider_PV,customer_PV,bid_ceiling_before_overrun_USD,pass']
for(const [site,p] of Object.entries(examples)){
  const a=evaluate(site==='saturated'?input.replaceAll(',95,',',45,').replaceAll(',32\n',',15\n'):site==='spare_engine'?input.replaceAll(',95,',',105,'):input,p)
  for(const [i,x] of a.scenarios.entries())table.push([site,x.name,a.results[i].scenario,x.ref,...[
    x.net,x.totalMethane,x.annual,x.sellerPV,x.buyerPV,x.sellerLimit/(a.results[i].factor)
  ].map(v=>v.toFixed(2)),a.pass].join(','))
  if(site==='spare_engine')fs.writeFileSync('ledger.csv',report(a).replaceAll('\r\n','\n'))
}
console.log(table.join('\n'))
