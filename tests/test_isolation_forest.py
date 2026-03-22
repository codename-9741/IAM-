import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
from models.isolation_forest import train_isolation_forest, NUMERIC_FEATURES

def test_isolation_forest_train_and_predict(tmp_path):
    # Setup dummy data
    data = []
    for _ in range(50):
        data.append({
            'api_call_count': np.random.normal(5, 1),
            'unique_actions': np.random.randint(1, 3),
            'source_ip_entropy': 0.0,
            'role_assumption_depth': 0,
            'privilege_action_score': 0.0,
            'label': 'normal'
        })
    df = pd.DataFrame(data)
    
    # Train
    model_dir = str(tmp_path / "models")
    clf = train_isolation_forest(df, model_dir, contamination=0.1)
    
    assert os.path.exists(os.path.join(model_dir, "isolation_forest.pkl")), "Model should be saved"
    
    # Predict
    test_event = np.array([[50, 10, 2.0, 3, 5.0]]) # Anomalous event
    
    pred = clf.predict(test_event)
    assert pred[0] == -1, "Should flag extreme outliers as anomalies (-1)"
