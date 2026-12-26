import json
from pathlib import Path
from datetime import date
from .core import Notice,triage,report,Rejected
if __name__=="__main__":
    registry=json.loads(Path("fixtures/registry.json").read_text())
    for row in json.loads(Path("fixtures/notices.json").read_text()):
        try: print(json.dumps(report(triage(Notice(**row),registry,date(2026,12,27))),indent=2))
        except Rejected as e: print(json.dumps({"source_id":row["source_id"],"status":"blocked","reason":e.code}))
