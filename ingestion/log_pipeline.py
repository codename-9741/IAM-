import os
from elasticsearch import Elasticsearch

def send_to_elasticsearch(events: list[dict], index_name: str = "iam-logs-raw"):
    """
    Routes logs to Elasticsearch directly as Python client simulation of Logstash.
    
    Args:
        events: List of event dicts.
        index_name: The destination Elasticsearch index.
    """
    host = os.environ.get("ELASTICSEARCH_HOST", "http://localhost:9200")
    user = os.environ.get("ELASTICSEARCH_USER", "elastic")
    password = os.environ.get("ELASTICSEARCH_PASSWORD", "changeme")
    
    try:
        es = Elasticsearch(host, basic_auth=(user, password))
        
        # We can use bulk API for larger payloads, but simple indexing for demo
        for idx, event in enumerate(events):
            es.index(index=index_name, document=event)
            
        print(f"Succeesfully routed {len(events)} events to Elasticsearch index '{index_name}'")
    except Exception as e:
        print(f"Failed to route events to Elasticsearch: {e}")

if __name__ == "__main__":
    print("Log pipeline module loaded.")
