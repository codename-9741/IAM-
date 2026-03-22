---
description: Automated loop to retrain the anomaly detection models based on analyst feedback
---
1. Export updated dataset via feedback/dataset_exporter.py
```bash
python feedback/dataset_exporter.py
```
2. Retrain isolation_forest.py and lstm_autoencoder.py
```bash
python models/isolation_forest.py
python models/lstm_autoencoder.py
```
3. Evaluate both models on test set
```bash
python models/evaluate.py  # or run evaluation block
```
4. Log results to MLflow
5. Promote new model if F1 improves by >= 2%
6. Notify me with a summary of changes
