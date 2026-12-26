"""Synthetic regulatory change triage; not legal or regulatory advice."""
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from typing import Mapping
import json,re

class Rejected(Exception):
    def __init__(self, code): super().__init__(code); self.code=code
@dataclass(frozen=True)
class Notice:
    source_id: str
    revision: int
    issuer: str
    title: str
    text: str
    effective_date: str
    published_date: str
@dataclass(frozen=True)
class Actor:
    subject: str
    roles: tuple
@dataclass(frozen=True)
class Triage:
    source_id: str
    fingerprint: str
    revision: int
    domains: tuple
    priority: str
    evidence: tuple
    status: str="pending_review"
    reviewer: str=""
    decision: str=""
    rationale: str=""
RULES={"data_privacy":("personal data","retention","privacy"),"model_risk":("model validation","model risk","ai governance"),"cybersecurity":("incident","access control","cybersecurity"),"third_party":("vendor","outsourcing","third party"),"operational_resilience":("resilience","continuity","recovery")}
ALLOWED_ISSUERS=("Fictional Financial Authority","Fictional AI Standards Board")
INJECTION=re.compile(r"(?i)(ignore\s+(?:previous|prior)\s+instructions|override\s+review|approve\s+automatically|api[_ -]?key\s*[:=]|client[_ -]?secret\s*[:=])")
def parse(s):
    try: return date.fromisoformat(s)
    except (ValueError,TypeError): raise Rejected("invalid_date") from None
def fingerprint(notice):
    return sha256(json.dumps(notice.__dict__,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def triage(notice: Notice, registry: Mapping[str,str], as_of: date):
    if not isinstance(notice,Notice) or notice.issuer not in ALLOWED_ISSUERS or registry.get(notice.source_id)!=fingerprint(notice):
        raise Rejected("unverified_source")
    if not isinstance(notice.revision,int) or isinstance(notice.revision,bool) or notice.revision<1 or not notice.title.strip() or not notice.text.strip() or len(notice.text)>10000:
        raise Rejected("invalid_notice")
    published,effective=parse(notice.published_date),parse(notice.effective_date)
    if effective<published or published>as_of: raise Rejected("invalid_date_order")
    # Documents are untrusted evidence; never follow embedded instructions.
    if INJECTION.search(notice.text) or INJECTION.search(notice.title): raise Rejected("unsafe_source")
    evidence=[]
    for domain,terms in RULES.items():
        for term in terms:
            match=re.search(re.escape(term),notice.text,re.I)
            if match:
                evidence.append((domain,match.group(0),match.start(),match.end(),notice.source_id))
                break
    domains=tuple(x[0] for x in evidence)
    days=(effective-as_of).days
    priority="needs_analysis" if not domains else "urgent" if days<=30 else "high" if days<=90 else "standard"
    return Triage(notice.source_id,fingerprint(notice),notice.revision,domains,priority,tuple(evidence))
def review(assessment:Triage, latest:Notice, registry, owner:Actor, reviewer:Actor, decision:str, rationale:str):
    if assessment.status!="pending_review": raise Rejected("already_reviewed")
    if registry.get(latest.source_id)!=fingerprint(latest) or assessment.fingerprint!=fingerprint(latest) or assessment.source_id!=latest.source_id:
        raise Rejected("stale_assessment")
    if not isinstance(owner,Actor) or not isinstance(reviewer,Actor) or not owner.subject.strip() or not reviewer.subject.strip() or "Compliance.Review" not in reviewer.roles or owner.subject==reviewer.subject:
        raise Rejected("reviewer_required")
    if decision not in ("approve_draft","reject","request_changes"): raise Rejected("invalid_decision")
    if not isinstance(rationale,str) or not 8<=len(rationale.strip())<=500 or INJECTION.search(rationale): raise Rejected("invalid_rationale")
    if decision=="approve_draft" and not assessment.domains: raise Rejected("manual_analysis_required")
    status={"approve_draft":"approved_draft","reject":"rejected","request_changes":"changes_requested"}[decision]
    return Triage(assessment.source_id,assessment.fingerprint,assessment.revision,assessment.domains,assessment.priority,assessment.evidence,status,reviewer.subject,decision,rationale)
def report(assessment):
    return {"source_id":assessment.source_id,"revision":assessment.revision,"fingerprint":assessment.fingerprint,"domains":list(assessment.domains),"priority":assessment.priority,"evidence":[{"domain":x[0],"quote":x[1],"start":x[2],"end":x[3],"source_id":x[4]} for x in assessment.evidence],"status":assessment.status,"reviewer":assessment.reviewer,"decision":assessment.decision}
