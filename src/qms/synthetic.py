"""Synthetic but realistic QMS records for a FICTIONAL device: "GuideStar NG-200", an image-guided biopsy needle guide
(software + electromechanical arm). Every record is invented. Some records contain deliberate gaps so the checks have
something to find (the README lists them)."""
import random
from datetime import date, timedelta

import pandas as pd

TODAY = date(2026, 12, 22)
DEPTS = ["QA/RA", "R&D Software", "R&D Mechanical", "V&V", "Manufacturing", "Service", "Purchasing", "HR"]
PEOPLE = {"QA/RA": ["Meera (QA Manager)", "Arjun (RA Lead)"], "R&D Software": ["Karthik", "Divya"], "R&D Mechanical": ["Suresh", "Nisha"],
          "V&V": ["Farhan", "Priya"], "Manufacturing": ["Ravi", "Lakshmi"], "Service": ["Joseph"], "Purchasing": ["Anand"], "HR": ["Kavya"]}

SOPS = [  # id, title, owner dept, ISO 13485 clause
    ("SOP-QA-001", "Quality Manual", "QA/RA", "4.2.2"), ("SOP-QA-002", "Control of Documents", "QA/RA", "4.2.4"),
    ("SOP-QA-003", "Control of Records", "QA/RA", "4.2.5"), ("SOP-QA-004", "Management Review", "QA/RA", "5.6"),
    ("SOP-HR-001", "Competence, Training and Awareness", "HR", "6.2"), ("SOP-QA-005", "Infrastructure and Work Environment", "Manufacturing", "6.3"),
    ("SOP-RD-001", "Design and Development Planning and Control", "R&D Software", "7.3"), ("SOP-RD-002", "Design Change Control (ECR/ECN)", "R&D Mechanical", "7.3.9"),
    ("SOP-RA-001", "Risk Management (ISO 14971)", "QA/RA", "7.1"), ("SOP-RD-003", "Software Development Life Cycle (IEC 62304)", "R&D Software", "7.3"),
    ("SOP-PU-001", "Purchasing and Supplier Control", "Purchasing", "7.4"), ("SOP-MF-001", "Production and Process Control", "Manufacturing", "7.5"),
    ("SOP-MF-002", "Identification and Traceability", "Manufacturing", "7.5.8"), ("SOP-SV-001", "Servicing", "Service", "7.5.4"),
    ("SOP-QA-006", "Control of Monitoring and Measuring Equipment", "Manufacturing", "7.6"), ("SOP-QA-007", "Feedback and Complaint Handling", "QA/RA", "8.2.1"),
    ("SOP-RA-002", "Reporting to Regulatory Authorities (Vigilance)", "QA/RA", "8.2.3"), ("SOP-QA-008", "Internal Audit", "QA/RA", "8.2.4"),
    ("SOP-QA-009", "Control of Nonconforming Product", "QA/RA", "8.3"), ("SOP-QA-010", "Analysis of Data", "QA/RA", "8.4"),
    ("SOP-QA-011", "Corrective and Preventive Action (CAPA)", "QA/RA", "8.5.2"), ("SOP-RA-003", "Post-Market Surveillance", "QA/RA", "8.2.1"),
]


