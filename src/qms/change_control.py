"""Design change control (ISO 13485 clause 7.3.9): ECR/ECN completeness before implementation."""
import pandas as pd

REQUIRED_TEXT = ["reason", "description", "affected_items", "risk_impact", "regulatory_impact", "approvals"]
REQUIRED_DECISIONS = ["rmf_updated", "vv_required", "labeling_impact", "training_impact"]
REQUIRED_APPROVERS = {"QA", "RA"}


def check_change(r):
    gaps = []
    for f in REQUIRED_TEXT:
        if not str(r.get(f) or "").strip():
            gaps.append(f"{f} not documented")
    for f in REQUIRED_DECISIONS:
        if r.get(f) is None or pd.isna(r.get(f)):
            gaps.append(f"{f} decision not recorded")
    if r.get("vv_required") is True and not str(r.get("vv_evidence") or "").strip():
        gaps.append("V&V required but no evidence referenced")
    approvers = {a.strip() for a in str(r.get("approvals") or "").split(";") if a.strip()}
    missing = REQUIRED_APPROVERS - approvers
    if missing:
        gaps.append("missing approval: " + ", ".join(sorted(missing)))
    if r.get("labeling_impact") is True and "IFU" not in str(r.get("affected_items")) and "label" not in str(r.get("affected_items")).lower():
        gaps.append("labeling impact flagged but IFU/label not listed in affected items")
    if str(r.get("implementation_date") or "").strip() and gaps:
        gaps.append("implemented before the record was complete")
    return gaps


def change_report(changes):
    rows = []
    for _, r in changes.iterrows():
        g = check_change(r.to_dict())
        done = len(REQUIRED_TEXT) + len(REQUIRED_DECISIONS) + 1
        rows.append({"ecn_id": r["ecn_id"], "title": r["title"], "complete": not g, "gaps": "; ".join(g),
                     "completeness_pct": round(100 * max(0, done - len([x for x in g if "implemented before" not in x])) / done)})
    return pd.DataFrame(rows)
