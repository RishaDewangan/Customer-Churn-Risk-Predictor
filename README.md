# TrustFirst Bank: Churn Triage & Offer Recommendation Agent

This decision-support prototype is designed to remediate inefficiencies in TrustFirst Bank's churn management process, addressing gaps identified during a recent process-mining review of 250 churn cases and 19 activities.

---

## 🔍 Process-Mining Alignment

### Stage 1: Assign to Relationship Manager
* **Process-Mining Finding**: 9.2% of cases historically stalled at "Case Pending – Not Assigned", creating a severe funnel drop-off where high-risk customers received no contact for days.
* **Agent Solution**: A deterministic/probabilistic workload-balancing assignment logic that automatically matches cases by region and workload capacity. If no RM has headroom, the case is routed to `SUPERVISOR_QUEUE` immediately instead of hanging unassigned, resolving the assignment failure.

### Stage 2: Review Customer Profile
* **Process-Mining Finding**: RMs spent on average 45 minutes manually synthesizing information across core banking and CRM screens, causing delay in response. Furthermore, weak risk-score signals were frequently missed if there was no active complaint.
* **Agent Solution**: Automatically synthesizes CRM fields, products, risk scores, and flags into a standard 4-to-6 line executive brief designed to be scanned in 10 seconds. It flags silent churn risk anomalies (high risk with no complaint flag) so the RM is alerted.

### Stage 3: Record Customer Reason
* **Process-Mining Finding**: Unstructured call log notes and emails contained the richest churn predictors, but were rarely categorized systematically, skewing downstream offer appropriateness.
* **Agent Solution**: Uses a rules/keywords engine to classify unstructured notes into a structured multi-label taxonomy (`pricing`, `service delay`, `competitor offer`, `life event`) with custom confidence scoring.

### Stage 4: Recommend Offer
* **Process-Mining Finding**: "Offer Over-Allocation" and "Unauthorized Concessions" frequently breached compliance guidelines, causing delays while seeking manual overrides.
* **Agent Solution**: Ranks the top 1-3 retention offers matching the customer segment and churn reason. Hard limits are built-in: if the case's revenue at risk exceeds the offer's pre-approved threshold, it is automatically flagged as "Requires Manager Approval" before any action can proceed.

---

## 🔒 Security & Architecture Guardrails
- **100% Offline & Closed-Loop**: No external requests (no outbound HTTP, email/SMS clients, or notifications are imported or used in the codebase).
- **Audit Logging**: Every evaluation is persisted with case details and snapshots of all stage outputs in `data/audit_log.jsonl` for regulatory auditability and segment fairness checks.

---

## 🛠️ Run Instructions

1. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```

2. Start Streamlit App:
   ```bash
   streamlit run app.py
   ```