def documents(seed=3):
    rng = random.Random(seed)
    rows = []
    for doc_id, title, dept, clause in SOPS:
        rev = rng.randint(1, 6)
        eff = TODAY - timedelta(days=rng.randint(30, 640))
        rows.append({"doc_id": doc_id, "title": title, "type": "SOP", "owner_dept": dept, "iso13485_clause": clause, "revision": f"{rev:02d}",
                     "status": "Released", "effective_date": eff.isoformat(), "review_period_months": 24, "location": f"svn://qms/sop/{doc_id}"})
    for i, (t, dept) in enumerate([("Software Requirements Specification", "R&D Software"), ("Design Input Requirements", "R&D Mechanical"),
                                   ("Risk Management Plan", "QA/RA"), ("Risk Management File", "QA/RA"), ("Usability Engineering File", "V&V"),
                                   ("Verification Protocol: Needle positioning accuracy", "V&V"), ("Verification Report: Electrical safety (IEC 60601-1)", "V&V"),
                                   ("Device Master Record index", "Manufacturing"), ("Instructions for Use", "QA/RA"), ("Clinical Evaluation Report", "QA/RA")], 1):
        rows.append({"doc_id": f"DHF-{i:03d}", "title": t, "type": "DHF", "owner_dept": dept, "iso13485_clause": "7.3.10",
                     "revision": f"{rng.randint(1, 4):02d}", "status": "Released", "effective_date": (TODAY - timedelta(days=rng.randint(20, 400))).isoformat(),
                     "review_period_months": 12 if t.startswith("Risk") or t.startswith("Clinical") else 24, "location": f"svn://qms/dhf/DHF-{i:03d}"})
    df = pd.DataFrame(rows)
    fixed_rev = {"SOP-QA-011": "03", "SOP-RD-002": "02", "DHF-009": "02", "SOP-MF-001": "05", "SOP-QA-002": "05"}
    for k, v in fixed_rev.items():
        df.loc[df["doc_id"] == k, "revision"] = v
    # planted gaps
    df.loc[df["doc_id"] == "SOP-QA-005", "effective_date"] = (TODAY - timedelta(days=800)).isoformat()   # overdue periodic review
    df.loc[df["doc_id"] == "SOP-SV-001", "effective_date"] = (TODAY - timedelta(days=760)).isoformat()   # overdue periodic review
    df.loc[df["doc_id"] == "DHF-010", "effective_date"] = (TODAY - timedelta(days=390)).isoformat()      # CER annual update overdue
    df = pd.concat([df, pd.DataFrame([{"doc_id": "SOP-QA-002", "title": "Control of Documents", "type": "SOP", "owner_dept": "QA/RA", "iso13485_clause": "4.2.4",
                                       "revision": "02", "status": "Released", "effective_date": "2023-05-10", "review_period_months": 24,
                                       "location": "svn://qms/sop/SOP-QA-002"}])], ignore_index=True)   # two released revisions of one document
    return df


def dcns():
    """Document Change Notes waiting for release."""
    return pd.DataFrame([
        {"dcn_id": "DCN-2026-041", "doc_id": "SOP-QA-011", "from_rev": "03", "to_rev": "04", "reason": "Add CAPA effectiveness-check timeline",
         "author": "Meera (QA Manager)", "reviewer": "Arjun (RA Lead)", "approver": "Meera (QA Manager)", "training_required": True, "redline_attached": True},
        {"dcn_id": "DCN-2026-042", "doc_id": "SOP-RD-002", "from_rev": "02", "to_rev": "04", "reason": "Add regulatory impact assessment to ECN form",
         "author": "Suresh", "reviewer": "Karthik", "approver": "Meera (QA Manager)", "training_required": True, "redline_attached": True},
        {"dcn_id": "DCN-2026-043", "doc_id": "DHF-009", "from_rev": "02", "to_rev": "03", "reason": "Update IFU warnings after risk review",
         "author": "Arjun (RA Lead)", "reviewer": "Farhan", "approver": "Meera (QA Manager)", "training_required": False, "redline_attached": False},
        {"dcn_id": "DCN-2026-044", "doc_id": "SOP-MF-001", "from_rev": "05", "to_rev": "06", "reason": "New torque check at final assembly",
         "author": "Ravi", "reviewer": "Lakshmi", "approver": "Meera (QA Manager)", "training_required": True, "redline_attached": True},
        {"dcn_id": "DCN-2026-045", "doc_id": "SOP-XX-999", "from_rev": "01", "to_rev": "02", "reason": "Typo fix",
         "author": "Divya", "reviewer": "", "approver": "Meera (QA Manager)", "training_required": False, "redline_attached": True},
    ])


