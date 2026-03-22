import os
import yaml
from feedback.analyst_verdict import get_fp_rate
import subprocess

def load_config(config_path="config.yaml"):
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    full_path = os.path.join(base_dir, config_path)
    try:
        with open(full_path, "r") as f:
            return yaml.safe_load(f)
    except:
        return {"retrain_fp_rate_trigger": 0.20}

def check_and_trigger():
    """
    Checks the current FP rate against the threshold.
    If exceeded, triggers the retrain pipeline via Airflow.
    """
    config = load_config()
    threshold = config.get("retrain_fp_rate_trigger", 0.20)
    current_fp_rate = get_fp_rate()
    
    print(f"Current FP Rate: {current_fp_rate:.2%} | Threshold: {threshold:.2%}")
    
    if current_fp_rate > threshold:
        print("Threshold exceeded. Triggering retraining pipeline...")
        # In a real environment, this would call Airflow REST API
        # E.g., requests.post("http://localhost:8080/api/v1/dags/retrain_pipeline/dagRuns", ...)
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        exporter_script = os.path.join(base_dir, "feedback", "dataset_exporter.py")
        subprocess.run(["python", exporter_script])
        print("Dataset export initiated.")
        return True
        
    return False

if __name__ == "__main__":
    check_and_trigger()
