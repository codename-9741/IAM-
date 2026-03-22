# AI-Based Detection of Identity Abuse in Cloud IAM Policies

An end-to-end Machine Learning pipeline and streaming detection API for identifying Cloud IAM anomalies such as role chaining, privilege escalation, and lateral movement. It uses an Ensemble consisting of an Isolation Forest and an LSTM Autoencoder.

## Setup

1. Copy `.env.example` to `.env` and fill in credentials.
2. Ensure you have Python 3.11+ installed.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run dataset generation to bootstrap ML models:
   ```bash
   python data/labelled/generate_dataset.py
   python features/feature_engineering.py
   python features/normalization.py
   python features/entity_profiles.py
   python models/evaluate.py
   ```

## Usage

Start the Detection API:
```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000
```
Test sending an event to `/detect`.

## Deployment

Deploy the full stack locally via Docker Compose (includes Elasticsearch, Kibana, MLflow, Airflow, and the App):
```bash
cd docker
docker-compose up --build
```
Access Kibana at `http://localhost:5601`.

## Documentation
- **Architecture**: `implementation_plan.md`
- **Dashboards**: Available in `dashboard/`
- **Retraining**: Configured in `airflow/dags/retrain_pipeline.py`

## Features & MITRE ATT&CK Mapping
- T1078 Valid Accounts (Role Chaining)
- T1548 Privilege Escalation
- T1550 Use Alternate Authentication Material (Lateral Movement)
