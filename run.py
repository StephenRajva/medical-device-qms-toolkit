"""Run every QMS check and write the reports: findings register, MR input pack, Excel workbook, HTML dashboard."""
import html
import json
from pathlib import Path

import pandas as pd

from src.qms import capa, change_control, doc_control, management_review as mr, regulatory, risk, synthetic as S

OUT = Path("reports"); OUT.mkdir(exist_ok=True)
DATA = Path("data"); DATA.mkdir(exist_ok=True)


def build():
    docs, dcns, chg, rk, req = S.documents(), S.dcns(), S.change_records(), S.risks(), S.requirements()
    ev, lic, std, aud, act = S.quality_events(), S.licences(), S.standards(), S.audits(), S.mr_actions()
    tm = S.training_matrix(docs)
    for n, df in dict(document_register=docs, dcn_queue=dcns, change_records=chg, risk_analysis=rk, traceability=req, quality_events=ev,
                      licences=lic, standards=std, internal_audits=aud, mr_actions=act, training_matrix=tm).items():
        df.to_csv(DATA / f"{n}.csv", index=False)

    ctx = {}
    ctx["doc_findings"] = doc_control.register_findings(docs, S.TODAY)
    ctx["dcn"] = doc_control.dcn_report(dcns, docs)
    ctx["training_gaps"] = doc_control.training_gaps(tm)
    ctx["training"] = doc_control.training_compliance(tm)
    ctx["changes"] = change_control.change_report(chg)
    ctx["risk"] = risk.evaluate(rk)
    ctx["risk_findings"] = risk.risk_findings(ctx["risk"])
    ctx["trace"], ctx["trace_gaps"] = risk.traceability(req, rk)
    e = capa.ageing(ev, S.TODAY)
    ctx["events"] = e
    ctx["capa_summary"] = capa.summary(e)
    ctx["trend"] = capa.complaint_trend(e, S.TODAY)
    ctx["vigilance"] = capa.vigilance_triage(e)
    ctx["licences"] = regulatory.licence_status(lic, S.TODAY)
    ctx["standards"] = regulatory.standards_gaps(std)
    ctx["audits"] = aud
    ctx["coverage"] = mr.audit_coverage(aud)
    ctx["mr_actions"] = mr.action_status(act, S.TODAY)
    return ctx


def findings_register(ctx):
    f = []
    for _, r in ctx["doc_findings"].iterrows():
        f.append(("Document control", r["doc_id"], r["detail"], r["severity"]))
    for _, r in ctx["dcn"][~ctx["dcn"]["ready_for_release"]].iterrows():
        f.append(("DCN release", r["dcn_id"], r["issues"], "Major"))
    for _, r in ctx["changes"][~ctx["changes"]["complete"]].iterrows():
        f.append(("Design change", r["ecn_id"], r["gaps"], "Major"))
    for _, r in ctx["risk_findings"].iterrows():
        f.append(("Risk management", r["hazard_id"], r["detail"], r["severity"]))
    for _, r in ctx["trace_gaps"].iterrows():
        f.append(("Traceability", r["item"], r["gap"], "Minor"))
    for _, r in ctx["events"][ctx["events"]["overdue"]].iterrows():
        f.append(("CAPA/NC/Complaint", r["id"], f"{r['type']} '{r['category']}' open {r['age_days']} days, past target {r['target_close']}", "Minor"))
    for _, r in ctx["trend"][ctx["trend"]["signal"]].iterrows():
        f.append(("Post-market surveillance", r["category"], f"complaint signal: {r['last_90d']} in last 90 days ({r['rate_ratio']}x prior rate); evaluate for CAPA", "Major"))
    for _, r in ctx["vigilance"].iterrows():
        f.append(("Vigilance", r["id"], r["action"], "Major"))
    for _, r in ctx["licences"][ctx["licences"]["status"].isin(["OVERDUE", "Due soon"])].iterrows():
        f.append(("Regulatory", r["item"], f"{r['next_action']} by {r['next_due']} ({int(r['days_to_due'])} days)", "Major" if r["status"] == "OVERDUE" or r["days_to_due"] <= 30 else "Minor"))
    for _, r in ctx["standards"][ctx["standards"]["gap"]].iterrows():
        f.append(("Standards", r["standard"], r["action"], "Minor"))
    for _, r in ctx["coverage"][~ctx["coverage"]["audited_this_year"]].iterrows():
        f.append(("Internal audit", r["clause_group"], "clause group not covered by this year's audit programme", "Minor"))
    for _, r in ctx["mr_actions"][ctx["mr_actions"]["status"] == "OVERDUE"].iterrows():
        f.append(("Management review", r["action_id"], f"'{r['action']}' overdue since {r['due']}", "Minor"))
    n_gap = len(ctx["training_gaps"])
    if n_gap:
        f.append(("Training", "Training matrix", f"{n_gap} person-document trainings on an old revision", "Minor"))
    reg = pd.DataFrame(f, columns=["area", "item", "finding", "severity"])
    order = {"Major": 0, "Minor": 1, "Observation": 2}
    return reg.sort_values(["severity", "area"], key=lambda s: s.map(order) if s.name == "severity" else s).reset_index(drop=True)


