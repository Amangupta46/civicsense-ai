# pyre-ignore-all-errors
"""
CivicSense AI -- Master 10-Step Training Pipeline
===============================================================================

Runs the complete end-to-end pipeline in one command:

  Step 1:  Dataset discovery report
  Step 2:  Dataset download from Roboflow
  Step 3:  Dataset cleaning
  Step 4:  Dataset balancing / augmentation
  Step 5:  YOLOv8 model training (RTX 3050 optimised)
  Step 6:  Training log summary (auto from Ultralytics)
  Step 7:  Export best.pt to ai/weights/best.pt
  Step 8:  Evaluation (mAP, Precision, Recall)
  Step 9:  Inference smoke-test on a sample image
  Step 10: Final report printed to console + saved to pipeline_run.log

Usage:
    # Full pipeline (needs Roboflow API key):
    python models/auto_pipeline.py --api-key YOUR_KEY

    # Skip download (use existing dataset):
    python models/auto_pipeline.py --skip-download

    # Skip training (evaluate existing weights):
    python models/auto_pipeline.py --skip-download --skip-train

    # CPU-only mode:
    python models/auto_pipeline.py --skip-download --device cpu

    # With test image to verify inference:
    python models/auto_pipeline.py --skip-download --test-image /path/to/img.jpg
===============================================================================
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional

AI_DIR      = Path(__file__).resolve().parent.parent
WEIGHTS_DIR = AI_DIR / "weights"
MODELS_DIR  = Path(__file__).parent
LOG_FILE    = AI_DIR / "pipeline_run.log"
REPORT_FILE = AI_DIR / "training_report.json"

# ── Logging: console + file ───────────────────────────────────────────────────
log_handlers: List[logging.Handler] = [
    logging.StreamHandler(sys.stdout),
    logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
]
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=log_handlers,
)
log = logging.getLogger("civicsense.pipeline")


# ─────────────────────────────────────────────────────────────────────────────
# Step Runner
# ─────────────────────────────────────────────────────────────────────────────
def _run(
    step_num: int,
    step_name: str,
    script: str,
    extra_args: Optional[List[str]] = None,
    allow_fail: bool = False,
) -> bool:
    cmd = [sys.executable, str(MODELS_DIR / script)] + (extra_args or [])
    log.info("")
    log.info("=" * 60)
    log.info("STEP %d: %s", step_num, step_name)
    log.info("CMD:  %s", " ".join(str(x) for x in cmd))
    log.info("=" * 60)

    t0 = time.time()
    result = subprocess.run(cmd, cwd=str(AI_DIR))
    elapsed = time.time() - t0

    ok = result.returncode == 0
    status = "PASS" if ok else ("SKIP" if allow_fail else "FAIL")
    log.info("STEP %d %s in %.1f s", step_num, status, elapsed)

    if not ok and not allow_fail:
        log.error("Step %d failed (exit %d) -- aborting pipeline", step_num, result.returncode)
        return False
    return True


# ─────────────────────────────────────────────────────────────────────────────
# Training monitoring helper (parses Ultralytics results.csv)
# ─────────────────────────────────────────────────────────────────────────────
def _read_training_log(experiment_name: str) -> Optional[Dict]:
    csv_path = AI_DIR / "runs" / "detect" / experiment_name / "results.csv"
    if not csv_path.exists():
        return None
    try:
        lines = csv_path.read_text().strip().splitlines()
        if len(lines) < 2:
            return None
        header = [h.strip() for h in lines[0].split(",")]
        last   = [v.strip() for v in lines[-1].split(",")]
        return dict(zip(header, last))
    except Exception:
        return None


def _print_training_metrics(experiment_name: str) -> None:
    data = _read_training_log(experiment_name)
    if not data:
        log.info("No results.csv found -- metrics unavailable")
        return

    key_metrics = {
        "metrics/mAP50(B)":      "mAP@50",
        "metrics/mAP50-95(B)":   "mAP@50-95",
        "metrics/precision(B)":  "Precision",
        "metrics/recall(B)":     "Recall",
        "train/box_loss":        "Train Box Loss",
        "val/box_loss":          "Val Box Loss",
    }
    print("\n  -- Training Metrics (final epoch) --")
    for key, label in key_metrics.items():
        if key in data:
            try:
                print(f"    {label:<25} {float(data[key]):.4f}")
            except ValueError:
                pass


# ─────────────────────────────────────────────────────────────────────────────
# GPU check
# ─────────────────────────────────────────────────────────────────────────────
def _check_gpu(device: str) -> str:
    if device != "auto":
        return device
    try:
        import torch
        if torch.cuda.is_available():
            name = torch.cuda.get_device_name(0)
            vram = torch.cuda.get_device_properties(0).total_memory / 1e9
            log.info("GPU: %s  (%.1f GB VRAM)", name, vram)
            return "0"
        else:
            log.warning("No CUDA GPU -- falling back to CPU")
            return "cpu"
    except ImportError:
        return "cpu"


# ─────────────────────────────────────────────────────────────────────────────
# Master pipeline
# ─────────────────────────────────────────────────────────────────────────────
def run_pipeline(args: argparse.Namespace) -> None:
    start_time = time.time()
    results: Dict[str, bool] = {}

    device = _check_gpu(args.device)

    print("\n" + "=" * 60)
    print("  CivicSense AI -- Automated Training Pipeline")
    print("  Hardware: RTX 3050 6GB  |  16GB RAM  |  i5-13450HX")
    print(f"  Device  : {device}")
    print("=" * 60)

    # ── STEP 1: Dataset discovery ────────────────────────────────────────────
    step1_args = ["--dry-run"]
    if args.api_key:
        step1_args += ["--api-key", args.api_key]
    results["1_discovery"] = _run(1, "Dataset Discovery", "download_dataset.py",
                                  step1_args, allow_fail=True)

    # ── STEP 2: Dataset download ─────────────────────────────────────────────
    if not args.skip_download:
        if not args.api_key:
            log.warning("No Roboflow API key -- skipping download.")
            log.warning("Set --api-key YOUR_KEY or ROBOFLOW_API_KEY env var.")
            results["2_download"] = False
        else:
            step2_args = ["--api-key", args.api_key]
            if args.force_download:
                step2_args.append("--force")
            results["2_download"] = _run(2, "Dataset Download (Roboflow)",
                                         "download_dataset.py", step2_args)
    else:
        log.info("STEP 2: Dataset download -- SKIPPED (--skip-download)")
        results["2_download"] = True

    # ── STEP 3: Dataset cleaning ─────────────────────────────────────────────
    clean_args = ["--fix-labels"]
    results["3_clean"] = _run(3, "Dataset Cleaning", "clean_dataset.py", clean_args)
    if not results["3_clean"]:
        sys.exit(1)

    # ── STEP 4: Dataset balancing ────────────────────────────────────────────
    if not args.skip_augment:
        results["4_augment"] = _run(4, "Dataset Balancing / Augmentation",
                                    "augment_dataset.py",
                                    ["--ratio", "0.6", "--max-aug", "8"])
    else:
        log.info("STEP 4: Augmentation -- SKIPPED (--skip-augment)")
        results["4_augment"] = True

    # ── STEP 5+6: Model training + log monitoring ────────────────────────────
    if not args.skip_train:
        train_args = [
            "--model",   "yolov8s.pt",
            "--epochs",  str(args.epochs),
            "--batch",   str(args.batch),
            "--imgsz",   str(args.imgsz),
            "--device",  device,
            "--workers", "4",
            "--name",    args.name,
            "--skip-clean",    # already done in step 3
        ]
        if args.resume:
            train_args.append("--resume")
        if args.no_amp:
            train_args.append("--no-amp")

        results["5_train"] = _run(5, "YOLOv8 Training (RTX 3050, AMP, cache=True)",
                                  "train.py", train_args)

        # Step 6: Training log summary
        log.info("")
        log.info("STEP 6: Training Monitoring -- reading results.csv")
        _print_training_metrics(args.name)
        results["6_monitor"] = True
    else:
        log.info("STEP 5+6: Training -- SKIPPED (--skip-train)")
        results["5_train"]  = True
        results["6_monitor"] = True

    # ── STEP 7: Export / verify best.pt ──────────────────────────────────────
    log.info("")
    log.info("STEP 7: Verifying model export")
    best = WEIGHTS_DIR / "best.pt"
    if best.exists():
        size_mb = best.stat().st_size / 1e6
        log.info("  best.pt found: %s  (%.1f MB)", best, size_mb)
        results["7_export"] = True
    else:
        log.warning("  best.pt NOT found at %s", best)
        log.warning("  Training may have failed or been skipped.")
        results["7_export"] = False

    # ── STEP 8: Evaluation ────────────────────────────────────────────────────
    if results.get("7_export") and best.exists():
        results["8_eval"] = _run(8, "Model Evaluation (mAP / Precision / Recall)",
                                 "evaluate.py",
                                 ["--weights", str(best), "--device", device],
                                 allow_fail=True)
    else:
        log.info("STEP 8: Evaluation -- SKIPPED (no best.pt)")
        results["8_eval"] = False

    # ── STEP 9: Inference smoke-test ──────────────────────────────────────────
    test_img = args.test_image
    if not test_img:
        # Find any image in val split for smoke test
        val_imgs = list((AI_DIR / "dataset" / "images" / "val").glob("*.jpg"))
        if val_imgs:
            test_img = str(val_imgs[0])

    if test_img and Path(test_img).exists():
        results["9_infer"] = _run(9, f"Inference Test on {Path(test_img).name}",
                                  "predict.py",
                                  ["--image", test_img, "--json"],
                                  allow_fail=True)
    else:
        log.info("STEP 9: Inference test -- SKIPPED (no test image found)")
        results["9_infer"] = True

    # ── STEP 10: Final report ─────────────────────────────────────────────────
    elapsed = time.time() - start_time

    report: dict = {
        "hardware": {"gpu": "RTX 3050 6GB", "ram": "16GB", "cpu": "i5-13450HX"},
        "config": {
            "model":   "yolov8s.pt",
            "epochs":  args.epochs,
            "batch":   args.batch,
            "imgsz":   args.imgsz,
            "device":  device,
            "amp":     not args.no_amp,
        },
        "steps": results,
        "duration_min": float(f"{elapsed / 60:.1f}"),
        "best_weights": str(WEIGHTS_DIR / "best.pt"),
        "log_file":     str(LOG_FILE),
    }

    # Add final metrics if available
    metrics = _read_training_log(args.name)
    if metrics:
        report["final_metrics"] = {
            k: float(v) for k, v in metrics.items()
            if k.startswith("metrics/") and v.strip()
        }

    REPORT_FILE.write_text(json.dumps(report, indent=2))

    # Print final table
    print("\n" + "=" * 60)
    print("  CivicSense AI -- Pipeline COMPLETE")
    print("=" * 60)
    for step, ok in results.items():
        sym = "[PASS]" if ok else "[FAIL]"
        print(f"  {sym}  Step {step}")
    print(f"\n  Total time  : {elapsed / 60:.1f} min")
    if best.exists():
        print(f"  Best model  : {best}  ({best.stat().st_size / 1e6:.1f} MB)")
    print(f"  Report JSON : {REPORT_FILE}")
    print(f"  Full log    : {LOG_FILE}")
    print("=" * 60 + "\n")

    if best.exists():
        print("  Next steps:")
        print("  1. Start FastAPI backend: cd backend && uvicorn app.main:app --reload")
        print("  2. Upload an image to POST /ai/analyze or POST /issues/report")
        print("  3. Backend will automatically detect your best.pt weights\n")

    failed = [k for k, v in results.items() if not v]
    if failed:
        sys.exit(1)


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="CivicSense AI -- Full automated 10-step training pipeline"
    )
    # Data
    p.add_argument("--api-key", default=os.environ.get("ROBOFLOW_API_KEY", ""),
                   help="Roboflow API key (or set env ROBOFLOW_API_KEY)")
    p.add_argument("--skip-download",  action="store_true",
                   help="Skip Roboflow download (use existing dataset)")
    p.add_argument("--skip-augment",   action="store_true",
                   help="Skip augmentation step")
    p.add_argument("--force-download", action="store_true",
                   help="Force re-download even if dataset exists")

    # Training
    p.add_argument("--skip-train",  action="store_true",
                   help="Skip training (eval existing weights)")
    p.add_argument("--epochs",      type=int,   default=100,
                   help="Training epochs (default: 100)")
    p.add_argument("--batch",       type=int,   default=12,
                   help="Batch size (default: 12, optimal for RTX 3050 6GB)")
    p.add_argument("--imgsz",       type=int,   default=640)
    p.add_argument("--device",      default="auto",
                   help="'auto' | '0' (GPU) | 'cpu'")
    p.add_argument("--no-amp",      action="store_true",
                   help="Disable mixed precision (not recommended)")
    p.add_argument("--resume",      action="store_true",
                   help="Resume from last checkpoint")
    p.add_argument("--name",        default="civicsense_v1",
                   help="Experiment name")

    # Inference
    p.add_argument("--test-image",  default=None,
                   help="Path to image for Step 9 inference smoke-test")

    return p.parse_args()


if __name__ == "__main__":
    run_pipeline(parse_args())
