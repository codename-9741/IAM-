import os
import json
import joblib
import pandas as pd
import numpy as np
from tensorflow.keras.models import load_model

from models.isolation_forest import NUMERIC_FEATURES

import yaml

def load_config(config_path="config.yaml"):
    try:
        with open(config_path, "r") as f:
            return yaml.safe_load(f)
    except:
        return {"anomaly_threshold": 0.65}

class EnsembleScorer:
    def __init__(self, models_dir="models", config_path="config.yaml"):
        self.models_dir = models_dir
        self.config = load_config(config_path)
        
        # Load Isolation Forest
        if_path = os.path.join(models_dir, "isolation_forest.pkl")
        self.iso_forest = joblib.load(if_path) if os.path.exists(if_path) else None
        
        # Load LSTM Autoencoder
        lstm_path = os.path.join(models_dir, "lstm_autoencoder.keras")
        self.lstm_model = load_model(lstm_path) if os.path.exists(lstm_path) else None
        
        # Load LSTM threshold for normalization
        thresh_path = os.path.join(models_dir, "lstm_threshold.json")
        if os.path.exists(thresh_path):
            with open(thresh_path, "r") as f:
                self.lstm_threshold = json.load(f).get("threshold", 1.0)
        else:
            self.lstm_threshold = 1.0
            
    def score_event(self, event_features: dict, event_sequence: list = None) -> dict:
        """
        Calculates ensemble confidence score.
        IF gets 40% weight, LSTM gets 60%.
        """
        if_score_norm = 0.0
        lstm_score_norm = 0.0
        
        # 1. Isolation Forest Score (normalized 0-1)
        if self.iso_forest:
            df = pd.DataFrame([event_features])
            X = df[NUMERIC_FEATURES].fillna(0).values
            
            # decision_function: < 0 is anomaly, > 0 is normal
            # Scikit-learn IF typically bounds between -0.5 and 0.5.
            # We want anomaly=1, normal=0
            raw_if = self.iso_forest.decision_function(X)[0]
            # normalized: map (-0.5 to 0) to (1 to 0.5), and (0 to 0.5) to (0.5 to 0)
            if_score_norm = max(0.0, min(1.0, 0.5 - raw_if))
            
        # 2. LSTM Autoencoder Score (normalized 0-1)
        if self.lstm_model and event_sequence and len(event_sequence) >= 10:
            seq = np.array([event_sequence[-10:]])
            pred = self.lstm_model.predict(seq, verbose=0)
            mse = np.mean(np.power(seq - pred, 2))
            
            # Normalize bounded by 1.5x the threshold
            lstm_score_norm = min(1.0, mse / (self.lstm_threshold * 1.5))
            
        # 3. Ensemble
        confidence = (0.4 * if_score_norm) + (0.6 * lstm_score_norm)
        
        return {
            "entity_id": event_features.get('entity_id', 'unknown'),
            "timestamp": event_features.get('window_start', 'unknown'),
            "confidence_score": round(float(confidence), 3),
            "if_score": round(float(if_score_norm), 3),
            "lstm_score": round(float(lstm_score_norm), 3)
        }

if __name__ == "__main__":
    scorer = EnsembleScorer()
    print("EnsembleScorer initialized.")
