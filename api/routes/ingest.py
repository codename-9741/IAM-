from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Any
import uuid

from connectors.aws_cloudtrail import CloudTrailConnector

router = APIRouter(prefix="/ingest", tags=["Ingestion"])

class EventPayload(BaseModel):
    events: List[Dict[str, Any]]
    source: str = "custom"

def process_events_bg(events: List[Dict], source: str):
    """
    Background worker to push events through the pipeline.
    In a real system, this would push to Kafka/RabbitMQ or straight to log_pipeline.
    """
    print(f"Processing {len(events)} events from {source} in background.")
    # Here we could call ingestion.log_pipeline.send_to_elasticsearch(events)

@router.post("/", status_code=202)
async def ingest_events(payload: EventPayload, background_tasks: BackgroundTasks):
    """
    Accepts raw IAM events for asynchronous background processing.
    """
    if not payload.events:
        raise HTTPException(status_code=400, detail="Empty events list")
        
    ingestion_id = str(uuid.uuid4())
    background_tasks.add_task(process_events_bg, payload.events, payload.source)
    
    return {
        "message": "Accepted",
        "ingestion_id": ingestion_id,
        "event_count": len(payload.events)
    }

@router.post("/aws/sync", status_code=202)
async def sync_aws_cloudtrail(hours_back: int = 1, background_tasks: BackgroundTasks = None):
    """
    Triggers a pull of real AWS CloudTrail management events via boto3.
    Requires AWS credentials configured in the environment.
    """
    connector = CloudTrailConnector()
    if not connector.client:
        raise HTTPException(status_code=500, detail="AWS CloudTrail client could not be initialized. Check AWS credentials.")
        
    events = connector.fetch_recent_events(hours_back=hours_back)
    
    if not events:
        return {"message": "No new events found in the specified timeframe.", "event_count": 0}
        
    ingestion_id = str(uuid.uuid4())
    if background_tasks:
        background_tasks.add_task(process_events_bg, events, "aws_cloudtrail")
    else:
        process_events_bg(events, "aws_cloudtrail")
        
    return {
        "message": "AWS Sync Accepted",
        "ingestion_id": ingestion_id,
        "event_count": len(events)
    }