def dashboard(ctx, reg, path):
    kpi = [("Open findings", len(reg)), ("Major", int((reg["severity"] == "Major").sum())),
           ("Open CAPAs", int(ctx["capa_summary"].loc["CAPA", "open"])), ("Overdue items", int(ctx["events"]["overdue"].sum())),
           ("DCNs ready", f"{int(ctx['dcn']['ready_for_release'].sum())}/{len(ctx['dcn'])}"),
           ("Complete ECNs", f"{int(ctx['changes']['complete'].sum())}/{len(ctx['changes'])}"),
           ("Training compliance", f"{round(100 * float(ctx['training'].mean()))}%")]
    rm = risk.matrix_counts(ctx["risk"])
    cells = ""
    for s in rm.index:
        cells += f"<tr><th>S{s}</th>" + "".join(
            f"<td class='{ 'u' if risk.region(s, p) == 'Unacceptable' else 'r' if risk.region(s, p) != 'Acceptable' else 'a'}'>{rm.loc[s, p] or ''}</td>" for p in rm.columns) + "</tr>"
    rows = "".join(f"<tr><td>{html.escape(r['area'])}</td><td>{html.escape(str(r['item']))}</td><td>{html.escape(r['finding'])}</td>"
                   f"<td class='sev {r['severity']}'>{r['severity']}</td></tr>" for _, r in reg.iterrows())
    lic = "".join(f"<tr><td>{html.escape(r['market'])}</td><td>{html.escape(r['item'])}</td><td>{r['next_due'] if isinstance(r['next_due'], str) else '-'}</td><td class='st {r['status'].replace(' ', '')}'>{r['status']}</td></tr>"
                  for _, r in ctx["licences"].iterrows())
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>QMS Dashboard - GuideStar NG-200 (fictional)</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>
body{{font-family:system-ui,Segoe UI,Arial,sans-serif;margin:0;background:#f5f6f8;color:#1b2230}}header{{background:#123047;color:#fff;padding:14px 22px}}
h1{{font-size:19px;margin:0}}h2{{font-size:15px;margin:18px 0 8px}}main{{padding:0 22px 24px}}.k{{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}}
.k div{{background:#fff;border-radius:8px;padding:10px 14px;box-shadow:0 1px 2px #0001}}.k b{{display:block;font-size:20px}}
table{{border-collapse:collapse;background:#fff;font-size:13px;width:100%}}td,th{{border:1px solid #e1e4ea;padding:5px 7px;text-align:left;vertical-align:top}}
.grid{{display:grid;grid-template-columns:300px 1fr;gap:18px}}.rm td{{width:40px;height:30px;text-align:center;font-weight:600}}
.u{{background:#f3b8b8}}.r{{background:#f7e2a6}}.a{{background:#c8ead2}}.Major{{color:#b42318;font-weight:600}}.Minor{{color:#9a6700}}
.OVERDUE{{color:#b42318;font-weight:600}}.Duesoon{{color:#9a6700;font-weight:600}}input{{padding:6px;margin-bottom:8px;width:260px}}
</style></head><body><header><h1>QMS Dashboard: GuideStar NG-200 (fictional device, synthetic data)</h1></header><main>
<div class="k">{''.join(f'<div>{k}<b>{v}</b></div>' for k, v in kpi)}</div>
<div class="grid"><div><h2>Initial risk matrix (count of hazards)</h2><table class="rm"><tr><th></th>{''.join(f'<th>P{p}</th>' for p in rm.columns)}</tr>{cells}</table>
<h2>Licences and registrations</h2><table><tr><th>Market</th><th>Item</th><th>Next due</th><th>Status</th></tr>{lic}</table></div>
<div><h2>Findings register</h2><input id="f" placeholder="Filter findings..."><table id="t"><tr><th>Area</th><th>Item</th><th>Finding</th><th>Severity</th></tr>{rows}</table></div></div>
</main><script>document.getElementById('f').addEventListener('input',e=>{{const q=e.target.value.toLowerCase();
document.querySelectorAll('#t tr').forEach((r,i)=>{{if(i)r.style.display=r.textContent.toLowerCase().includes(q)?'':'none'}})}})</script></body></html>"""
    Path(path).write_text(page, encoding="utf-8")


def main():
    ctx = build()
    reg = findings_register(ctx)
    reg.to_csv(OUT / "findings_register.csv", index=False)
    (OUT / "management_review_input_pack.md").write_text(mr.build_pack(ctx), encoding="utf-8")
    dashboard(ctx, reg, OUT / "qms_dashboard.html")
    with pd.ExcelWriter(OUT / "qms_workbook.xlsx") as xw:
        reg.to_excel(xw, sheet_name="Findings", index=False)
        ctx["dcn"].to_excel(xw, sheet_name="DCN release check", index=False)
        ctx["changes"].to_excel(xw, sheet_name="ECN completeness", index=False)
        ctx["risk"].to_excel(xw, sheet_name="Risk analysis", index=False)
        ctx["trace"].to_excel(xw, sheet_name="Traceability", index=False)
        ctx["events"].to_excel(xw, sheet_name="CAPA-NC-Complaints", index=False)
        ctx["trend"].to_excel(xw, sheet_name="Complaint trend", index=False)
        ctx["licences"].to_excel(xw, sheet_name="Licence tracker", index=False)
        ctx["standards"].to_excel(xw, sheet_name="Standards register", index=False)
        ctx["training_gaps"].to_excel(xw, sheet_name="Training gaps", index=False)
        ctx["coverage"].to_excel(xw, sheet_name="Audit coverage", index=False)
        ctx["mr_actions"].to_excel(xw, sheet_name="MR actions", index=False)
    m = {"findings": len(reg), "by_severity": reg["severity"].value_counts().to_dict(), "by_area": reg["area"].value_counts().to_dict(),
         "dcn_ready": f"{int(ctx['dcn']['ready_for_release'].sum())}/{len(ctx['dcn'])}", "ecn_complete": f"{int(ctx['changes']['complete'].sum())}/{len(ctx['changes'])}",
         "complaint_signals": ctx["trend"].loc[ctx["trend"]["signal"], "category"].tolist(),
         "training_compliance": round(float(ctx["training"].mean()), 3), "capa_summary": json.loads(ctx["capa_summary"].to_json(orient="index"))}
    (OUT / "metrics.json").write_text(json.dumps(m, indent=2))
    print(json.dumps(m, indent=2))
    return ctx, reg


if __name__ == "__main__":
    main()
