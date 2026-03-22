import os
import joblib
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score

NUMERIC_FEATURES = [
    'api_call_count', 
    'unique_actions', 
    'source_ip_entropy', 
    'role_assumption_depth', 
    'privilege_action_score'
]

def train_isolation_forest(
    df: pd.DataFrame, 
    models_dir: str = "models", 
    contamination: float = 0.15
) -> IsolationForest:
    """
    Trains and saves the Isolation Forest model using normal events only.

    Args:
        df: Feature DataFrame with optional 'label' column.
        models_dir: Directory to save the model pickle.
        contamination: Expected proportion of anomalies.

    Returns:
        The trained IsolationForest estimator.
    """
    os.makedirs(models_dir, exist_ok=True)
    
    if 'label' in df.columns:
        train_df = df[df['label'] == 'normal']
    else:
        train_df = df
        
    X_train = train_df[NUMERIC_FEATURES].fillna(0)
    
    clf = IsolationForest(n_estimators=200, contamination=contamination, random_state=42)
    clf.fit(X_train)
    
    model_path = os.path.join(models_dir, "isolation_forest.pkl")
    joblib.dump(clf, model_path)
    
    print(f"Isolation Forest model saved to {model_path}")
    return clf

def evaluate_model(clf: IsolationForest, df: pd.DataFrame) -> None:
    """
    Evaluates the Isolation Forest model and logs metrics to MLflow.

    Args:
        clf: Trained IsolationForest estimator.
        df: Feature DataFrame with a 'label' column.
    """
    if 'label' not in df.columns:
        return
        
    X = df[NUMERIC_FEATURES].fillna(0)
    y_true = (df['label'] == 'attack').astype(int)
    
    # IF returns -1 for anomaly, 1 for normal
    y_pred_if = clf.predict(X)
    y_pred = (y_pred_if == -1).astype(int)
    
    # Decision function: lower means more anomalous
    scores = -clf.decision_function(X)
    
    precision = precision_score(y_true, y_pred, zero_division=0)
    recall = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    auc = roc_auc_score(y_true, scores)
    
    print(f"Isolation Forest - Precision: {precision:.3f}, Recall: {recall:.3f}, F1: {f1:.3f}, AUC: {auc:.3f}")
    
    # Log to MLflow
    try:
        import mlflow
        import mlflow.sklearn

        mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", "http://localhost:5000"))
        mlflow.set_experiment("iam_anomaly_detection")
        with mlflow.start_run(run_name="isolation_forest_v1"):
            mlflow.log_params({"n_estimators": 200, "contamination": 0.15})
            mlflow.log_metrics({
                "precision": precision,
                "recall": recall,
                "f1": f1,
                "auc": auc
            })
            mlflow.sklearn.log_model(clf, "isolation_forest")
    except Exception as exc:
        print(f"MLflow logging skipped: {exc}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    features_path = os.path.join(base_dir, "data", "processed", "features_normalized.csv")
    models_dir_path = os.path.join(base_dir, "models")
    
    if os.path.exists(features_path):
        data = pd.read_csv(features_path)
        model = train_isolation_forest(data, models_dir_path)
        try:
            evaluate_model(model, data)
        except Exception as e:
            print(f"Could not connect to MLflow or evaluation failed: {e}")
