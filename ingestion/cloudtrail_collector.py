import boto3
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict

def collect_cloudtrail_events(hours_back: int = 1) -> List[Dict]:
    """
    Pulls CloudTrail events using boto3 CloudTrail lookup_events().
    
    Args:
        hours_back: Number of hours back to collect events.
        
    Returns:
        List of parsed CloudTrail events as dictionaries.
    """
    client = boto3.client('cloudtrail')
    
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(hours=hours_back)
    
    events = []
    try:
        paginator = client.get_paginator('lookup_events')
        page_iterator = paginator.paginate(
            StartTime=start_time,
            EndTime=end_time
        )
        
        for page in page_iterator:
            for event in page['Events']:
                parsed = json.loads(event['CloudTrailEvent'])
                
                # Extract key fields
                clean_event = {
                    "timestamp": event.get('EventTime', end_time).isoformat() + "Z" if isinstance(event.get('EventTime'), datetime) else event.get('EventTime'),
                    "entity_id": event.get('Username', parsed.get('userIdentity', {}).get('arn', 'unknown')),
                    "api_action": f"{parsed.get('eventSource', '').split('.')[0]}:{event.get('EventName', '')}",
                    "source_ip": parsed.get('sourceIPAddress', ''),
                    "role_arn": parsed.get('userIdentity', {}).get('sessionContext', {}).get('sessionIssuer', {}).get('arn', ''),
                    "account_id": parsed.get('recipientAccountId', ''),
                    "region": parsed.get('awsRegion', '')
                }
                
                events.append(clean_event)
                
    except Exception as e:
        print(f"Error pulling CloudTrail events: {e}")
        
    return events

def save_events(events: List[Dict], output_dir: str = "data/raw"):
    """
    Saves raw JSON events to data/raw/cloudtrail_YYYYMMDD.json
    
    Args:
        events: List of event dicts to save.
        output_dir: Output directory path.
    """
    if not events:
        print("No events to save.")
        return
        
    date_str = datetime.utcnow().strftime("%Y%m%d")
    os.makedirs(output_dir, exist_ok=True)
    file_path = os.path.join(output_dir, f"cloudtrail_{date_str}.json")
    
    mode = 'a' if os.path.exists(file_path) else 'w'
    with open(file_path, mode) as f:
        for event in events:
            f.write(json.dumps(event) + "\n")
            
    print(f"Saved {len(events)} events to {file_path}")

if __name__ == "__main__":
    _events = collect_cloudtrail_events()
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    save_events(_events, os.path.join(base_dir, "data", "raw"))
