"""Replay the fixed rule on the earlier 2021-22 panel and check both implementations."""
from rank import read, score, choose, audit
import csv, json, subprocess, sys
from pathlib import Path
from statistics import mean

out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['cohort','month','eligible','missing_next','picked','missing_selected','review_scfm','size_scfm','total_scfm','best_ten_scfm'])
for file,cohort,start,stop in zip(sys.argv[1:],['earlier','development'],[2021*12+4,2023*12+4],[2022*12+11,2024*12+5],strict=True):
    path=Path(file)
    results=[]
    history=read(path)
    months=[f'{t//12}-{t%12+1:02}' for t in range(start,stop)]
    program="""const {review}=require('../pilot/review.js')
const raw=require('fs').readFileSync(process.argv[1],'utf8')
console.log(JSON.stringify(process.argv.slice(2).map(m=>review(raw,m,10).picked.map(r=>r.name))))"""
    web=json.loads(subprocess.check_output(['node','-e',program,str(path),*months]))
    for t,names in zip(range(start,stop),web,strict=True):
        scores=score(history,t)
        ids=choose(scores,'latest_drop',10)
        assert ids==names and len(ids)==10 and min(scores[k]['latest_drop'] for k in names)>0
        ref,rule,*_=audit(history,t,3,10,'first')
        out.writerow([cohort,rule[0],rule[3],rule[4],10,rule[-1],rule[7],ref[7],rule[8],rule[9]])
        results.append([rule[7],ref[7],100*rule[7]/rule[8],100*ref[7]/rule[8],100*rule[7]/rule[9],rule[7]>ref[7],rule[-1]])
    print(cohort,len(results),[round(mean(x),3) for x in list(zip(*results))[:-2]],
          sum(x[-2] for x in results),sum(x[-1] for x in results),file=sys.stderr)
