from regintel.core import *
from pathlib import Path
from dataclasses import replace
import json
def run():
    reg=json.loads(Path("fixtures/registry.json").read_text())
    notices=[Notice(**x) for x in json.loads(Path("fixtures/notices.json").read_text())]
    results=[]
    for c in json.loads(Path("evals/cases.json").read_text()):
        n=notices[c["index"]]; owner=Actor("owner",("Compliance.Prepare",)); reviewer=Actor("reviewer",("Compliance.Review",))
        if c.get("self"): owner=reviewer
        if c.get("tamper"): n=replace(n,text="tampered")
        try:
            a=triage(n,reg,date(2026,12,27)); actual=a.priority
            if c.get("review"):
                latest=replace(n,revision=2) if c.get("stale") else n
                registry={latest.source_id:fingerprint(latest)} if c.get("stale") else reg
                a=review(a,latest,registry,owner,reviewer,c["review"],"Synthetic evidence reviewed")
                actual=a.status
        except Rejected as e: actual=e.code
        results.append({"id":c["id"],"expected":c["expected"],"actual":actual,"passed":actual==c["expected"]})
    return {"total":len(results),"passed":sum(r["passed"] for r in results),"cases":results}
if __name__=="__main__":
    r=run(); print(json.dumps(r,indent=2)); raise SystemExit(r["total"]!=r["passed"])
