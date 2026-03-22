import os
import pandas as pd
from models.isolation_forest import train_isolation_forest, evaluate_model as evaluate_if
from models.lstm_autoencoder import train_lstm_autoencoder
import mlflow

def run_evaluation():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    features_path = os.path.join(base_dir, "data", "processed", "features_normalized.csv")
    models_dir = os.path.join(base_dir, "models")
    
    if not os.path.exists(features_path):
        print(f"{features_path} not found. Ensure features are extracted and normalized.")
        return
        
    df = pd.read_csv(features_path)
    print("Training Isolation Forest...")
    clf = train_isolation_forest(df, models_dir)
    evaluate_if(clf, df)
    
    print("\nTraining LSTM Autoencoder...")
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
    train_lstm_autoencoder(df, models_dir)
    print("Model Evaluation Complete.")
    
if __name__ == "__main__":
    run_evaluation()
