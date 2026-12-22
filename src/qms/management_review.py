"""Management review input pack (ISO 13485:2016 clause 5.6.2) and internal audit coverage."""
import pandas as pd

MR_INPUTS = ["Feedback", "Complaint handling", "Reporting to regulatory authorities", "Audits", "Monitoring and measurement of processes",
             "Monitoring and measurement of product", "Corrective action", "Preventive action", "Follow-up actions from previous management reviews",
             "Changes that could affect the QMS", "Recommendations for improvement", "Applicable new or revised regulatory requirements"]
QMS_CLAUSES = ["4.1", "4.2", "5.1-5.5", "5.6", "6.1-6.4", "7.1", "7.2", "7.3", "7.4", "7.5", "7.6", "8.1-8.2", "8.3", "8.4", "8.5"]


def audit_coverage(audits):
    covered = set()
    for c in audits["clauses"]:
        for x in str(c).split(","):
            covered.add(x.strip())
    rows = []
    for cl in QMS_CLAUSES:
        parts = cl.split("-")
        if len(parts) == 2:
            major = parts[0].split(".")[0]
            lo, hi = int(parts[0].split(".")[1]), int(parts[1].split(".")[1])
            hit = any(c.split(".")[0] == major and len(c.split(".")) > 1 and lo <= int(c.split(".")[1]) <= hi for c in covered)
        else:
            hit = any(c == cl or c.startswith(cl + ".") for c in covered)
        rows.append({"clause_group": cl, "audited_this_year": hit})
    return pd.DataFrame(rows)


def action_status(actions, today):
    a = actions.copy()
    t = pd.Timestamp(today)
    a["status"] = ["Closed late" if pd.notna(c) and pd.Timestamp(c) > pd.Timestamp(d) else "Closed" if pd.notna(c) else ("OVERDUE" if pd.Timestamp(d) < t else "Open")
                   for c, d in zip(a["closed"], a["due"])]
    return a


def build_pack(ctx):
    """ctx: dict of computed tables. Returns markdown with one section per clause 5.6.2 input."""
    s, trend, vig = ctx["capa_summary"], ctx["trend"], ctx["vigilance"]
    sig = trend[trend["signal"]]
    L = ["# Management Review Input Pack (ISO 13485:2016 clause 5.6.2)", "", "_GuideStar NG-200 (fictional device). Synthetic data._", ""]
    sec = {
        "Feedback": f"{int(s.loc['Complaint', 'total'])} complaints this year; signals: " + (", ".join(f"{r['category']} ({r['last_90d']} in 90 days, {r['rate_ratio']}x)" for _, r in sig.iterrows()) or "none"),
        "Complaint handling": f"{int(s.loc['Complaint', 'open'])} open, {int(s.loc['Complaint', 'overdue'])} overdue; median {s.loc['Complaint', 'median_days_to_close']:.0f} days to close.",
        "Reporting to regulatory authorities": f"{len(vig)} complaint(s) with reported patient injury need a documented reportability decision: " + ", ".join(vig["id"]) if len(vig) else "None.",
        "Audits": f"{len(ctx['audits'])} internal audits, {int(ctx['audits']['findings'].sum())} findings; clause groups not audited this year: " + (", ".join(ctx['coverage'].loc[~ctx['coverage']['audited_this_year'], 'clause_group']) or "none") + ".",
        "Monitoring and measurement of processes": f"Training compliance by department (lowest first): " + ", ".join(f"{k} {v:.0%}" for k, v in ctx["training"].head(3).items()) + f". Document register findings: {len(ctx['doc_findings'])}.",
        "Monitoring and measurement of product": f"{int(s.loc['NC', 'total'])} nonconformances ({int(s.loc['NC', 'open'])} open).",
        "Corrective action": f"{int(s.loc['CAPA', 'total'])} CAPAs, {int(s.loc['CAPA', 'open'])} open, {int(s.loc['CAPA', 'overdue'])} overdue.",
        "Preventive action": "Complaint trend signals above should be evaluated for preventive action.",
        "Follow-up actions from previous management reviews": "; ".join(f"{r['action_id']} {r['status']}" for _, r in ctx["mr_actions"].iterrows()) + ".",
        "Changes that could affect the QMS": f"{len(ctx['changes'])} design changes this period; {int((~ctx['changes']['complete']).sum())} records incomplete.",
        "Recommendations for improvement": "Close risk-file verification gaps; complete periodic reviews; add a pre-release DCN checklist.",
        "Applicable new or revised regulatory requirements": "Standards with edition gaps: " + (", ".join(f"{r['standard']} ({r['edition_in_use']} -> {r['current_edition']})" for _, r in ctx["standards"][ctx["standards"]["gap"]].iterrows()) or "none") + ". Licences due soon: " + (", ".join(ctx["licences"].loc[ctx["licences"]["status"].isin(["Due soon", "OVERDUE"]), "item"]) or "none") + ".",
    }
    for i, k in enumerate(MR_INPUTS, 1):
        L += [f"## {i}. {k}", sec[k], ""]
    return "\n".join(L)
