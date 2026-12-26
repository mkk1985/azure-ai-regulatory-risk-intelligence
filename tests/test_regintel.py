import unittest,json
from pathlib import Path
from dataclasses import replace
from datetime import date
from regintel.core import *
REG=json.loads(Path("fixtures/registry.json").read_text())
N=[Notice(**n) for n in json.loads(Path("fixtures/notices.json").read_text())]
ASOF=date(2026,12,27)
OWNER=Actor("owner",("Compliance.Prepare",))
REVIEWER=Actor("reviewer",("Compliance.Review",))
def assess(n,registry=REG): return triage(n,registry,ASOF)
class RegTests(unittest.TestCase):
    def setUp(self): self.a=assess(N[0])
    def reject(self,code,fn):
        with self.assertRaises(Rejected) as e: fn()
        self.assertEqual(e.exception.code,code)
    def test_urgent(self): self.assertEqual(self.a.priority,"urgent")
    def test_high(self): self.assertEqual(assess(N[1]).priority,"high")
    def test_standard(self): self.assertEqual(assess(N[2]).priority,"standard")
    def test_no_mapping(self): self.assertEqual(assess(N[3]).priority,"needs_analysis")
    def test_multi_domain(self): self.assertEqual(set(assess(N[1]).domains),{"model_risk","data_privacy"})
    def test_evidence_offsets(self):
        ev=self.a.evidence[0]; self.assertEqual(N[0].text[ev[2]:ev[3]],ev[1])
    def test_tamper(self): self.reject("unverified_source",lambda:assess(replace(N[0],text="changed")))
    def test_issuer(self):
        n=replace(N[0],issuer="Unknown"); self.reject("unverified_source",lambda:assess(n,{n.source_id:fingerprint(n)}))
    def test_injection(self): self.reject("unsafe_source",lambda:assess(N[5]))
    def test_invalid_date(self):
        n=replace(N[0],effective_date="invalid"); self.reject("invalid_date",lambda:assess(n,{n.source_id:fingerprint(n)}))
    def test_date_order(self):
        n=replace(N[0],effective_date="2026-01-01"); self.reject("invalid_date_order",lambda:assess(n,{n.source_id:fingerprint(n)}))
    def test_review_draft_only(self):
        r=review(self.a,N[0],REG,OWNER,REVIEWER,"approve_draft","Evidence reviewed")
        self.assertEqual(r.status,"approved_draft")
    def test_self_review(self): self.reject("reviewer_required",lambda:review(self.a,N[0],REG,REVIEWER,REVIEWER,"approve_draft","Evidence reviewed"))
    def test_role(self): self.reject("reviewer_required",lambda:review(self.a,N[0],REG,OWNER,Actor("other",()),"approve_draft","Evidence reviewed"))
    def test_stale(self):
        n=replace(N[0],revision=2); self.reject("stale_assessment",lambda:review(self.a,n,{n.source_id:fingerprint(n)},OWNER,REVIEWER,"approve_draft","Evidence reviewed"))
    def test_already_reviewed(self):
        r=review(self.a,N[0],REG,OWNER,REVIEWER,"reject","Evidence reviewed")
        self.reject("already_reviewed",lambda:review(r,N[0],REG,OWNER,REVIEWER,"approve_draft","Evidence reviewed"))
    def test_manual_analysis(self): self.reject("manual_analysis_required",lambda:review(assess(N[3]),N[3],REG,OWNER,REVIEWER,"approve_draft","Evidence reviewed"))
    def test_invalid_decision(self): self.reject("invalid_decision",lambda:review(self.a,N[0],REG,OWNER,REVIEWER,"execute","Evidence reviewed"))
    def test_invalid_rationale(self): self.reject("invalid_rationale",lambda:review(self.a,N[0],REG,OWNER,REVIEWER,"approve_draft"," "))
