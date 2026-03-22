from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
import json
import os
from datetime import datetime, timezone

router = APIRouter(prefix="/feedback", tags=["Feedback"])

class FeedbackPayload(BaseModel):
    alert_id: str
    verdict: str  # "TP" or "FP"
    analyst_id: str
    notes: str = ""

def trigger_retrain_check():
    """Trigger the check to see if FP rate exceeded threshold."""
    # This will be implemented fully in Phase 7 logic
    from feedback.retrain_trigger import check_and_trigger
    check_and_trigger()

@router.post("/")
async def submit_feedback(payload: FeedbackPayload, background_tasks: BackgroundTasks):
    """
    Accepts analyst True Positive (TP) or False Positive (FP) verdicts.
    """
    if payload.verdict not in ["TP", "FP"]:
        raise HTTPException(status_code=400, detail="Verdict must be 'TP' or 'FP'")
        
    feedback_entry = payload.model_dump()
    feedback_entry["timestamp"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    out_dir = os.path.join(base_dir, "feedback")
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, "verdicts.jsonl")
    
    with open(out_file, "a") as f:
        f.write(json.dumps(feedback_entry) + "\n")
        
    # Check if we need to retrain in the background
    # background_tasks.add_task(trigger_retrain_check)
    
    return {"message": "Feedback recorded successfully", "alert_id": payload.alert_id}
