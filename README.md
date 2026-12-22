# Medical Device QMS Toolkit (ISO 13485 / ISO 14971)

A working model of the routine **Quality Assurance and Regulatory Affairs (QARA)** checks for a medical device: document control, design change control, risk management, CAPA and complaints, regulatory licences, standards, internal audits, management review and training records.

> **Everything here is fictional.** The device ("GuideStar NG-200", an image-guided biopsy needle guide), the company, the people and all records are invented for learning. Licence numbers are masked. The standards editions in `standards()` are illustrative and must be confirmed against an official standards subscription before real use.

![Dashboard](docs/dashboard.png)

## What it checks
| Area | ISO 13485 clause | Checks |
|---|---|---|
| Document control | 4.2.4 | One released revision per document, periodic review due/overdue, **DCN release check**: revision sequence, independent review, approvals, redline, reason |
| Training | 6.2 | Who is trained on an old revision after a document change; compliance by department |
| Design change control | 7.3.9 | **ECR/ECN completeness**: risk impact and RMF update, V&V decision and evidence, regulatory impact, labelling, training, QA and RA approval, nothing implemented before the record is complete |
| Risk management | 7.1 / ISO 14971 | Risk matrix evaluation, missing controls, unverified controls, residual-risk justification, **traceability** from user need to design input, output, verification and risk control |
| CAPA / NC / complaints | 8.2.1, 8.3, 8.5 | Ageing, overdue items, **complaint trend signals** for post-market surveillance, **vigilance triage** (injury reports need a documented reportability decision) |
| Regulatory | - | Licence and registration tracker for IMDR 2017 (CDSCO), EU MDR (notified body), US FDA (510(k), annual registration), with due-soon warnings; standards register with gap assessment actions |
| Audits and management review | 8.2.4, 5.6 | Audit programme coverage of clauses 4-8, MR action status, and a **management review input pack** with all 12 clause 5.6.2 inputs |

## Outputs (`python run.py`)
- `reports/findings_register.csv`: every finding with area, item and severity (Major / Minor / Observation), sorted Major first.
- `reports/management_review_input_pack.md`: ready-to-discuss inputs for the MR meeting ([example](reports/management_review_input_pack.md)).
- `reports/qms_dashboard.html`: KPIs, the risk matrix, a licence tracker and a filterable findings register. Opens in any browser.
- `reports/qms_workbook.xlsx`: one sheet for each tracker (DCN check, ECN completeness, risk analysis, traceability, CAPA/NC/complaints, complaint trend, licences, standards, training gaps, audit coverage, MR actions).

## What it found in the sample QMS (planted on purpose)
- 52 findings: 16 Major, 36 Minor.
- **DCNs:** only 1 of 5 is ready to release. The others have self-approval, a skipped revision, a missing redline, or a document that isn't in the register.
- **Design changes:** 2 of 4 ECNs are complete. One is missing RA approval and V&V evidence. One was implemented before its risk and regulatory impact were recorded.
- **Risk file:** one hazard has no risk control, two controls are unverified, and three controls aren't traced to any design input.
- **Post-market surveillance:** complaint signals for "Cracked cover" and "Arm noise". Three injury-related complaints need reportability decisions.
- **Regulatory:** the US annual establishment registration is due within 9 days, and the EU certificates are due soon. ISO 14971 and IEC 60601-1 have edition gaps that need gap assessments.

## Run
```bash
pip install -r requirements.txt
python run.py
python -m pytest -q     # 15 tests
```

## Structure
```
src/qms/synthetic.py          fictional QMS records (documents, DCNs, ECNs, risks, requirements, events, licences, standards, audits, training)
src/qms/doc_control.py        register checks, DCN release check, training gaps
src/qms/change_control.py     ECR/ECN completeness
src/qms/risk.py               ISO 14971 evaluation, findings, traceability
src/qms/capa.py               ageing, complaint trend, vigilance triage
src/qms/regulatory.py         licence tracker, standards gaps
src/qms/management_review.py  audit coverage, MR actions, clause 5.6.2 input pack
docs/qms-overview.md          clause map, DCN and ECN rules, risk process, PMS, glossary
```

MIT License. Author: Stephen Raj V.A.
