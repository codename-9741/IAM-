"""
Dashboard Data API — serves processed statistics for the SOC dashboard.
"""
import os
import json
import pandas as pd
from fastapi import APIRouter
from collections import Counter

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _load_events():
    path = os.path.join(BASE_DIR, "data", "labelled", "iam_events_labelled.csv")
    if os.path.exists(path):
        return pd.read_csv(path)
    return pd.DataFrame()


def _load_features():
    path = os.path.join(BASE_DIR, "data", "processed", "features.csv")
    if os.path.exists(path):
        return pd.read_csv(path)
    return pd.DataFrame()


def _load_verdicts():
    path = os.path.join(BASE_DIR, "feedback", "verdicts.jsonl")
    if os.path.exists(path):
        entries = []
        with open(path, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
        return entries
    return []


@router.get("/stats")
async def get_dashboard_stats():
    """Returns all statistics needed for the SOC dashboard."""
    events = _load_events()
    features = _load_features()
    verdicts = _load_verdicts()

    total_events = len(events)
    normal_count = len(events[events["label"] == "normal"]) if "label" in events.columns else 0
    attack_count = len(events[events["label"] == "attack"]) if "label" in events.columns else 0

    # Technique breakdown
    technique_counts = {}
    if "technique" in events.columns:
        attacks = events[events["label"] == "attack"]
        technique_counts = dict(Counter(attacks["technique"].dropna().tolist()))

    # API action distribution
    action_counts = {}
    if "api_action" in events.columns:
        action_counts = dict(Counter(events["api_action"].tolist()))

    # Top risky entities from features
    top_entities = []
    if not features.empty and "privilege_action_score" in features.columns:
        attack_features = features[features["label"] == "attack"] if "label" in features.columns else features
        if not attack_features.empty:
            top_ent = attack_features.nlargest(10, "privilege_action_score")
            for _, row in top_ent.iterrows():
                entity_name = str(row.get("entity_id", "unknown"))
                short_name = entity_name.split("/")[-1] if "/" in entity_name else entity_name
                top_entities.append({
                    "entity_id": short_name,
                    "full_id": entity_name,
                    "privilege_score": round(float(row.get("privilege_action_score", 0)), 1),
                    "api_calls": int(row.get("api_call_count", 0)),
                    "unique_actions": int(row.get("unique_actions", 0)),
                    "role_depth": int(row.get("role_assumption_depth", 0)),
                    "technique": str(row.get("technique", "N/A")),
                    "label": str(row.get("label", "unknown"))
                })

    # Timeline - events per hour
    timeline = []
    if "timestamp" in events.columns:
        events["ts"] = pd.to_datetime(events["timestamp"], errors="coerce")
        events["hour"] = events["ts"].dt.floor("h")
        hourly = events.groupby(["hour", "label"]).size().reset_index(name="count")
        for _, row in hourly.iterrows():
            timeline.append({
                "hour": str(row["hour"]),
                "label": row["label"],
                "count": int(row["count"])
            })

    # Region distribution
    region_counts = {}
    if "region" in events.columns:
        region_counts = dict(Counter(events["region"].tolist()))

    # Feedback stats
    tp_count = sum(1 for v in verdicts if v.get("verdict") == "TP")
    fp_count = sum(1 for v in verdicts if v.get("verdict") == "FP")

    # Feature statistics
    feature_stats = {}
    if not features.empty:
        for col in ["api_call_count", "unique_actions", "source_ip_entropy",
                     "role_assumption_depth", "privilege_action_score"]:
            if col in features.columns:
                feature_stats[col] = {
                    "mean": round(float(features[col].mean()), 2),
                    "max": round(float(features[col].max()), 2),
                    "min": round(float(features[col].min()), 2)
                }

    return {
        "summary": {
            "total_events": total_events,
            "normal_events": normal_count,
            "attack_events": attack_count,
            "attack_rate": round(attack_count / max(total_events, 1) * 100, 1),
            "unique_entities": int(events["entity_id"].nunique()) if "entity_id" in events.columns else 0,
            "tp_verdicts": tp_count,
            "fp_verdicts": fp_count,
        },
        "technique_breakdown": technique_counts,
        "action_distribution": action_counts,
        "top_risky_entities": top_entities,
        "timeline": timeline,
        "region_distribution": region_counts,
        "feature_stats": feature_stats
    }
