import os
import json
from datetime import datetime, timedelta
from typing import List, Dict
from azure.identity import DefaultAzureCredential
from azure.monitor.query import LogsQueryClient

def collect_azure_ad_events(hours_back: int = 1) -> List[Dict]:
    """
    Queries Azure Monitor auditLogs/signInLogs via azure-monitor-query.
    
    Args:
        hours_back: Number of hours back to collect events.
        
    Returns:
        List of parsed Azure AD events as dictionaries.
    """
    workspace_id = os.environ.get("AZURE_WORKSPACE_ID")
    if not workspace_id:
        print("AZURE_WORKSPACE_ID environment variable not set. Skipping Azure AD collector.")
        return []

    try:
        credential = DefaultAzureCredential()
        client = LogsQueryClient(credential)
        
        query = '''
        SigninLogs
        | project TimeGenerated, UserPrincipalName, OperationName, IPAddress, LocationDetails, AppDisplayName, ResourceTenantId
        | limit 1000
        '''
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours_back)
        
        response = client.query_workspace(
            workspace_id=workspace_id,
            query=query,
            timespan=(start_time, end_time)
        )
        
        events = []
        if response.status == 'Success':
            for row in response.tables[0].rows:
                # Map AD fields to our common schema
                event = {
                    "timestamp": row[0].isoformat() + "Z" if isinstance(row[0], datetime) else str(row[0]),
                    "entity_id": row[1],
                    "api_action": f"azure_ad:{row[2]}",
                    "source_ip": row[3],
                    "role_arn": row[5] or "",  # Using AppDisplayName as pseudo role_arn
                    "account_id": row[6] or "",
                    "region": row[4].get('countryOrRegion', '') if isinstance(row[4], dict) else str(row[4])
                }
                events.append(event)
                
        return events
    except Exception as e:
        print(f"Error querying Azure AD logs: {e}")
        return []

def save_events(events: List[Dict], output_dir: str = "data/raw"):
    """
    Saves raw JSON events to data/raw/azure_ad_YYYYMMDD.json
    
    Args:
        events: List of event dicts to save.
        output_dir: Output directory path.
    """
    if not events:
        print("No Azure AD events to save.")
        return
        
    date_str = datetime.utcnow().strftime("%Y%m%d")
    os.makedirs(output_dir, exist_ok=True)
    file_path = os.path.join(output_dir, f"azure_ad_{date_str}.json")
    
    mode = 'a' if os.path.exists(file_path) else 'w'
    with open(file_path, mode) as f:
        for event in events:
            f.write(json.dumps(event) + "\n")
            
    print(f"Saved {len(events)} events to {file_path}")

if __name__ == "__main__":
    _events = collect_azure_ad_events()
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    save_events(_events, os.path.join(base_dir, "data", "raw"))
