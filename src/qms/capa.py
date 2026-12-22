"""CAPA / NC / complaint tracking, ageing, post-market trend detection and vigilance triage flags."""
import pandas as pd


def ageing(events, today):
    e = events.copy()
    t = pd.Timestamp(today)
    e["is_open"] = e["closed"].isna()
    e["age_days"] = (t - pd.to_datetime(e["opened"])).dt.days
    e["overdue"] = e["is_open"] & (pd.to_datetime(e["target_close"]) < t)
    e["days_to_close"] = (pd.to_datetime(e["closed"]) - pd.to_datetime(e["opened"])).dt.days
    return e


def summary(e):
    g = e.groupby("type").agg(total=("id", "count"), open=("is_open", "sum"), overdue=("overdue", "sum"),
                              median_days_to_close=("days_to_close", "median"))
    return g.astype({"open": int, "overdue": int})


def complaint_trend(e, today, window_days=90, factor=2.0, min_count=3):
    """Flag a complaint category whose rate in the last 90 days is >= 2x its rate in the prior period (and at least 3 complaints)."""
    c = e[e["type"] == "Complaint"].copy()
    c["opened"] = pd.to_datetime(c["opened"])
    t = pd.Timestamp(today)
    recent = c[c["opened"] > t - pd.Timedelta(days=window_days)]
    prior = c[c["opened"] <= t - pd.Timedelta(days=window_days)]
    prior_days = max((t - pd.Timedelta(days=window_days) - prior["opened"].min()).days, 1) if len(prior) else 1
    rows = []
    for cat in sorted(c["category"].unique()):
        n_r = int((recent["category"] == cat).sum())
        n_p = int((prior["category"] == cat).sum())
        rate_r, rate_p = n_r / window_days, n_p / prior_days
        flag = n_r >= min_count and rate_r >= factor * max(rate_p, 1 / prior_days)
        rows.append({"category": cat, "last_90d": n_r, "prior": n_p, "rate_ratio": round(rate_r / max(rate_p, 1 / prior_days), 2), "signal": flag})
    return pd.DataFrame(rows).sort_values("rate_ratio", ascending=False)


def vigilance_triage(e):
    """Complaints that need a documented reportability decision (not an automatic report)."""
    c = e[(e["type"] == "Complaint") & (e["patient_injury_reported"])]
    return c.assign(action="Reportability assessment within the SOP-RA-002 timeline (IMDR / EU MDR vigilance / FDA MDR); QA + RA decision recorded")[
        ["id", "category", "opened", "action"]]
