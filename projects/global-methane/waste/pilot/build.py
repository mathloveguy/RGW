"""Build the standalone file from local static inputs."""
import json
from pathlib import Path
home = Path(__file__).resolve().parent

def read(name):
    return (home/name).read_text(encoding="utf8")

s = read("page.html").replace("/*REVIEW*/",read("review.js")).replace("/*WELLS*/",json.dumps(read("well-example.csv"))).replace("/*MODEL*/",read("model.js"))
s = s.replace("/*CONTRACT*/", read("contract.js"))
s = s.replace("/*OUTLET*/",json.dumps(read("outlet-example.csv")))
s = s.replace("/*RAW*/", json.dumps(read("example.csv")))
s = s.replace("/*SITES*/", read("sites.json").strip().replace("<", "\\u003c"))
(home/"Methane-Bid.html").write_text(s, encoding="utf8")
