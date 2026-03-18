"""
CivicSense AI — AI Inference Service (FastAPI layer)
═══════════════════════════════════════════════════════════════════════════════

This module acts as the bridge between FastAPI and the standalone AI engine
in `ai/models/predict.py`.

Design:
  - The CivicPredictor singleton is loaded once at startup.
  - run_inference() runs in a thread-pool executor (non-blocking async).
  - A deterministic mock fallback is used when weights are absent (dev mode).
═══════════════════════════════════════════════════════════════════════════════
"""
import asyncio
import hashlib
import logging
import random
import sys
from pathlib import Path
from typing import Any, Dict, Optional

from app.config.settings import get_settings

log = logging.getLogger(__name__)
settings = get_settings()

# ── Try to import the standalone AI predictor ────────────────────────────────
# The ai/ directory sits one level above backend/, so we add it to sys.path.
_AI_DIR = Path(__file__).resolve().parents[3] / "ai"
if str(_AI_DIR) not in sys.path:
    sys.path.insert(0, str(_AI_DIR))

_civic_predictor = None   # singleton, initialised lazily


def _get_predictor():
    """Return (and cache) the CivicPredictor singleton."""
    global _civic_predictor
    if _civic_predictor is not None:
        return _civic_predictor

    try:
        from models.predict import CivicPredictor  # type: ignore
        weights = Path(settings.MODEL_PATH)
        _civic_predictor = CivicPredictor(weights_path=weights)
        log.info(
            "CivicPredictor ready — mock=%s  weights=%s",
            _civic_predictor.is_mock,
            weights,
        )
    except Exception as exc:
        log.error("Could not load CivicPredictor: %s — using built-in mock.", exc)
        _civic_predictor = None          # stays None → built-in mock below

    return _civic_predictor


# ── Built-in fallback mock (no ai/ dependency required) ──────────────────────
FALLBACK_ISSUE_TYPES = [
    "garbage", "pothole", "water_leak",
    "broken_streetlight", "graffiti", "waterlogging",
]

LABEL_MAP: Dict[str, str] = {
    "garbage":            "garbage",
    "trash":              "garbage",
    "waste":              "garbage",
    "pothole":            "pothole",
    "road_damage":        "pothole",
    "water_leak":         "water_leak",
    "water":              "water_leak",
    "waterlogging":       "waterlogging",
    "flood":              "waterlogging",
    "broken_streetlight": "broken_streetlight",
    "streetlight":        "broken_streetlight",
    "broken_light":       "broken_streetlight",
    "graffiti":           "graffiti",
    "overgrown":          "overgrown_vegetation",
    "sewage":             "sewage_overflow",
}


def _map_label(raw: str) -> str:
    return LABEL_MAP.get(raw.lower().replace(" ", "_"), raw.lower())


def _calculate_severity(confidence: float) -> str:
    if confidence >= settings.SEVERITY_HIGH:
        return "high"
    if confidence >= settings.SEVERITY_MEDIUM_LOW:
        return "medium"
    return "low"


def _builtin_mock(image_path: str) -> Dict[str, Any]:
    """Deterministic hash-based mock — same image → same result every time."""
    try:
        with open(image_path, "rb") as f:
            digest = int(hashlib.md5(f.read(2048)).hexdigest(), 16)
    except OSError:
        digest = 0

    rng = random.Random(digest)
    confidence = float(f"{rng.uniform(0.45, 0.97):.4f}")
    issue_type = rng.choice(FALLBACK_ISSUE_TYPES)
    return {
        "issue_type": issue_type,
        "confidence": confidence,
        "severity":   _calculate_severity(confidence),
        "raw_label":  issue_type,
        "bbox":       None,
        "mock":       True,
    }


# ── Sync inference wrapper (called inside executor) ───────────────────────────
def _sync_inference(image_path: str) -> Dict[str, Any]:
    predictor = _get_predictor()

    if predictor is None:
        return _builtin_mock(image_path)

    raw = predictor.predict(image_path, conf_threshold=settings.CONFIDENCE_THRESHOLD)

    if "error" in raw:
        log.warning("Predictor returned error: %s — using mock", raw["error"])
        return _builtin_mock(image_path)

    # Normalise label through the alias map
    canonical = _map_label(raw["issue_type"])
    return {
        "issue_type": canonical,
        "confidence": raw["confidence"],
        "severity":   raw.get("severity") or _calculate_severity(raw["confidence"]),
        "raw_label":  raw.get("label", raw["issue_type"]),
        "bbox":       raw.get("bbox"),
        "num_detections": raw.get("num_detections", 1),
        "mock":       raw.get("mock", False),
    }


# ── Public async entry-point (called by controllers & routes) ─────────────────
async def run_inference(image_path: str) -> Dict[str, Any]:
    """
    Non-blocking inference — runs the sync predictor in a thread-pool executor.

    Returns:
        {
            "issue_type":      str,
            "confidence":      float,
            "severity":        "high"|"medium"|"low",
            "raw_label":       str,
            "bbox":            [x1,y1,x2,y2] | None,
            "num_detections":  int,
            "mock":            bool
        }
    """
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(None, _sync_inference, image_path)

    log.info(
        "Inference → type=%-20s conf=%.2f  severity=%-6s  mock=%s",
        result["issue_type"], result["confidence"],
        result["severity"], result["mock"],
    )
    return result


def get_model_status() -> str:
    """Return 'loaded' or 'mock' — for the /health and /ai/status endpoints."""
    predictor = _get_predictor()
    if predictor is None:
        return "mock"
    return "mock" if predictor.is_mock else "loaded"
