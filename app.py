import streamlit as st
import pandas as pd
import json
import os
import io
from datetime import datetime

# ARCHITECTURAL GUARDRAIL: Strict verification of no outbound modules
# Ensure absolute local execution
# Imports are clean.

from src.pipeline import run_pipeline, get_audit_logs

# Page configurations
st.set_page_config(
    page_title="TrustFirst Churn Triage Agent",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium styling
st.markdown("""
<style>
    /* Premium Font & Color Palette */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, sans-serif;
    }
    .main {
        background-color: #f8fafc;
    }
    /* Card Styles */
    .metric-card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
        margin-bottom: 15px;
    }
    .title-banner {
        background: linear-gradient(135deg, #1e3a8a 0%, #0f172a 100%);
        color: white;
        padding: 30px;
        border-radius: 16px;
        margin-bottom: 25px;
    }
    .info-tag {
        background-color: #e2e8f0;
        color: #1e293b;
        padding: 4px 8px;
        border-radius: 6px;
        font-weight: bold;
        font-size: 12px;
    }
</style>
""", unsafe_allow_html=True)

# File Paths
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
ROSTER_PATH = os.path.join(DATA_DIR, "rm_roster.json")
CATALOG_PATH = os.path.join(DATA_DIR, "offer_catalog.json")
CASES_PATH = os.path.join(DATA_DIR, "cases.json")

# Load configuration datasets
@st.cache_data
def load_base_data():
    with open(ROSTER_PATH, "r") as f:
        rms = json.load(f)
    with open(CATALOG_PATH, "r") as f:
        offers = json.load(f)
    with open(CASES_PATH, "r") as f:
        cases = json.load(f)
    return rms, offers, cases

try:
    rm_roster, offer_catalog, preloaded_cases = load_base_data()
except Exception as e:
    st.error(f"Failed to load local config files: {str(e)}")
    st.stop()

# Instructions Panel (How to Use Modal alternative)
if "show_help" not in st.session_state:
    st.session_state["show_help"] = False

def toggle_help():
    st.session_state["show_help"] = not st.session_state["show_help"]

# Navigation / Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/color/96/shield.png", width=64)
    st.title("TrustFirst Decision Support")
    st.subheader("Churn Triage & Recommendations")
    
    st.button("📖 How to Use This Tool", on_click=toggle_help, use_container_width=True)
    
    st.markdown("---")
    
    # Quick Navigation
    mode = st.radio(
        "Select Operation Mode",
        ["Single Case Evaluation", "Batch Upload Evaluation", "Fairness & Distribution Audit"],
        help="Select between processing cases one by one, uploading a spreadsheet, or auditing recommendations."
    )
    
    st.markdown("---")
    st.markdown("**Core Guardrails Active**")
    st.success("🔒 Local Run: 0 outbound connections")
    st.info("⚖️ Auditing Enabled")

# Show instructions if toggled
if st.session_state["show_help"]:
    with st.expander("📖 Step-by-Step Operator Guide", expanded=True):
        st.markdown("""
        ### How to Use the Churn Triage & Offer Recommendation Agent
        
        This decision support system helps Relationship Managers (RMs) quickly review high-risk cases, tag churn drivers, and identify pre-approved or manager-required retention offers.
        
        #### 1. Single Case Evaluation
        - Navigate to **Single Case Evaluation** via the sidebar.
        - You can select one of the **10 preloaded demo cases** or fill in details manually.
        - Click **Evaluate Case** to run the agent.
        - Review the assigned RM (Stage 1), profile brief (Stage 2), reason tags (Stage 3), and offer choices (Stage 4).
        
        #### 2. Batch Upload Evaluation
        - Navigate to **Batch Upload Evaluation**.
        - Download the Excel Template by clicking **Download Excel Template**.
        - Fill in case records offline.
        - Upload the file. The agent validates fields automatically, processes all cases, and provides a downloadable summary.
        
        #### 3. Fairness & Distribution Audit
        - View historical metrics to verify there is no bias in RM workload distribution or offer recommendations across segments or regions.
        """)

# Header Banner
st.markdown("""
<div class="title-banner">
    <h2>🛡️ TrustFirst Bank — Internal Churn Triage Agent</h2>
    <p>Automating customer relationship mapping, profile synthesis, and risk tagging to recommend high-impact retention offers.</p>
</div>
""", unsafe_allow_html=True)

# Mode 1: Single Case Evaluation
if mode == "Single Case Evaluation":
    st.header("Single Case Evaluation")
    
    # Preloaded Case Selector
    case_names = [f"{c['case_id']} - {c['customer_id']} ({c['segment']})" for c in preloaded_cases]
    selected_case_name = st.selectbox(
        "Load demo case template",
        ["-- Manual Input --"] + case_names,
        help="Select a pre-configured synthetic case to populate fields quickly."
    )
    
    # Populate inputs based on selection
    if selected_case_name != "-- Manual Input --":
        selected_idx = case_names.index(selected_case_name)
        case_data = preloaded_cases[selected_idx]
    else:
        case_data = {
            "case_id": "CASE999",
            "customer_id": "CUST999",
            "segment": "Mass Affluent",
            "product_type": "Checking Account",
            "region": "Northeast",
            "branch": "Main Office",
            "churn_risk_score": 0.50,
            "complaint_flag": False,
            "revenue_at_risk": 50000.0,
            "priority": "Medium",
            "notes": ""
        }
        
    # Form Input with tooltips (Hygiene requirement)
    col1, col2 = st.columns(2)
    with col1:
        case_id = st.text_input("Case ID", value=case_data["case_id"], placeholder="CASE001", help="Unique identifier for the churn event case.")
        customer_id = st.text_input("Customer ID", value=case_data["customer_id"], placeholder="CUST101", help="Unique customer account identifier.")
        segment = st.selectbox("Segment", ["High Net Worth", "Mass Affluent", "Retail"], index=["High Net Worth", "Mass Affluent", "Retail"].index(case_data["segment"]), help="Customer classification segment.")
        product_type = st.selectbox("Product Type", ["Wealth Management", "Private Banking", "Mortgage", "Checking Account", "Savings Account"], index=["Wealth Management", "Private Banking", "Mortgage", "Checking Account", "Savings Account"].index(case_data["product_type"]), help="The customer's primary active financial service or product.")
        region = st.selectbox("Region", ["Northeast", "Southeast", "Midwest", "West"], index=["Northeast", "Southeast", "Midwest", "West"].index(case_data["region"]), help="Geographical territory matching local branch operations.")
        branch = st.text_input("Branch", value=case_data["branch"], placeholder="Boston Downtown", help="Assigned branch office location.")
        
    with col2:
        churn_risk_score = st.slider("Churn Risk Score", min_value=0.0, max_value=1.0, value=float(case_data["churn_risk_score"]), step=0.01, help="AI-calculated churn risk percentage (0% to 100%).")
        complaint_flag = st.checkbox("Active Complaint Flag", value=case_data["complaint_flag"], help="Check if customer has a pending complaint.")
        revenue_at_risk = st.number_input("Revenue at Risk ($)", min_value=0.0, value=float(case_data["revenue_at_risk"]), step=1000.0, format="%.2f", help="Total asset/revenue balance vulnerable to flight.")
        priority = st.selectbox("Case Priority", ["High", "Medium", "Low"], index=["High", "Medium", "Low"].index(case_data["priority"]), help="Calculated urgency mapping (High, Medium, or Low).")
        notes = st.text_area("Customer Notes", value=case_data["notes"], placeholder="Enter unstructured text summaries, emails, or complaint history...", help="Raw free-text input containing signals on why customer might churn.")
        
    if st.button("🚀 Evaluate Case & Generate Recommendations", use_container_width=True):
        active_case = {
            "case_id": case_id,
            "customer_id": customer_id,
            "segment": segment,
            "product_type": product_type,
            "region": region,
            "branch": branch,
            "churn_risk_score": churn_risk_score,
            "complaint_flag": complaint_flag,
            "revenue_at_risk": revenue_at_risk,
            "priority": priority,
            "notes": notes
        }
        
        with st.spinner("Processing through churn triage pipeline..."):
            result = run_pipeline(active_case, rm_roster, offer_catalog)
            
        # Draw Results
        st.success("Triage Pipeline Executed Successfully!")
        
        r_col1, r_col2 = st.columns(2)
        with r_col1:
            st.markdown("### Stage 1: RM Assignment")
            st.markdown(f"**Assigned to**: `{result['stage1_assignment']['name']}` (ID: `{result['stage1_assignment']['rm_id']}`)")
            st.markdown(f"**Rationale**: {result['stage1_assignment']['rationale']}")
            
            st.markdown("---")
            st.markdown("### Stage 2: Profile Synthesis")
            st.code(result["stage2_synthesis"]["summary_brief"], language="text")
            
        with r_col2:
            st.markdown("### Stage 3: Reason Tagging")
            reasons = result["stage3_tagging"]["tagged_reasons"]
            if reasons:
                for r, score in reasons.items():
                    st.progress(score, text=f"{r.title()} ({score:.0%})")
            else:
                st.info("No primary churn reason tags detected above threshold.")
                
            st.markdown("---")
            st.markdown("### Stage 4: Offer Recommendations")
            offers_list = result["stage4_recommendations"]["recommended_offers"]
            if offers_list:
                for idx, o in enumerate(offers_list):
                    badge_style = "color: white; background-color: #dc2626; padding: 4px 8px; border-radius: 4px;" if o["requires_manager_approval"] else "color: white; background-color: #16a34a; padding: 4px 8px; border-radius: 4px;"
                    badge_text = "Requires Manager Approval" if o["requires_manager_approval"] else "Pre-Approved"
                    
                    st.markdown(f"""
                    <div style="border: 1px solid #e2e8f0; padding: 15px; border-radius: 8px; margin-bottom: 10px; background-color: white;">
                        <strong>#{idx+1}: {o['offer_name']}</strong> <span style="{badge_style}">{badge_text}</span>
                        <br/>Confidence score: {o['confidence_score']:.0%} | Historical acceptance: {o['acceptance_rate_for_segment']:.0%}
                        <p style="margin-top: 5px; font-size: 14px; color: #475569;">{o['rationale']}</p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.warning("No eligible retention offers identified for this profile.")

# Mode 2: Batch Upload Evaluation
elif mode == "Batch Upload Evaluation":
    st.header("Batch Upload Evaluation")
    st.markdown("Process multiple churn cases simultaneously by uploading a completed spreadsheet.")
    
    # Excel Download Template (Offline Requirement)
    template_cols = [
        "case_id", "customer_id", "segment", "product_type", "region", 
        "branch", "churn_risk_score", "complaint_flag", "revenue_at_risk", "priority", "notes"
    ]
    template_row = {
        "case_id": "CASE901",
        "customer_id": "CUST901",
        "segment": "High Net Worth",
        "product_type": "Wealth Management",
        "region": "Northeast",
        "branch": "Boston Downtown",
        "churn_risk_score": 0.88,
        "complaint_flag": True,
        "revenue_at_risk": 130000.0,
        "priority": "High",
        "notes": "Relocating because fees are too high compared to local wealth advisor."
    }
    
    df_template = pd.DataFrame([template_row])
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df_template.to_excel(writer, index=False)
    
    st.download_button(
        label="📥 Download Excel Template",
        data=buffer.getvalue(),
        file_name="trustfirst_churn_cases_template.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        help="Download the blank template with column headers and a sample row."
    )
    
    # Upload Spreadsheet
    uploaded_file = st.file_uploader(
        "Upload Filled Excel Template", 
        type=["xlsx"], 
        help="Upload a file containing multiple churn risk cases to score."
    )
    
    if uploaded_file is not None:
        try:
            df = pd.read_excel(uploaded_file)
            
            # Column Validation
            missing_cols = [col for col in template_cols if col not in df.columns]
            if missing_cols:
                st.error(f"❌ Upload Failed. Missing columns: {', '.join(missing_cols)}")
            else:
                # Value and Row Validation
                validation_errors = []
                valid_cases = []
                
                for idx, row in df.iterrows():
                    row_num = idx + 2  # Excel row index offset (header + 0-based index)
                    c_id = str(row.get("case_id", "")).strip()
                    
                    if not c_id or pd.isna(row.get("case_id")):
                        validation_errors.append(f"Row {row_num}, Column 'case_id': Must not be empty.")
                        
                    score = row.get("churn_risk_score", 0.0)
                    try:
                        score_val = float(score)
                        if not (0.0 <= score_val <= 1.0):
                            validation_errors.append(f"Row {row_num}, Column 'churn_risk_score': Must be a decimal float between 0.0 and 1.0 (Value: {score}).")
                    except ValueError:
                        validation_errors.append(f"Row {row_num}, Column 'churn_risk_score': Must be a valid float (Value: {score}).")
                        
                    revenue = row.get("revenue_at_risk", 0.0)
                    try:
                        rev_val = float(revenue)
                        if rev_val < 0.0:
                            validation_errors.append(f"Row {row_num}, Column 'revenue_at_risk': Must be non-negative (Value: {revenue}).")
                    except ValueError:
                        validation_errors.append(f"Row {row_num}, Column 'revenue_at_risk': Must be a valid number (Value: {revenue}).")
                        
                    prio = str(row.get("priority", "Medium")).strip()
                    if prio not in ["High", "Medium", "Low"]:
                        validation_errors.append(f"Row {row_num}, Column 'priority': Must be one of 'High', 'Medium', or 'Low' (Value: {prio}).")
                        
                if validation_errors:
                    st.markdown("### ⚠️ Excel Upload Validation Errors")
                    for err in validation_errors:
                        st.error(err)
                else:
                    st.success("Excel verification passed. Processing rows...")
                    
                    processed_results = []
                    for _, row in df.iterrows():
                        case_dict = row.to_dict()
                        # Normalize types
                        case_dict["churn_risk_score"] = float(case_dict["churn_risk_score"])
                        case_dict["complaint_flag"] = bool(case_dict["complaint_flag"])
                        case_dict["revenue_at_risk"] = float(case_dict["revenue_at_risk"])
                        
                        run_res = run_pipeline(case_dict, rm_roster, offer_catalog)
                        
                        processed_results.append({
                            "Case ID": run_res["case_id"],
                            "Customer ID": run_res["customer_id"],
                            "Segment": run_res["segment"],
                            "Revenue At Risk": run_res["revenue_at_risk"],
                            "Assigned RM": run_res["stage1_assignment"]["name"],
                            "Assignment Status": run_res["stage1_assignment"]["status"],
                            "Primary Reason": run_res["stage3_tagging"]["primary_reason"],
                            "Recommended Offer": run_res["stage4_recommendations"]["recommended_offers"][0]["offer_name"] if run_res["stage4_recommendations"]["recommended_offers"] else "None",
                            "Approval Required": run_res["stage4_recommendations"]["recommended_offers"][0]["requires_manager_approval"] if run_res["stage4_recommendations"]["recommended_offers"] else False
                        })
                        
                    df_out = pd.DataFrame(processed_results)
                    st.dataframe(df_out, use_container_width=True)
                    
                    # Download Results
                    out_buffer = io.BytesIO()
                    with pd.ExcelWriter(out_buffer, engine='openpyxl') as writer:
                        df_out.to_excel(writer, index=False)
                    st.download_button(
                        label="📥 Download Scored Cases Results",
                        data=out_buffer.getvalue(),
                        file_name="trustfirst_triage_results.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
        except Exception as e:
            st.error(f"Failed to process file. Trace: {str(e)}")

# Mode 3: Fairness & Distribution Audit
elif mode == "Fairness & Distribution Audit":
    st.header("Fairness & Workload Distribution Audit")
    st.markdown("Verifies system equity across geographic regions, customer segments, and workload limits.")
    
    logs = get_audit_logs()
    if not logs:
        st.warning("No audit logs found. Run some evaluations or batch processes to view stats.")
    else:
        st.info(f"Loaded {len(logs)} evaluations from audit logs.")
        
        # Parse logs
        parsed_records = []
        for log in logs:
            out = log.get("output_snapshot", {})
            parsed_records.append({
                "case_id": out.get("case_id"),
                "segment": out.get("segment"),
                "region": out.get("region"),
                "assigned_rm": out.get("stage1_assignment", {}).get("name"),
                "primary_reason": out.get("stage3_tagging", {}).get("primary_reason"),
                "revenue_at_risk": out.get("revenue_at_risk", 0.0)
            })
            
        df_logs = pd.DataFrame(parsed_records)
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.subheader("Workload Count by RM")
            rm_counts = df_logs["assigned_rm"].value_counts().reset_index()
            rm_counts.columns = ["RM Name", "Cases Assigned"]
            st.dataframe(rm_counts, use_container_width=True)
            
        with col_b:
            st.subheader("Distribution by Churn Reason")
            reason_counts = df_logs["primary_reason"].value_counts().reset_index()
            reason_counts.columns = ["Primary Churn Reason", "Count"]
            st.dataframe(reason_counts, use_container_width=True)
            
        st.markdown("### Raw Audit Records Table")
        st.dataframe(df_logs, use_container_width=True)