def change_records():
    """ECR/ECN records. Required fields are checked in change_control.py."""
    base = {"reason": "", "description": "", "affected_items": "", "risk_impact": "", "rmf_updated": None, "vv_required": None, "vv_evidence": "",
            "regulatory_impact": "", "labeling_impact": None, "training_impact": None, "approvals": "", "implementation_date": ""}
    rec = [
        dict(base, ecn_id="ECN-2026-017", title="Replace arm encoder with higher-resolution part", reason="Supplier end-of-life notice",
             description="Change encoder P/N ENC-12 to ENC-16 on joint 2", affected_items="DMR-ARM-002; DHF-002; BOM-200", risk_impact="Positioning accuracy hazard H-03 re-assessed",
             rmf_updated=True, vv_required=True, vv_evidence="VR-2026-031 accuracy re-test PASS", regulatory_impact="Letter-to-file: no new risks, accuracy within spec",
             labeling_impact=False, training_impact=True, approvals="R&D; V&V; QA; RA", implementation_date="2026-11-04"),
        dict(base, ecn_id="ECN-2026-018", title="Software v2.3: new needle-path overlay colours", reason="Usability feedback from field",
             description="Change overlay colour scheme for colour-blind users", affected_items="SRS v2.3; DHF-005", risk_impact="Use-error hazard H-07 reviewed",
             rmf_updated=True, vv_required=True, vv_evidence="", regulatory_impact="Assess under EU MDR significant-change guidance",
             labeling_impact=True, training_impact=True, approvals="R&D; QA", implementation_date=""),
        dict(base, ecn_id="ECN-2026-019", title="Second source for power supply", reason="Supply risk",
             description="Add PSU-B as alternate", affected_items="BOM-200", risk_impact="", rmf_updated=None, vv_required=True,
             vv_evidence="VR-2026-035 IEC 60601-1 leakage test PASS", regulatory_impact="", labeling_impact=False, training_impact=False,
             approvals="R&D; V&V; QA; RA", implementation_date="2026-12-01"),
        dict(base, ecn_id="ECN-2026-020", title="IFU: add cleaning agent compatibility table", reason="Complaint trend C-2026-0xx (cracked cover)",
             description="Add list of compatible disinfectants", affected_items="DHF-009 IFU", risk_impact="Hazard H-11 (material degradation) control added",
             rmf_updated=True, vv_required=False, vv_evidence="", regulatory_impact="Labeling change: notify per registration conditions",
             labeling_impact=True, training_impact=True, approvals="QA; RA; Service", implementation_date="2026-12-15"),
    ]
    return pd.DataFrame(rec)


def risks():
    """ISO 14971 risk analysis rows. Severity/probability 1-5."""
    R = [
        ("H-01", "Mechanical energy", "Arm moves unexpectedly during procedure", "Laceration / needle misplacement", 4, 3, "Motor brake + motion only while footswitch held", "RC-01", "VR-2026-011", 4, 1),
        ("H-02", "Electrical energy", "Enclosure leakage current exceeds limit", "Electric shock", 5, 2, "Design per IEC 60601-1; insulation; leakage test", "RC-02", "VR-2026-035", 5, 1),
        ("H-03", "Information / accuracy", "Needle path offset from planned target", "Missed lesion / repeat biopsy / bleeding", 4, 3, "Calibration check at start-up; accuracy verification", "RC-03", "VR-2026-031", 4, 1),
        ("H-04", "Software", "Wrong patient images loaded", "Procedure on wrong target", 5, 2, "DICOM patient ID confirmation screen", "RC-04", "VR-2026-014", 5, 1),
        ("H-05", "Software", "Application freezes mid-procedure", "Delay, extended radiation exposure", 3, 3, "Watchdog + safe-stop; manual override", "RC-05", "VR-2026-018", 3, 2),
        ("H-06", "Biological", "Patient-contact accessory not biocompatible", "Irritation / sensitisation", 3, 2, "ISO 10993 evaluation of materials", "RC-06", "BER-2025-002", 3, 1),
        ("H-07", "Use error", "User misreads needle-path overlay", "Needle misplacement", 4, 3, "Colour-blind-safe palette; usability validation", "RC-07", "", 4, 2),
        ("H-08", "Cybersecurity", "Unauthorised access to workstation", "Altered plan / data breach", 4, 2, "Role-based login; disk encryption; patching process", "RC-08", "VR-2026-022", 4, 1),
        ("H-09", "Mechanical", "Needle holder releases under load", "Needle drop / injury", 4, 3, "", "", "", 4, 3),
        ("H-10", "Thermal", "Motor surface overheats", "Minor burn to operator", 2, 2, "Thermal cut-off", "RC-10", "VR-2026-027", 2, 1),
        ("H-11", "Chemical / material", "Cover cracks with incompatible disinfectant", "Ingress, infection risk", 3, 3, "IFU compatibility table", "RC-11", "", 3, 2),
    ]
    cols = ["hazard_id", "hazard", "hazardous_situation", "harm", "severity", "probability", "risk_control", "control_id", "verification_ref", "residual_severity", "residual_probability"]
    return pd.DataFrame(R, columns=cols)


