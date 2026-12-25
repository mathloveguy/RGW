import sys, re, glob, os, csv
import xml.etree.ElementTree as ET
KW = re.compile(r"greenhouse|methane|carbon dioxide|climate|coal|power plant|electric generating|emission|hydrofluorocarbon|refrigerant|renewable fuel|fuel economy|energy conservation standard|pipeline|natural gas|liquefied|LNG|oil and gas|landfill|nitrous|sulfur hexafluoride|vehicle|aircraft|section 202\(c\)|reliability|transmission|interconnection|leasing|NEPA|environmental impact statement|carbon capture|sequestration|45Q|45V|45Z|clean fuel|biofuel|efficiency", re.I)
def txt(e):
    return re.sub(r"\s+"," ","".join(e.itertext())).strip() if e is not None else ""
rows=[]
for f in sorted(glob.glob(sys.argv[1]+"/FR-*.xml")):
    day=os.path.basename(f)[3:13]
    try:
        root=ET.parse(f).getroot()
    except Exception as ex:
        print("parse fail",f,ex); continue
    for kind,tag in (("PROPOSED","PRORULE"),("RULE","RULE"),("NOTICE","NOTICE")):
        for d in root.iter(tag):
            pre=d.find("PREAMB")
            if pre is None: continue
            agency=txt(pre.find("AGENCY")); sub=txt(pre.find("SUBAGY")); subj=txt(pre.find("SUBJECT"))
            act=txt(pre.find("ACT")); summ=txt(pre.find("SUM")); dates=txt(pre.find("DATES"))
            frdoc=txt(d.find("FRDOC"))
            if "2027" not in dates: continue
            if not KW.search(subj+" "+summ): continue
            rows.append([day,kind,agency,sub,subj[:200],act[:80],dates[:300],frdoc[:60],summ[:600]])
with open(sys.argv[2],"w",newline="") as fh:
    w=csv.writer(fh); w.writerow(["fr_date","kind","agency","subagency","subject","action","dates","frdoc","summary"]); w.writerows(rows)
print(len(rows),"rows")
from collections import Counter
print(Counter((r[1],r[2][:40]) for r in rows).most_common(40))
