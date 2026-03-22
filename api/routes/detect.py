from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, List

router = APIRouter(prefix="/detect", tags=["Detection"])

class DetectPayload(BaseModel):
    event_features: Dict[str, Any]
    event_sequence: List[List[float]] = None  # Optional sequence for LSTM

@router.post("/")
async def detect_anomaly(payload: DetectPayload, models: dict = Depends(lambda: __import__('api.main').main.get_ml_models())):
    """
    Scores a single preprocessed feature vector through the ML ensemble.
    """
    scorer = models.get("scorer")
    classifier = models.get("classifier")
    
    if not scorer or not scorer.iso_forest:
        raise HTTPException(status_code=503, detail="ML Models are not fully loaded yet.")
        
    try:
        # Score the event
        scored_event = scorer.score_event(
            event_features=payload.event_features,
            event_sequence=payload.event_sequence
        )
        
        # Classify Alert vs Normal
        alert = classifier.classify(scored_event, raw_event=payload.event_features)
        
        return alert
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Detection failed: {str(e)}")
