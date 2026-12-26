from rank import audit,read
from pathlib import Path
import sys,csv
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow(['last_known_month','reading','baseline_months','eligible','missing_next','budget','rule','next_shortfall_scfm','group_shortfall_scfm','ideal_top_scfm','below_reference','missing_selected'])
for agg in ['first','median']:
    history=read(Path(sys.argv[1]),agg)
    for cutoff in range(2023*12+4,2024*12+5):
        for k in [5,10,20]:
            w.writerows(audit(history,cutoff,3,k,agg))
