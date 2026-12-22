import pandas as pd
import pytest

import run
from src.qms import capa, change_control, doc_control, management_review as mr, regulatory, risk, synthetic as S


@pytest.fixture(scope="module")
def ctx():
    return run.build()


def test_duplicate_released_revision_found():
    f = doc_control.register_findings(S.documents(), S.TODAY)
    assert ((f["doc_id"] == "SOP-QA-002") & (f["check"] == "multiple_released_revisions")).any()


def test_planted_overdue_reviews_found():
    f = doc_control.register_findings(S.documents(), S.TODAY)
    overdue = set(f.loc[f["check"] == "periodic_review_overdue", "doc_id"])
    assert {"SOP-QA-005", "SOP-SV-001", "DHF-010"} <= overdue


def test_dcn_checks(ctx):
    d = ctx["dcn"].set_index("dcn_id")
    assert d.loc["DCN-2026-044", "ready_for_release"]
    assert "independent review" in d.loc["DCN-2026-041", "issues"]
    assert "skipped" in d.loc["DCN-2026-042", "issues"]
    assert "redline" in d.loc["DCN-2026-043", "issues"]
    assert "not in the controlled register" in d.loc["DCN-2026-045", "issues"]


def test_ecn_completeness(ctx):
    c = ctx["changes"].set_index("ecn_id")
    assert c.loc["ECN-2026-017", "complete"] and c.loc["ECN-2026-020", "complete"]
    assert "missing approval: RA" in c.loc["ECN-2026-018", "gaps"]
    assert "implemented before the record was complete" in c.loc["ECN-2026-019", "gaps"]


def test_ecn_checker_unit():
    ok = dict(reason="r", description="d", affected_items="IFU", risk_impact="x", regulatory_impact="y", approvals="QA; RA",
              rmf_updated=True, vv_required=False, labeling_impact=True, training_impact=False, vv_evidence="", implementation_date="")
    assert change_control.check_change(ok) == []
    assert any("V&V" in g for g in change_control.check_change(dict(ok, vv_required=True)))


def test_risk_regions():
    assert risk.region(5, 3) == "Unacceptable"
    assert risk.region(4, 3) == "Reduce as far as possible"
    assert risk.region(2, 2) == "Acceptable"


def test_risk_findings(ctx):
    f = ctx["risk_findings"]
    assert ((f["hazard_id"] == "H-09") & (f["check"] == "no_risk_control")).any()
    assert set(f.loc[f["check"] == "control_not_verified", "hazard_id"]) == {"H-07", "H-11"}


def test_traceability_gaps(ctx):
    g = ctx["trace_gaps"]
    assert "DI-05" in set(g["item"])
    assert {"RC-06", "RC-10", "RC-11"} <= set(g["item"])


def test_complaint_trend_detects_cracked_cover(ctx):
    t = ctx["trend"]
    assert bool(t.set_index("category").loc["Cracked cover", "signal"])


def test_vigilance_triage_only_injuries(ctx):
    v = ctx["vigilance"]
    e = ctx["events"].set_index("id")
    assert all(e.loc[i, "patient_injury_reported"] for i in v["id"])


def test_licence_and_standards(ctx):
    l = ctx["licences"].set_index("item")
    assert l.loc["Establishment registration and device listing", "status"] == "Due soon"
    s = ctx["standards"].set_index("standard")
    assert s.loc["ISO 14971", "gap"] and not s.loc["ISO 13485", "gap"]


def test_audit_coverage_ranges():
    cov = mr.audit_coverage(pd.DataFrame({"clauses": ["5.6", "6.2, 7.4", "8.2.1, 8.5"]})).set_index("clause_group")["audited_this_year"]
    assert cov["5.6"] and cov["6.1-6.4"] and cov["8.1-8.2"] and cov["8.5"]
    assert not cov["4.1"] and not cov["5.1-5.5"]


def test_mr_actions_status(ctx):
    a = ctx["mr_actions"].set_index("action_id")["status"]
    assert a["MR-2026-1-A3"] == "OVERDUE" and a["MR-2026-1-A2"] == "Closed late" and a["MR-2026-1-A1"] == "Closed"


def test_mr_pack_has_all_twelve_inputs(ctx):
    pack = mr.build_pack(ctx)
    for i, k in enumerate(mr.MR_INPUTS, 1):
        assert f"## {i}. {k}" in pack


def test_findings_register_sorted_major_first(ctx):
    reg = run.findings_register(ctx)
    sev = list(reg["severity"])
    assert sev.index("Minor") > max(i for i, s in enumerate(sev) if s == "Major")
