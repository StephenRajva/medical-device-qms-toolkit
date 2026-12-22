"""Regulatory licence/registration tracker and standards gap assessment."""
import pandas as pd


def licence_status(lic, today, warn_days=120):
    l = lic.copy()
    t = pd.Timestamp(today)
    nd = pd.to_datetime(l["next_due"])
    l["days_to_due"] = (nd - t).dt.days
    l["status"] = ["No fixed date" if pd.isna(d) else "OVERDUE" if d < 0 else "Due soon" if d <= warn_days else "OK" for d in l["days_to_due"]]
    return l


def standards_gaps(std):
    s = std.copy()
    s["gap"] = s["edition_in_use"] != s["current_edition"]
    s["action"] = s.apply(lambda r: f"Gap assessment {r['edition_in_use']} -> {r['current_edition']}: list changed clauses, affected documents/tests, transition plan" if r["gap"] else "No action", axis=1)
    return s
