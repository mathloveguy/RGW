'use strict'
// Initial reading per point per month. All calculations are for record review only.
function review(text,month,k){
  const lines=text.trim().split(/\r?\n/)
  if(lines.shift().trim()!=='well,timestamp,gas_scfm,methane_pct')throw Error('Use the four columns in the well template.')
  if(!Number.isInteger(k)||k<1||k>10000)throw Error('Use an integer review budget of 1–10,000.')
  if(!lines.length||lines.length>150000)throw Error('Import 1–150,000 initial readings.')
  const serial=x=>Number(x.slice(0,4))*12+Number(x.slice(5,7))-1
  const seen=new Set(),wells=new Map()
  let last=0
  for(let i=0;i<lines.length;i++){
    const [name,t,g,p,...rest]=lines[i].split(',').map(s=>s.trim())
    if(rest.length||!/^[A-Za-z0-9][A-Za-z0-9_-]{0,48}$/.test(name)||!/^\d{4}-\d\d-\d\dT\d\d:\d\d$/.test(t)||
       !Number.isFinite(Date.parse(t+'Z'))||new Date(t+'Z').toISOString().slice(0,16)!==t||
       ![g,p].every(s=>/^\d+(\.\d+)?$/.test(s))||+g>1e6||+p>100)
      throw Error('Check well, time, flow and methane percent on line '+(i+2)+'.')
    if(seen.has(name+' '+t))throw Error('Duplicate timestamp for '+name+'. Keep initial readings only.')
    seen.add(name+' '+t)
    const m=serial(t)
    if(!wells.has(name))wells.set(name,new Map())
    const h=wells.get(name)
    if(!h.has(m)||t<h.get(m).t)h.set(m,{t,v:+g*+p/100})
    last=Math.max(last,m)
  }
  if(month&&!/^\d{4}-(0[1-9]|1[0-2])$/.test(month))throw Error('Select a valid month.')
  const end=month?serial(month):last
  let complete=0
  const results=[]
  for(const [name,h] of wells){
    const readings=[4,3,2,1,0].map(offset=>h.get(end-offset)?.v)
    if(readings.includes(undefined))continue
    complete++
    const base=readings.slice(0,3).sort((a,b)=>a-b)[1],recent=readings[4]
    if(base>recent)results.push({name,base,previous:readings[3],recent,drop:base-recent})
  }
  if(complete<2)throw Error('Use at least two wells with five consecutive months of initial readings.')
  results.sort((x,y)=>y.drop-x.drop||(x.name<y.name?-1:1))
  return {eligible:complete,flagged:results.length,excluded:wells.size-complete,
    end:Math.floor(end/12)+'-'+String(1+end%12).padStart(2,'0'),picked:results.slice(0,k)}
}
if(typeof module!=='undefined')module.exports={review}
