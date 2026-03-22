import os
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential, Model
from tensorflow.keras.layers import LSTM, Dense, TimeDistributed, RepeatVector, Input
import mlflow
import json

NUMERIC_FEATURES = [
    'api_call_count', 
    'unique_actions', 
    'source_ip_entropy', 
    'role_assumption_depth', 
    'privilege_action_score'
]

def create_sequences(df: pd.DataFrame, seq_length: int = 10) -> np.ndarray:
    """Creates sequences of length `seq_length` for the LSTM."""
    sequences = []
    
    for entity_id, group in df.groupby('entity_id'):
        data = group[NUMERIC_FEATURES].fillna(0).values
        if len(data) >= seq_length:
            for i in range(len(data) - seq_length + 1):
                sequences.append(data[i:i + seq_length])
                
    return np.array(sequences)

def train_lstm_autoencoder(df: pd.DataFrame, models_dir: str = "models", seq_length: int = 10):
    os.makedirs(models_dir, exist_ok=True)
    
    if 'label' in df.columns:
        train_df = df[df['label'] == 'normal']
    else:
        train_df = df
        
    X_train = create_sequences(train_df, seq_length)
    if len(X_train) == 0:
        print("Not enough data to create sequences of length", seq_length)
        return None
        
    n_features = X_train.shape[2]
    
    model = Sequential([
        Input(shape=(seq_length, n_features)),
        LSTM(64, activation='relu', return_sequences=True),
        LSTM(32, activation='relu', return_sequences=False),
        RepeatVector(seq_length),
        LSTM(32, activation='relu', return_sequences=True),
        LSTM(64, activation='relu', return_sequences=True),
        TimeDistributed(Dense(n_features))
    ])
    
    model.compile(optimizer='adam', loss='mse')
    
    print("Training LSTM Autoencoder...")
    history = model.fit(X_train, X_train, epochs=30, batch_size=32, validation_split=0.1, verbose=1)
    
    model_path = os.path.join(models_dir, "lstm_autoencoder.keras")
    model.save(model_path)
    print(f"LSTM Autoencoder saved to {model_path}")
    
    # Calculate threshold percentile
    train_pred = model.predict(X_train)
    train_mse = np.mean(np.power(X_train - train_pred, 2), axis=(1, 2))
    threshold = np.percentile(train_mse, 95)
    
    with open(os.path.join(models_dir, "lstm_threshold.json"), "w") as f:
        json.dump({"threshold": float(threshold)}, f)
        
    # Log to MLflow
    try:
        mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", "http://localhost:5000"))
        mlflow.set_experiment("iam_anomaly_detection")
        with mlflow.start_run(run_name="lstm_autoencoder_v1"):
            mlflow.log_params({"seq_length": seq_length, "epochs": 30, "batch_size": 32})
            mlflow.log_metrics({"final_loss": history.history['loss'][-1], "threshold": threshold})
            mlflow.keras.log_model(model, "lstm_autoencoder")
    except Exception as e:
        print(f"MLflow logging failed: {e}")
        
    return model

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    features_path = os.path.join(base_dir, "data", "processed", "features_normalized.csv")
    models_dir = os.path.join(base_dir, "models")
    
    if os.path.exists(features_path):
        df = pd.read_csv(features_path)
        train_lstm_autoencoder(df, models_dir)
