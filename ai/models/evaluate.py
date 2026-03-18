"""
CivicSense AI — Model Evaluation Script
═══════════════════════════════════════════════════════════════════════════════

Usage:
    python models/evaluate.py
    python models/evaluate.py --weights weights/best.pt --split val

Outputs:
    - mAP@50, mAP@50-95, Precision, Recall (printed + saved to runs/)
    - Confusion matrix image
    - Per-class metrics table
═══════════════════════════════════════════════════════════════════════════════
"""
import argparse
import logging
import sys
from pathlib import Path

AI_DIR       = Path(__file__).resolve().parent.parent
DATASET_YAML = AI_DIR / "dataset" / "dataset.yaml"
WEIGHTS_DIR  = AI_DIR / "weights"
RUNS_DIR     = AI_DIR / "runs"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
)
log = logging.getLogger("civicsense.evaluate")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Evaluate a trained CivicSense YOLO model")
    p.add_argument("--weights", default=str(WEIGHTS_DIR / "best.pt"),
                   help="Path to .pt weights file")
    p.add_argument("--split", default="val", choices=["train", "val"],
                   help="Dataset split to evaluate on")
    p.add_argument("--imgsz",  type=int,   default=640)
    p.add_argument("--batch",  type=int,   default=16)
    p.add_argument("--device", default="", help="'cpu' or '0' for GPU")
    p.add_argument("--conf",   type=float, default=0.25, help="Confidence threshold")
    p.add_argument("--iou",    type=float, default=0.50, help="IoU threshold for NMS")
    return p.parse_args()


def main() -> None:
    args = parse_args()

    weights = Path(args.weights)
    if not weights.exists():
        log.error("Weights file not found: %s", weights)
        log.error("Train the model first: python models/train.py")
        sys.exit(1)

    try:
        from ultralytics import YOLO  # type: ignore
    except ImportError:
        log.error("ultralytics not installed — run: pip install ultralytics")
        sys.exit(1)

    log.info("Loading model: %s", weights)
    model = YOLO(str(weights))

    log.info("Evaluating on split='%s'  conf=%.2f  iou=%.2f", args.split, args.conf, args.iou)
    metrics = model.val(
        data=str(DATASET_YAML),
        split=args.split,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device or None,
        conf=args.conf,
        iou=args.iou,
        project=str(RUNS_DIR / "val"),
        name="civicsense_eval",
        plots=True,    # saves confusion matrix, PR curve, etc.
        verbose=True,
    )

    # ── Print clean summary ──
    print("\n" + "═" * 55)
    print("  CivicSense AI — Evaluation Results")
    print("═" * 55)
    print(f"  mAP@50      : {metrics.box.map50:.4f}")
    print(f"  mAP@50-95   : {metrics.box.map:.4f}")
    print(f"  Precision   : {metrics.box.mp:.4f}")
    print(f"  Recall      : {metrics.box.mr:.4f}")
    print("─" * 55)

    class_names = ["garbage", "pothole", "water_leak", "broken_streetlight"]
    if hasattr(metrics.box, "ap_class_index"):
        print("  Per-class AP@50:")
        for idx, ap in zip(metrics.box.ap_class_index, metrics.box.ap):
            name = class_names[idx] if idx < len(class_names) else f"class_{idx}"
            print(f"    {name:<25} {ap:.4f}")
    print("═" * 55 + "\n")


if __name__ == "__main__":
    main()
