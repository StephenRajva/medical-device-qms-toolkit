"""Risk management (ISO 14971): risk evaluation against a matrix, control and verification checks, traceability."""
import pandas as pd

# Acceptability matrix from the (fictional) Risk Management Plan: severity x probability -> region
def region(sev, prob):
    s = sev * prob
    if sev >= 5 and prob >= 3 or s >= 15:
        return "Unacceptable"
    if s >= 8:
        return "Reduce as far as possible"
    return "Acceptable"


def evaluate(risks):
    r = risks.copy()
    r["initial_region"] = [region(s, p) for s, p in zip(r["severity"], r["probability"])]
    r["residual_region"] = [region(s, p) for s, p in zip(r["residual_severity"], r["residual_probability"])]
    return r


def risk_findings(r):
    f = []
    for _, x in r.iterrows():
        if x["initial_region"] != "Acceptable" and not str(x["risk_control"]).strip():
            f.append((x["hazard_id"], "no_risk_control", f"initial risk '{x['initial_region']}' has no risk control", "Major"))
        if str(x["control_id"]).strip() and not str(x["verification_ref"]).strip():
            f.append((x["hazard_id"], "control_not_verified", f"control {x['control_id']} has no verification of implementation/effectiveness", "Major"))
        if x["residual_region"] == "Unacceptable":
            f.append((x["hazard_id"], "residual_unacceptable", "residual risk unacceptable: further control or benefit-risk analysis required", "Major"))
        elif x["residual_region"] == "Reduce as far as possible":
            f.append((x["hazard_id"], "residual_needs_justification", "residual risk in reduce-as-far-as-possible region: document justification", "Minor"))
    return pd.DataFrame(f, columns=["hazard_id", "check", "detail", "severity"])


def matrix_counts(r, which="initial"):
    sev, prob = ("severity", "probability") if which == "initial" else ("residual_severity", "residual_probability")
    return r.pivot_table(index=sev, columns=prob, values="hazard_id", aggfunc="count", fill_value=0).reindex(index=range(5, 0, -1), columns=range(1, 6), fill_value=0)


def traceability(req, risks):
    t = req.copy()
    controls = set(risks["control_id"].dropna()) - {""}
    t["verified"] = t["verification_ref"].astype(str).str.strip() != ""
    t["risk_control_exists"] = t["risk_control_id"].isin(controls)
    gaps = []
    for _, x in t.iterrows():
        if not x["verified"]:
            gaps.append((x["design_input_id"], "design input has no verification"))
        if not x["risk_control_exists"]:
            gaps.append((x["design_input_id"], f"linked risk control {x['risk_control_id']} not in risk file"))
    linked = set(t["risk_control_id"])
    for c in sorted(controls - linked):
        gaps.append((c, "risk control not traced to any design input"))
    return t, pd.DataFrame(gaps, columns=["item", "gap"])