def requirements():
    """Traceability: user need -> design input -> design output -> verification; risk control links."""
    return pd.DataFrame([
        ("UN-01", "Place needle at planned target accurately", "DI-01", "Positioning accuracy <= 2 mm", "SRS-4.1; DWG-ARM-002", "VR-2026-031", "RC-03"),
        ("UN-02", "Safe to use near patient", "DI-02", "Meets IEC 60601-1 leakage limits", "SCH-PSU-001", "VR-2026-035", "RC-02"),
        ("UN-03", "No unexpected motion", "DI-03", "Motion only with footswitch held; brake on release", "SRS-5.2; DWG-BRK-001", "VR-2026-011", "RC-01"),
        ("UN-04", "Correct patient data", "DI-04", "Patient ID confirmation before planning", "SRS-3.4", "VR-2026-014", "RC-04"),
        ("UN-05", "Readable guidance for all users", "DI-05", "Colour-blind-safe overlay", "SRS-6.1 v2.3", "", "RC-07"),
        ("UN-06", "Secure workstation", "DI-06", "Role-based access, encrypted storage", "SRS-8.1", "VR-2026-022", "RC-08"),
        ("UN-07", "Recover safely from software fault", "DI-07", "Watchdog safe-stop within 500 ms", "SRS-5.6", "VR-2026-018", "RC-05"),
    ], columns=["user_need_id", "user_need", "design_input_id", "design_input", "design_output", "verification_ref", "risk_control_id"])


def quality_events(seed=9):
    rng = random.Random(seed)
    rows = []
    kinds = [("Complaint", 26), ("NC", 18), ("CAPA", 10)]
    cats = {"Complaint": ["Cracked cover", "Calibration error message", "Software freeze", "Arm noise", "Needle holder slip", "Documentation unclear"],
            "NC": ["Supplier part out of tolerance", "Torque not recorded", "Label misprint", "Calibration overdue on fixture"],
            "CAPA": ["Cover cracking root cause", "Supplier tolerance drift", "Training gap at final assembly", "Software freeze field reports"]}
    n = 0
    for kind, count in kinds:
        for _ in range(count):
            n += 1
            opened = TODAY - timedelta(days=rng.randint(5, 330))
            cat = rng.choice(cats[kind])
            if kind == "Complaint" and opened > TODAY - timedelta(days=90) and rng.random() < 0.5:
                cat = "Cracked cover"                                   # rising trend in the last quarter
            target = opened + timedelta(days={"Complaint": 30, "NC": 30, "CAPA": 90}[kind])
            closed = None
            if rng.random() < 0.65:
                c = opened + timedelta(days=rng.randint(5, {"Complaint": 45, "NC": 40, "CAPA": 140}[kind]))
                closed = c.isoformat() if c <= TODAY else None
            injury = kind == "Complaint" and cat in ("Needle holder slip",) and rng.random() < 0.5
            rows.append({"id": f"{kind[:3].upper()}-2026-{n:03d}", "type": kind, "category": cat, "opened": opened.isoformat(),
                         "target_close": target.isoformat(), "closed": closed, "owner": rng.choice(["Meera (QA Manager)", "Farhan", "Ravi", "Joseph", "Anand"]),
                         "patient_injury_reported": injury, "product": "GuideStar NG-200"})
    return pd.DataFrame(rows)


def licences():
    return pd.DataFrame([
        {"market": "India", "authority": "CDSCO (Central Licensing Authority)", "regulation": "IMDR 2017", "item": "Manufacturing licence, Class C (Form MD-9)",
         "number": "MFG/MD/2023/000xxx", "issued": "2023-03-15", "valid_until": None, "next_action": "Retention fee due every 5 years from issue", "next_due": "2028-03-15"},
        {"market": "India", "authority": "CDSCO", "regulation": "IMDR 2017", "item": "Test licence for new accessory (Form MD-13)",
         "number": "TL/MD/2026/000xxx", "issued": "2026-02-01", "valid_until": "2029-01-31", "next_action": "Use before expiry", "next_due": "2029-01-31"},
        {"market": "EU", "authority": "Notified Body (fictional NB 9999)", "regulation": "EU MDR 2017/745", "item": "CE certificate, Class IIb",
         "number": "CE-NB9999-0457", "issued": "2022-03-20", "valid_until": "2027-03-19", "next_action": "Recertification audit and file submission", "next_due": "2027-03-19"},
        {"market": "EU", "authority": "Notified Body", "regulation": "EU MDR 2017/745", "item": "ISO 13485 certificate",
         "number": "QMS-NB9999-1121", "issued": "2024-06-01", "valid_until": "2027-05-31", "next_action": "Surveillance audit", "next_due": "2027-02-15"},
        {"market": "US", "authority": "FDA", "regulation": "21 CFR 807", "item": "Establishment registration and device listing",
         "number": "FEI 300xxxxxxx", "issued": "2025-10-15", "valid_until": "2026-12-31", "next_action": "Annual registration (Oct 1 - Dec 31)", "next_due": "2026-12-31"},
        {"market": "US", "authority": "FDA", "regulation": "21 CFR 807 Subpart E", "item": "510(k) clearance",
         "number": "K23xxxx", "issued": "2023-08-30", "valid_until": None, "next_action": "Assess each design change for new 510(k)", "next_due": None},
    ])


