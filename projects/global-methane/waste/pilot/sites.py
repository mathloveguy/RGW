"""Regenerate the annual screen with the four pinned sources in ../outlets/README.md."""
from pathlib import Path
import sys
import json

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'outlets'))
from outlets import rows, screen, NET
from shortlist import live_status, electric, evaluate, HOURS

folder=Path(sys.argv[1])
plants={r["C"]:r for r in rows(folder/"eia8602025.zip","2___Plant","C D G") if r.get("C")}
assert plants["Plant Code"]["D"]=="Plant Name"
_,pairs=screen(folder)
data=[]
latest=live_status(folder)
months=dict(electric(folder))
for row in sorted(pairs,key=lambda x:int(x['id'])):
    if 0.8<=row['ratio']<=1.2:
        plant=plants[row['id']]
        monthly=None
        key=row['id']
        if all((y,key) in months for y in (2022,2025)):
            result=evaluate(row,latest,months)
            monthly=dict(limit=result['usable_MW'],reporting=result['filing_2022_25'],
                         used=[round(max(x,y,0),5) for x,y in zip(months[2022,key][1],months[2025,key][1],strict=True)])
        data.append(dict(monthly=monthly,name=plant['D'],state=plant['G'],id=row['id'],epa=row["landfill"],
                         MW=round(min(row['limit'],row['gross']*.93),7),
                         net=row['net'],prior=row['old'],t=round(row['col'],7),flare=round(row['flare'],7)))
assert len(data)==107
(here/'sites.json').write_text(json.dumps(dict(mwh=NET,data=data,hours=HOURS),indent=1)+'\n')
