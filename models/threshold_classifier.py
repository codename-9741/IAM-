import os
import uuid
import yaml

def load_config(config_path: str = "config.yaml") -> dict:
    """Load configuration from YAML file with fallback defaults."""
    try:
        with open(config_path, "r") as f:
            return yaml.safe_load(f)
    except (FileNotFoundError, yaml.YAMLError):
        return {"anomaly_threshold": 0.65, "mitre_technique_map": {}}

class ThresholdClassifier:
    """Classifies scored events into ALERT or NORMAL based on a confidence threshold."""

    def __init__(self, config_path: str = "config.yaml") -> None:
        self.config = load_config(config_path)
        self.threshold: float = self.config.get("anomaly_threshold", 0.65)
        
    def classify(self, scored_event: dict, raw_event: dict) -> dict:
        """
        Classifies the scored event into ALERT or NORMAL.

        Args:
            scored_event: Dict containing 'confidence_score', 'entity_id', 'timestamp'.
            raw_event: Original event dict with 'api_action', 'source_ip', etc.

        Returns:
            Alert dict with classification, severity, and MITRE mapping.
        """
        confidence: float = scored_event.get("confidence_score", 0.0)
        
        classification = "ALERT" if confidence >= self.threshold else "NORMAL"
        
        severity = "LOW"
        if confidence >= 0.85:
            severity = "HIGH"
        elif confidence >= 0.70:
            severity = "MEDIUM"
            
        alert = {
            "alert_id": str(uuid.uuid4()),
            "timestamp": scored_event.get("timestamp", raw_event.get("timestamp")),
            "entity_id": scored_event.get("entity_id", ""),
            "api_action": raw_event.get("api_action", ""),
            "confidence_score": confidence,
            "classification": classification,
            "severity": severity,
            "mitre_technique_id": raw_event.get("technique", "None"),
            "mitre_technique_name": "Mapped Technique",
            "source_ip": raw_event.get("source_ip", ""),
            "account_id": raw_event.get("account_id", ""),
            "region": raw_event.get("region", ""),
            "top_features": ["role_assumption_depth", "privilege_action_score"]
        }
        
        return alert

if __name__ == "__main__":
    classifier = ThresholdClassifier()
    print(f"Classifier loaded with threshold: {classifier.threshold}")
