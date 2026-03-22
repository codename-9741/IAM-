import os
import json
import time
import yaml
from datetime import datetime, timezone
from elasticsearch import Elasticsearch


def send_to_elasticsearch(alert: dict) -> bool:
    """Forwards an alert document to an Elasticsearch daily index with retry logic."""
    host = os.environ.get("ELASTICSEARCH_HOST", "http://localhost:9200")
    user = os.environ.get("ELASTICSEARCH_USER", "elastic")
    password = os.environ.get("ELASTICSEARCH_PASSWORD", "changeme")

    date_str = datetime.now(timezone.utc).strftime("%Y.%m.%d")
    index_name = f"alerts-iam-{date_str}"

    es = Elasticsearch(host, basic_auth=(user, password))

    for attempt in range(3):
        try:
            res = es.index(index=index_name, document=alert)
            print(f"Alert sent to ELK index {index_name}. Response: {res['result']}")
            return True
        except Exception as e:
            print(f"Elasticsearch push attempt {attempt + 1} failed: {e}")
            time.sleep(2 ** attempt)

    return False


def send_to_sentinel(alert: dict) -> bool:
    """Simulates forwarding an alert to Microsoft Sentinel via the HTTP Data Collector API."""
    workspace_id = os.environ.get("SENTINEL_WORKSPACE_ID")
    shared_key = os.environ.get("SENTINEL_SHARED_KEY")

    if not workspace_id or not shared_key:
        print("Sentinel credentials missing. Skipping.")
        return False

    # In a full implementation, this builds the Authorization signature
    # and POSTs to https://{workspace_id}.ods.opinsights.azure.com/api/logs
    print(f"Simulating sending alert {alert.get('alert_id', 'unknown')} to Microsoft Sentinel.")
    return True


def forward_alert(alert: dict) -> None:
    """
    Reads the SIEM backend from config.yaml and forwards the alert accordingly.

    Supported backends: 'elasticsearch', 'sentinel', 'both'.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    config_path = os.path.join(base_dir, "config.yaml")

    backend = "elasticsearch"
    try:
        with open(config_path, "r") as f:
            backend = yaml.safe_load(f).get("siem_backend", "elasticsearch")
    except (FileNotFoundError, yaml.YAMLError):
        pass

    if backend == "elasticsearch":
        send_to_elasticsearch(alert)
    elif backend == "sentinel":
        send_to_sentinel(alert)
    elif backend == "both":
        send_to_elasticsearch(alert)
        send_to_sentinel(alert)
    else:
        print(f"Unknown SIEM backend: {backend}")
