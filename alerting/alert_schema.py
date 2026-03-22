from pydantic import BaseModel, ConfigDict
from typing import List

class AlertSchema(BaseModel):
    alert_id: str
    timestamp: str
    entity_id: str
    api_action: str
    confidence_score: float
    classification: str
    severity: str
    mitre_technique_id: str
    mitre_technique_name: str
    source_ip: str
    account_id: str
    region: str
    top_features: List[str]
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "alert_id": "uuid-1234",
                "timestamp": "2023-11-20T10:00:00Z",
                "entity_id": "arn:aws:iam::111122223333:role/ComputeRole",
                "api_action": "sts:AssumeRole",
                "confidence_score": 0.87,
                "classification": "ALERT",
                "severity": "HIGH",
                "mitre_technique_id": "T1078",
                "mitre_technique_name": "Valid Accounts",
                "source_ip": "192.168.1.100",
                "account_id": "111122223333",
                "region": "us-east-1",
                "top_features": ["role_assumption_depth", "privilege_action_score"]
            }
        }
    )

def validate_alert(data: dict) -> bool:
    try:
        AlertSchema(**data)
        return True
    except Exception as e:
        print(f"Alert validation failed: {e}")
        return False
