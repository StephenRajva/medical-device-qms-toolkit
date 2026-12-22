"""Document control (ISO 13485 clause 4.2.4): register integrity, periodic review, DCN release checks, retraining impact."""
import pandas as pd


def register_findings(docs, today):
    f = []
    rel = docs[docs["status"] == "Released"]
    for doc_id, g in rel.groupby("doc_id"):
        if len(g) > 1:
            f.append({"doc_id": doc_id, "check": "multiple_released_revisions",
                      "detail": f"revisions {', '.join(sorted(g['revision']))} both Released; obsolete the older one", "severity": "Major"})
    latest = rel.sort_values("revision").drop_duplicates("doc_id", keep="last")
    due = pd.to_datetime(latest["effective_date"]) + pd.to_timedelta(latest["review_period_months"] * 30.44, unit="D")
    for (_, d), dd in zip(latest.iterrows(), due):
        days = (dd.date() - today).days
        if days < 0:
            f.append({"doc_id": d["doc_id"], "check": "periodic_review_overdue", "detail": f"review was due {dd.date()} ({-days} days ago)", "severity": "Minor"})
        elif days <= 60:
            f.append({"doc_id": d["doc_id"], "check": "periodic_review_due_soon", "detail": f"review due {dd.date()}", "severity": "Observation"})
    return pd.DataFrame(f, columns=["doc_id", "check", "detail", "severity"])


def check_dcn(dcn, docs):
    """Return a list of problems that block release of one Document Change Note."""
    problems = []
    cur = docs[(docs["doc_id"] == dcn["doc_id"]) & (docs["status"] == "Released")]
    if cur.empty:
        return ["document not in the controlled register"]
    current_rev = max(cur["revision"])
    if dcn["from_rev"] != current_rev:
        problems.append(f"from_rev {dcn['from_rev']} does not match current released rev {current_rev}")
    if int(dcn["to_rev"]) != int(current_rev) + 1:
        problems.append(f"to_rev should be {int(current_rev) + 1:02d}, not {dcn['to_rev']} (no skipped revisions)")
    for role in ("author", "reviewer", "approver"):
        if not str(dcn[role]).strip():
            problems.append(f"missing {role}")
    if dcn["author"] and dcn["author"] in (dcn["reviewer"], dcn["approver"]):
        problems.append("author cannot review or approve own change (independent review)")
    if not dcn["redline_attached"]:
        problems.append("redline / change summary not attached")
    if not str(dcn["reason"]).strip():
        problems.append("reason for change missing")
    return problems


def dcn_report(dcns, docs):
    out = []
    for _, d in dcns.iterrows():
        p = check_dcn(d, docs)
        out.append({"dcn_id": d["dcn_id"], "doc_id": d["doc_id"], "ready_for_release": not p, "issues": "; ".join(p),
                    "retraining_on_release": bool(d["training_required"])})
    return pd.DataFrame(out)


def training_gaps(matrix):
    g = matrix[matrix["trained_rev"] != matrix["current_rev"]].copy()
    g["gap"] = "trained on rev " + g["trained_rev"] + ", current rev " + g["current_rev"]
    return g[["person", "dept", "doc_id", "gap"]]


def training_compliance(matrix):
    m = matrix.assign(ok=matrix["trained_rev"] == matrix["current_rev"])
    return m.groupby("dept")["ok"].mean().round(3).sort_values()
