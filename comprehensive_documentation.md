# AI-Based Detection of Identity Abuse in Cloud IAM Policies
## Comprehensive Project Documentation

---

### 1. Executive Summary
This document provides a comprehensive, end-to-end overview of the **Cloud IAM Threat Detection Project**. As organizations rapidly migrate to cloud platforms like AWS and Microsoft Azure, the traditional perimeter defense (firewalls) is no longer sufficient. Identity has become the new perimeter. This project implements a fully functioning Machine Learning pipeline, a streaming detection API, and a Security Operations Center (SOC) dashboard designed to identify sophisticated Cloud Identity and Access Management (IAM) anomalies in real-time.

---

### 2. Problem Statement
The central problem this project addresses is the inadequacy of traditional, rule-based security systems in detecting complex, modern cloud attacks. 

**The Challenge:**
In massive cloud environments (AWS, Azure), thousands of API calls and role assumptions happen every minute. Attackers exploit these features not by hacking servers, but by stealing identities or exploiting overly permissive roles. Traditional SIEM (Security Information and Event Management) tools rely on static rules (e.g., "Alert if a user fails login 5 times"). However, modern attackers evade these rules using techniques like **Role Chaining** (assuming multiple roles in rapid succession to hide their origin) or subtle **Privilege Escalation** (slowly attaching admin policies to a compromised account). 

Because these actions use legitimate administrative tools, they blend in with normal developer activity. A new, dynamic approach using AI is required to establish what "normal" behavior looks like for every single user and role, and flag the invisible anomalies.

---

### 3. Project Objectives
1.  **Develop an AI-Driven Detection Engine:** Move away from static rules and use Unsupervised/Semi-Supervised Machine Learning to detect behavioral anomalies in cloud logs.
2.  **Focus on Advanced MITRE ATT&CK Techniques:** Specifically target Valid Accounts (T1078), Privilege Escalation (T1548), and Lateral Movement (T1550).
3.  **Real-Time Processing:** Build a high-performance streaming API capable of processing continuous log streams from AWS CloudTrail and Azure AD.
4.  **Actionable Intelligence:** Provide security analysts with a clear, interactive dashboard that visualizes alerts, anomaly scores, and provides a mechanism for model retraining.

---

### 4. System Architecture
The project is built on a modular, microservices-oriented architecture to ensure scalability.

#### A. Data Ingestion Layer (`ingestion/` & `connectors/`)
*   **Purpose:** To collect raw telemetry data.
*   **Mechanism:** The system accepts incoming JSON logs representing cloud events via the FastAPI `ingest` endpoints. It has specific structures designed to consume AWS CloudTrail logs and Azure Active Directory (AD) sign-in/audit logs.

#### B. Feature Engineering (`features/`)
*   **Purpose:** To translate raw text logs into mathematical data the AI can understand.
*   **Mechanism:** It maintains "Entity Profiles" (baselines for specific users/roles). It calculates features such as:
    *   *Temporal Features:* Is this action happening at 3 AM on a Sunday?
    *   *Velocity:* How fast is this user assuming different roles?
    *   *Historical Frequency:* Has this user ever performed this specific API action before? (e.g., `AttachUserPolicy`).

#### C. The Machine Learning Engine (`models/`)
*   **Purpose:** To score the extracted features.
*   **Mechanism:** Instead of relying on one algorithm, the system uses an **Ensemble Scorer** combining two powerful models:
    1.  **Isolation Forest:** Excellent at finding outliers in high-dimensional tabular data. It isolates anomalies by randomly partitioning the dataset; since anomalies are rare and different, they are isolated much faster (fewer partitions) than normal data points.
    2.  **LSTM Autoencoder (Long Short-Term Memory):** A neural network designed for sequence data. It learns the normal *sequence* of user actions. If a user sequence deviates from the learned pattern (e.g., Login -> AssumeRole1 -> AssumeRole2 -> DeleteDB), the Autoencoder fails to reconstruct it accurately, resulting in a high error rate (the Anomaly Score).

#### D. The Detection API (`api/main.py`)
*   **Purpose:** The central nervous system.
*   **Mechanism:** Built with **FastAPI**, this high-speed server loads the pre-trained `isolation_forest.pkl` and `lstm_autoencoder.py` models into system memory space on startup. It exposes endpoints like `/detect`.

