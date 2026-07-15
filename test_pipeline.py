import json
from src.stage1_assignment import assign_rm
from src.stage2_synthesis import synthesize_profile
from src.stage3_tagging import tag_churn_reasons
from src.stage4_offers import recommend_offers
from src.pipeline import run_pipeline

# Load synthetic RMs and Offers
with open("data/rm_roster.json", "r") as f:
    rms = json.load(f)
with open("data/offer_catalog.json", "r") as f:
    offers = json.load(f)
with open("data/cases.json", "r") as f:
    cases = json.load(f)

print("Starting pipeline test on first 3 cases...")
for case in cases[:3]:
    print(f"\n--- Running case: {case['case_id']} ---")
    result = run_pipeline(case, rms, offers)
    print(f"RM Assignment: {result['stage1_assignment']['name']} ({result['stage1_assignment']['status']})")
    print(f"Brief:\n{result['stage2_synthesis']['summary_brief']}")
    print(f"Reason tags: {result['stage3_tagging']['tagged_reasons']}")
    rec_offers = result['stage4_recommendations']['recommended_offers']
    print(f"Offers: {[o['offer_name'] + (' [Needs Approval]' if o['requires_manager_approval'] else '') for o in rec_offers]}")

print("\nPipeline tests complete.")
