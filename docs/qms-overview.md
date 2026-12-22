# QMS overview for the fictional GuideStar NG-200

**Device (fictional):** an image-guided biopsy needle guide. A software planning workstation drives a motorised arm that holds the needle guide. India: Class C under IMDR 2017. EU: Class IIb under MDR 2017/745. US: cleared via 510(k). These classifications are assumptions for the exercise.

## ISO 13485:2016 clause map to procedures
| Clause | Requirement | Procedure |
|---|---|---|
| 4.2.4 / 4.2.5 | Control of documents / records | SOP-QA-002, SOP-QA-003 |
| 5.6 | Management review | SOP-QA-004 |
| 6.2 | Competence, training, awareness | SOP-HR-001 |
| 7.1 | Planning of product realisation, risk management | SOP-RA-001 (ISO 14971) |
| 7.3 | Design and development (incl. 7.3.9 changes, 7.3.10 DHF) | SOP-RD-001, SOP-RD-002, SOP-RD-003 (IEC 62304) |
| 7.4 | Purchasing | SOP-PU-001 |
| 7.5 | Production, traceability, servicing | SOP-MF-001, SOP-MF-002, SOP-SV-001 |
| 7.6 | Monitoring and measuring equipment | SOP-QA-006 |
| 8.2.1 / 8.2.2 / 8.2.3 | Feedback, complaints, reporting to authorities | SOP-QA-007, SOP-RA-002, SOP-RA-003 |
| 8.2.4 | Internal audit | SOP-QA-008 |
| 8.3 | Nonconforming product | SOP-QA-009 |
| 8.4 | Analysis of data | SOP-QA-010 |
| 8.5.2 / 8.5.3 | Corrective / preventive action | SOP-QA-011 |

## Document change (DCN) checks the tool enforces
1. The document must exist in the controlled register.
2. `from_rev` must equal the current released revision. `to_rev` must be the next revision, with none skipped.
3. Author, reviewer and approver must all be recorded, and the author may not review or approve their own change.
4. A redline or change summary and the reason for change must be attached.
5. On release, the old revision becomes obsolete (only one released revision per document), and retraining is triggered if required.

## Design change (ECR/ECN) completeness
Each record must document:
- the reason, a description and the affected items;
- **risk impact** and whether the risk management file was updated;
- whether **V&V is needed**, and the evidence if it is;
- **regulatory impact**, e.g. a letter-to-file vs a new submission or notification;
- labelling and training impact;
- QA and RA approval.

It must be complete **before** implementation.

## Risk management (ISO 14971:2019)
- Hazard → hazardous situation → harm, with severity (S1-S5) × probability (P1-P5) evaluated against the plan's acceptability matrix.
- Every risk not in the acceptable region needs a risk control. Every control needs verification of implementation and effectiveness.
- Residual risks in the "reduce as far as possible" region need a documented justification; unacceptable residual risks need a benefit-risk analysis.
- Traceability: user need → design input → design output → verification, with risk controls linked both ways.

## Post-market surveillance and vigilance
- Complaints are trended by category. A category is flagged if its last-90-day rate is at least 2x the prior rate, with at least 3 complaints. A flag goes to CAPA evaluation.
- Any complaint with a reported patient injury gets a **documented reportability decision** (IMDR, EU MDR vigilance, FDA MDR) within the SOP timeline. The tool flags it; QA and RA decide.

## Management review inputs (clause 5.6.2)
The pack generator writes one section for each of the 12 required inputs:
1. feedback
2. complaint handling
3. reporting to regulatory authorities
4. audits
5. monitoring and measurement of processes
6. monitoring and measurement of product
7. corrective action
8. preventive action
9. follow-up from previous reviews
10. changes affecting the QMS
11. recommendations for improvement
12. new or revised regulatory requirements

## Glossary
- **DHF**, Design History File: the record of how the design was developed.
- **DMR**, Device Master Record: how to build the device.
- **DHR**, Device History Record: how each unit was built.
- **DCN**, Document Change Note.
- **ECR / ECN**, Engineering Change Request / Notice.
- **CAPA**, Corrective and Preventive Action.
- **NC**, nonconformity.
- **PMS**, post-market surveillance.
- **MR**, management review.
- **MoM**, minutes of meeting.
- **CER**, Clinical Evaluation Report.
- **IFU**, Instructions for Use.
