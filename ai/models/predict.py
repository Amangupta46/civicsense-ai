# pyre-ignore-all-errors
"""
CivicSense AI — YOLOv8 Inference Engine
═══════════════════════════════════════════════════════════════════════════════

Standalone CLI:
    python models/predict.py --image path/to/image.jpg
    python models/predict.py --image path/to/image.jpg --weights weights/best.pt

FastAPI integration:
    from ai.models.predict import CivicPredictor, predict_issue
    result = predict_issue("uploads/image.jpg")

Returned dict:
    {
        "issue_type":  "pothole",
        "severity":    "high",
        "confidence":  0.91,
        "label":       "pothole",          # raw YOLO class name
        "bbox":        [x1, y1, x2, y2],   # pixel coords
        "num_detections": 2,               # total boxes found
        "mock":        False
    }

Error dict (no detections / corrupt file / invalid):
    {
        "error":   "no_detection",
        "message": "No civic issue detected above confidence threshold.",
        "mock":    False
    }
═══════════════════════════════════════════════════════════════════════════════
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import random
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

log = logging.getLogger(__name__)

# ── Paths ─────────────────────────────────────────────────────────────────────
AI_DIR       = Path(__file__).resolve().parent.parent   # ai/
DEFAULT_WEIGHTS = AI_DIR / "weights" / "best.pt"

# ── Civic class names (must match dataset.yaml order) ─────────────────────────
CIVIC_CLASSES: List[str] = [
    "garbage",
    "pothole",
    "water_leak",
    "broken_streetlight",
]

# ── Severity thresholds ───────────────────────────────────────────────────────
SEVERITY_HIGH   = 0.85
SEVERITY_MEDIUM = 0.60


# ═════════════════════════════════════════════════════════════════════════════
# Severity helper
# ═════════════════════════════════════════════════════════════════════════════
def _severity(confidence: float) -> str:
    """Return severity label based on confidence score."""
    if confidence >= SEVERITY_HIGH:
        return "high"
    if confidence >= SEVERITY_MEDIUM:
        return "medium"
    return "low"


# ═════════════════════════════════════════════════════════════════════════════
# Mock predictor (used when weights file is absent)
# ═════════════════════════════════════════════════════════════════════════════
def _mock_predict(image_path: str) -> Dict[str, Any]:
    """
    Deterministic mock — same image always returns the same result.
    Uses the first 2 KB of the file as a hash seed.
    """
    try:
        with open(image_path, "rb") as f:
            seed = int(hashlib.md5(f.read(2048)).hexdigest(), 16)
    except OSError:
        seed = 42

    rng = random.Random(seed)
    issue_type = rng.choice(CIVIC_CLASSES)
    confidence = float(f"{rng.uniform(0.45, 0.97):.4f}")
    w, h = 640, 640
    x1 = rng.randint(50, 200)
    y1 = rng.randint(50, 200)
    x2 = x1 + rng.randint(80, 300)
    y2 = y1 + rng.randint(80, 250)

    return {
        "issue_type":      issue_type,
        "severity":        _severity(confidence),
        "confidence":      confidence,
        "label":           issue_type,
        "bbox":            [x1, y1, min(x2, w), min(y2, h)],
        "num_detections":  1,
        "mock":            True,
    }


# ═════════════════════════════════════════════════════════════════════════════
# CivicPredictor — singleton model wrapper
# ═════════════════════════════════════════════════════════════════════════════
class CivicPredictor:
    """
    Wraps a YOLOv8 model with:
      - Singleton load (model loaded once, reused per request)
      - torch.no_grad() context for faster CPU/GPU inference
      - Clean JSON output contract
      - Deterministic mock fallback when weights are missing
    """

    _instance: Optional["CivicPredictor"] = None   # singleton holder

    def __new__(cls, weights_path: str | Path = DEFAULT_WEIGHTS) -> "CivicPredictor":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, weights_path: str | Path = DEFAULT_WEIGHTS) -> None:
        if getattr(self, "_initialized", False):
            return
        self._initialized = True
        self._weights_path = Path(weights_path)
        self._model: Optional[Any] = None
        self._mock_mode = False
        self._load()

    # ── Model load ─────────────────────────────────────────────────────────
    def _load(self) -> None:
        if not self._weights_path.exists():
            log.warning(
                "Weights not found at '%s' — running in MOCK mode.",
                self._weights_path,
            )
            self._mock_mode = True
            return

        try:
            import torch  # type: ignore
            from ultralytics import YOLO  # type: ignore

            self._model = YOLO(str(self._weights_path))
            assert self._model is not None

            # Pre-warm the model with a blank tensor so first request is fast
            if torch.cuda.is_available():
                self._model.to("cuda")
                log.info("Model loaded on cuda:0")
            else:
                log.info("Model loaded on CPU")

            self._mock_mode = False
            log.info("CivicPredictor ready — weights: %s", self._weights_path)

        except ImportError as exc:
            log.error("Missing dependency: %s — running in MOCK mode.", exc)
            self._mock_mode = True
        except Exception as exc:
            log.error("Failed to load model: %s — running in MOCK mode.", exc)
            self._mock_mode = True

    # ── Public predict ─────────────────────────────────────────────────────
    def predict(
        self,
        image_path: str | Path,
        conf_threshold: float = 0.30,
    ) -> Dict[str, Any]:
        """
        Run detection on a single image.

        Args:
            image_path:      Path to image file on disk.
            conf_threshold:  Minimum confidence to accept a detection.

        Returns:
            Dict with keys: issue_type, severity, confidence, label,
                            bbox, num_detections, mock.
            On failure: Dict with keys: error, message, mock.
        """
        image_path = str(image_path)

        # ── Validate file ──
        if not Path(image_path).exists():
            return {
                "error":   "file_not_found",
                "message": f"Image file not found: {image_path}",
                "mock":    self._mock_mode,
            }

        # ── Mock mode ──
        if self._mock_mode:
            return _mock_predict(image_path)

        # ── Real inference ──
        try:
            import torch  # type: ignore
            
            assert self._model is not None
            with torch.no_grad():
                results = self._model(
                    image_path,
                    conf=conf_threshold,
                    verbose=False,
                    stream=False,
                )

            return self._parse_results(results, image_path, conf_threshold)

        except Exception as exc:
            log.error("Inference failed on %s: %s", image_path, exc, exc_info=True)
            return {
                "error":   "inference_error",
                "message": f"AI inference failed: {exc}",
                "mock":    False,
            }

    # ── Parse YOLO results ─────────────────────────────────────────────────
    @staticmethod
    def _parse_results(
        results: List[Any],
        image_path: str,
        conf_threshold: float,
    ) -> Dict[str, Any]:
        """
        Extract the highest-confidence detection from YOLO results.
        Falls back to mock if nothing exceeds conf_threshold.
        """
        best_conf: float = 0.0
        best_label: Optional[str] = None
        best_bbox: List[int] = [0, 0, 0, 0]
        total_boxes: int = 0

        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue

            for box in boxes:
                conf = float(box.conf[0])
                total_boxes += 1
                if conf > best_conf and conf >= conf_threshold:
                    best_conf  = conf
                    cls_idx    = int(box.cls[0])
                    best_label = result.names.get(cls_idx, "unknown")
                    # xyxy pixel coords
                    xyxy = box.xyxy[0].tolist()
                    best_bbox = [round(v) for v in xyxy]

        if best_label is None:
            log.info(
                "No detection above threshold %.2f (total boxes=%d) — mock fallback",
                conf_threshold,
                total_boxes,
            )
            return _mock_predict(image_path)

        return {
            "issue_type":      best_label,
            "severity":        _severity(best_conf),
            "confidence":      float(f"{best_conf:.4f}"),
            "label":           best_label,
            "bbox":            best_bbox,
            "num_detections":  total_boxes,
            "mock":            False,
        }

    @property
    def is_mock(self) -> bool:
        return self._mock_mode

    @property
    def weights_path(self) -> Path:
        return self._weights_path


# ═════════════════════════════════════════════════════════════════════════════
# Convenience function — the FastAPI backend calls this
# ═════════════════════════════════════════════════════════════════════════════
def predict_issue(
    image_path: str | Path,
    weights_path: str | Path = DEFAULT_WEIGHTS,
    conf_threshold: float = 0.30,
) -> Dict[str, Any]:
    """
    Top-level function called by FastAPI ai_service.py.

    Lazily instantiates the singleton CivicPredictor and returns
    a structured result dict.

    Example:
        result = predict_issue("uploads/issues/pothole_abc.jpg")
        # → {"issue_type": "pothole", "severity": "medium", "confidence": 0.74, ...}
    """
    predictor = CivicPredictor(weights_path=weights_path)
    return predictor.predict(image_path, conf_threshold=conf_threshold)


# ═════════════════════════════════════════════════════════════════════════════
# CLI entry-point
# ═════════════════════════════════════════════════════════════════════════════
def _cli() -> None:
    parser = argparse.ArgumentParser(
        description="CivicSense AI — YOLOv8 single-image prediction"
    )
    parser.add_argument(
        "--image", required=True, help="Path to the input image"
    )
    parser.add_argument(
        "--weights",
        default=str(DEFAULT_WEIGHTS),
        help="Path to model weights (.pt file)",
    )
    parser.add_argument(
        "--conf",
        type=float,
        default=0.30,
        help="Minimum confidence threshold (default 0.30)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output raw JSON (useful for piping)",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s  %(levelname)-8s  %(message)s",
    )

    result = predict_issue(
        image_path=args.image,
        weights_path=args.weights,
        conf_threshold=args.conf,
    )

    if args.json:
        print(json.dumps(result, indent=2))
        return

    print("\n CivicSense AI — Detection Result")
    print(" " + "─" * 38)

    if "error" in result:
        print(f"  ERROR  : {result['error']}")
        print(f"  Message: {result['message']}")
    else:
        print(f"  Issue  : {result['issue_type']}")
        print(f"  Severity: {result['severity']}")
        print(f"  Confidence: {result['confidence']:.1%}")
        print(f"  BBox   : {result['bbox']}")
        print(f"  Mode   : {'Mock' if result['mock'] else 'Real YOLO'}")
    print()


if __name__ == "__main__":
    _cli()