#### E. The SOC Dashboard (`dashboard/soc_dashboard.html`)
*   **Purpose:** The human interface.
*   **Mechanism:** A dynamic web interface served by the API. It polls the backend for new alerts and displays them in a prioritized list, showing the Analyst the user, the mapped MITRE technique, and the AI's confidence score.

#### F. Automated Retraining Pipeline (`airflow/`)
*   **Purpose:** Continuous improvement (MLOps).
*   **Mechanism:** Using Apache Airflow, the system monitors the False Positive rates generated by analyst feedback. If the models become too inaccurate, Airflow automatically triggers a retraining DAG (Directed Acyclic Graph) using the latest labeled data to update the `.pkl` models.

---

### 5. Data Simulation and Model Training
A major challenge in cybersecurity AI is the lack of public datasets containing actual enterprise cloud breaches. Therefore, this project implements a highly sophisticated **Simulation Engine**.

*   **Normal Data Generation (`data/labelled/generate_dataset.py`):** The engine simulates weeks of normal business activity. It programmatically generates realistic AWS and Azure logs representing normal logins, S3 bucket reads, and standard developer API calls.
*   **Attack Simulation (`simulation/`):** The system then injects highly specific, programmatic attacks into the dataset:
    *   *Role Chaining:* Simulating a compromised EC2 instance assuming an overly permissive role, then using that role to assume an Admin role in another account.
    *   *Privilege Escalation:* Simulating a developer attempting to manually attach the `AdministratorAccess` policy to their own IAM user.
*   **Training Phase:** The models are trained on this vast, structured dataset. The Isolation forest learns the dense clusters of "normal" baseline activity, allowing it to instantly recognize the sparse, injected attack data as outliers.

---

### 6. End-to-End Execution Flow
How does it all work together in practice?

1.  **Event Occurs:** A user in AWS assumes a new role and attempts to disable CloudTrail logging.
2.  **Log Transport:** The AWS CloudTrail log is immediately forwarded (via the connector) to the Detection API endpoint: `POST /ingest`.
3.  **Real-Time Processing:** The API passes the JSON log to `feature_engineering.py`, which normalizes the data and checks the user's historical profile.
4.  **Scoring:** The features are passed to the `EnsembleScorer` loaded in memory. The Isolation Forest and LSTM evaluate the input. Let's say it generates an anomaly score of **0.88** (88% anomalous).
5.  **Classification:** The `ThresholdClassifier` compares 0.88 against the `anomaly_threshold` (e.g., 0.65) defined in `config.yaml`. Because 0.88 > 0.65, the system flags it as an ATTACK!
6.  **Alerting & MITRE Mapping:** The `siem_forwarder.py` formats the alert, maps it to MITRE T1078 (Valid Accounts / Role Chaining), and pushes it to the database.
7.  **Dashboard Update:** The SOC Analyst looking at `http://localhost:8000/soc` instantly sees a CRITICAL red alert pop up, detailing the exact AWS Role ARN involved, allowing them to instantly revoke access.

---

### 7. Results and Outputs Achieved So Far
The project has successfully moved from conception to a fully operational prototype. The following outputs have been achieved and verified:

1.  **Working API Infrastructure:** The FastAPI backend is fully operational, featuring interactive Swagger UI documentation outlining all data schemas and routes. The API successfully loads the Machine Learning models into memory for low-latency inference.
2.  **Functional Machine Learning Models:** The Python codebase successfully implements the complex feature engineering required for cloud logs. The Isolation Forest model has been trained, evaluated, and saved (`isolation_forest.pkl`).
3.  **Interactive SOC Interface:** A beautiful, responsive frontend dashboard (`soc_dashboard.html`) is actively served by the backend, proving that the system can visualize the AI's findings in a human-readable format.
4.  **Complete Local Deployment Plan:** A `docker-compose` environment has been structured to allow 1-click deployment of the entire stack (including SIEM backends like Elasticsearch and orchestration bots like Airflow).

---

### 8. Conclusion and Future Scope
This project successfully demonstrates that Machine Learning can be practically applied to the complex, high-volume problem of Cloud Identity abuse. By learning normal behaviors rather than relying on static signatures, the system catches the "unknown unknowns."

**Future Enhancements:**
*   Connecting the `connectors/aws_cloudtrail.py` directly to an enterprise AWS account via Boto3 to stream live, rather than simulated, production data.
*   Implementing automated remediation actions (e.g., an AWS Lambda function that automatically revokes all sessions for a user if their anomaly score exceeds 0.95).
*   Adding more specialized Neural Networks to detect highly subtle data exfiltration techniques.