def standards():
    """Register of applicable standards. 'current_edition' is illustrative and must be confirmed against an official standards subscription."""
    return pd.DataFrame([
        ("ISO 13485", "Medical devices - Quality management systems", "2016", "2016", "QMS"),
        ("ISO 14971", "Application of risk management to medical devices", "2007", "2019", "Risk"),
        ("IEC 60601-1", "Medical electrical equipment - General safety and essential performance", "2005+A1:2012", "2005+A1:2012+A2:2020", "Safety"),
        ("IEC 62304", "Medical device software - Software life cycle processes", "2006+A1:2015", "2006+A1:2015", "Software"),
        ("IEC 62366-1", "Application of usability engineering to medical devices", "2015", "2015+A1:2020", "Usability"),
        ("ISO 10993-1", "Biological evaluation of medical devices - Part 1", "2018", "2018", "Biocompatibility"),
        ("ISO 15223-1", "Symbols to be used with information to be supplied by the manufacturer", "2021", "2021", "Labeling"),
    ], columns=["standard", "title", "edition_in_use", "current_edition", "area"])


def audits():
    return pd.DataFrame([
        ("IA-2026-01", "2026-02-10", "4.2, 5.6", "Document control, Management review", "Completed", 1),
        ("IA-2026-02", "2026-04-14", "6.2, 7.4", "Training, Purchasing", "Completed", 2),
        ("IA-2026-03", "2026-06-16", "7.3", "Design and development", "Completed", 1),
        ("IA-2026-04", "2026-09-08", "7.5, 7.6", "Production, Measuring equipment", "Completed", 0),
        ("IA-2026-05", "2026-11-24", "8.2.1, 8.5", "Feedback, CAPA", "Completed", 2),
    ], columns=["audit_id", "date", "clauses", "scope", "status", "findings"])


def training_matrix(docs):
    roles = {"QA/RA": ["SOP-QA-", "SOP-RA-"], "R&D Software": ["SOP-RD-", "SOP-RA-001"], "R&D Mechanical": ["SOP-RD-", "SOP-RA-001"],
             "V&V": ["SOP-RD-001", "SOP-RA-001", "SOP-QA-006"], "Manufacturing": ["SOP-MF-", "SOP-QA-009", "SOP-QA-006"],
             "Service": ["SOP-SV-", "SOP-QA-007"], "Purchasing": ["SOP-PU-"], "HR": ["SOP-HR-"]}
    rng = random.Random(4)
    released = docs[docs["type"] == "SOP"].drop_duplicates("doc_id", keep="first")
    rows = []
    for dept, prefixes in roles.items():
        for person in PEOPLE[dept]:
            for _, d in released.iterrows():
                if any(d["doc_id"].startswith(p) for p in prefixes) or d["doc_id"] in ("SOP-QA-001", "SOP-QA-002"):
                    trained_rev = d["revision"] if rng.random() < 0.88 else f"{max(int(d['revision']) - 1, 0):02d}"
                    rows.append({"person": person, "dept": dept, "doc_id": d["doc_id"], "current_rev": d["revision"], "trained_rev": trained_rev})
    return pd.DataFrame(rows)


def mr_actions():
    return pd.DataFrame([
        ("MR-2026-1-A1", "Reduce complaint closure time below 30 days", "Meera (QA Manager)", "2026-06-30", "2026-06-20"),
        ("MR-2026-1-A2", "Qualify second power-supply source", "Anand", "2026-09-30", "2026-12-01"),
        ("MR-2026-1-A3", "Update CER with 2025 PMS data", "Arjun (RA Lead)", "2026-10-31", None),
        ("MR-2026-1-A4", "Add cybersecurity section to risk file", "Karthik", "2026-08-31", "2026-08-25"),
    ], columns=["action_id", "action", "owner", "due", "closed"])
