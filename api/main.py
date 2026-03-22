from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.responses import RedirectResponse
from contextlib import asynccontextmanager
import uvicorn
import os

from models.ensemble_scorer import EnsembleScorer
from models.threshold_classifier import ThresholdClassifier

# Global model state
ml_models: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load ML models on startup and clean up on shutdown."""
    print("Loading ML Models for inference...")
    ml_models["scorer"] = EnsembleScorer()
    ml_models["classifier"] = ThresholdClassifier()
    yield
    ml_models.clear()


app = FastAPI(
    title="IAM Abuse Detection API",
    description="Detects anomalous IAM behaviors across AWS and Azure via Isolation Forest & LSTM",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Helper dependency to inject models into routes
def get_ml_models() -> dict:
    """Return the global ML models dictionary."""
    return ml_models


from api.routes import ingest, detect, feedback, dashboard_data  # noqa: E402

app.include_router(ingest.router)
app.include_router(detect.router)
app.include_router(feedback.router)
app.include_router(dashboard_data.router)


@app.get("/", include_in_schema=False)
async def root():
    """Redirect root traffic to the SOC dashboard."""
    return RedirectResponse(url="/soc")


@app.get("/health")
async def health_check():
    """Health endpoint returning model loading status."""
    scorer = ml_models.get("scorer")
    models_loaded = scorer is not None and scorer.iso_forest is not None
    return {
        "status": "ok",
        "models_loaded": models_loaded,
        "models_count": len(ml_models),
    }


@app.get("/soc", response_class=HTMLResponse)
async def soc_dashboard():
    """Serve the SOC Dashboard HTML page."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    html_path = os.path.join(base_dir, "dashboard", "soc_dashboard.html")
    with open(html_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


if __name__ == "__main__":
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)
