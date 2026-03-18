"""
CivicSense AI — Full Training Pipeline Orchestrator
═══════════════════════════════════════════════════════════════════════════════

Runs the complete pipeline in one command:
  1. Validate dataset structure
  2. Clean dataset (remove corrupted / duplicate / orphaned files)
  3. Train YOLOv8 model (RTX 3050 optimised)
  4. Evaluate trained model (mAP, Precision, Recall per class)
  5. Run inference on test images (proves the model works)

Usage:
    python models/pipeline.py
    python models/pipeline.py --skip-train     (clean + eval only)
    python models/pipeline.py --skip-clean     (train + eval only)
    python models/pipeline.py --test-image /path/to/civic_photo.jpg
    python models/pipeline.py --device cpu

Progress is logged to pipeline_run.log and printed to console.
═══════════════════════════════════════════════════════════════════════════════
"""
import argparse
import logging
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Optional

AI_DIR      = Path(__file__).resolve().parent.parent
WEIGHTS_DIR = AI_DIR / "weights"
LOG_FILE    = AI_DIR / "pipeline_run.log"

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
    ],
)
log = logging.getLogger("civicsense.pipeline")

MODELS_DIR = Path(__file__).parent


# ── Step runner ───────────────────────────────────────────────────────────────
def _run_step(
    name: str,
    script: str,
    extra_args: Optional[List[str]] = None,
) -> bool:
    """
    Run a python script as a subprocess.
    Returns True if it succeeded, False otherwise.
    """
    cmd = [sys.executable, str(MODELS_DIR / script)] + (extra_args or [])
    log.info("─" * 55)
    log.info("STEP: %s", name)
    log.info("CMD : %s", " ".join(cmd))
    log.info("─" * 55)

    start = time.time()
    result = subprocess.run(cmd, cwd=str(AI_DIR))
    elapsed = time.time() - start

    if result.returncode == 0:
        log.info("DONE: %s  (%.1f s)", name, elapsed)
        return True
    else:
        log.error("FAIL: %s  exit_code=%d", name, result.returncode)
        return False


# ── Pipeline ──────────────────────────────────────────────────────────────────
def run_pipeline(args: argparse.Namespace) -> None:
    total_start = time.time()
    results: dict = {}

    print("\n" + "═" * 60)
    print("  CivicSense AI — Full Training Pipeline")
    print(f"  Hardware: RTX 3050  |  device={args.device}")
    print("═" * 60 + "\n")

    # ── Step 1: Dataset cleaning ──────────────────────────────────────────
    if not args.skip_clean:
        clean_args = ["--fix-labels"]
        if args.dry_run:
            clean_args.append("--dry-run")
        results["clean"] = _run_step(
            "Dataset Cleaning & Validation",
            "clean_dataset.py",
            clean_args,
        )
        if not results["clean"]:
            log.error("Cleaning failed — aborting pipeline")
            sys.exit(1)
    else:
        log.info("SKIP: Dataset cleaning (--skip-clean flag set)")

    # ── Step 2: Training ──────────────────────────────────────────────────
    if not args.skip_train:
        train_args = [
            "--epochs", str(args.epochs),
            "--batch",  str(args.batch),
            "--imgsz",  str(args.imgsz),
            "--device", args.device,
            "--workers", str(args.workers),
            "--name",   args.name,
            "--skip-clean",   # Already cleaned above
        ]
        if args.resume:
            train_args.append("--resume")
        if args.no_amp:
            train_args.append("--no-amp")

        results["train"] = _run_step(
            f"YOLOv8 Training ({args.epochs} epochs, device={args.device})",
            "train.py",
            train_args,
        )
    else:
        log.info("SKIP: Training (--skip-train flag set)")
        results["train"] = True

    # ── Step 3: Evaluation ────────────────────────────────────────────────
    if results.get("train", True):
        weights = WEIGHTS_DIR / "best.pt"
        if weights.exists():
            results["eval"] = _run_step(
                "Model Evaluation (mAP / Precision / Recall)",
                "evaluate.py",
                ["--weights", str(weights), "--device", args.device],
            )
        else:
            log.warning("best.pt not found — skipping evaluation")
            results["eval"] = False
    else:
        log.warning("Training failed — skipping evaluation")
        results["eval"] = False

    # ── Step 4: Inference test ────────────────────────────────────────────
    if args.test_image:
        img_path = Path(args.test_image)
        if img_path.exists():
            results["predict"] = _run_step(
                f"Inference test on {img_path.name}",
                "predict.py",
                ["--image", str(img_path), "--json"],
            )
        else:
            log.warning("Test image not found: %s", img_path)

    # ── Summary ────────────────────────────────────────────────────────────
    elapsed = time.time() - total_start
    print("\n" + "═" * 60)
    print("  CivicSense AI — Pipeline Summary")
    print("═" * 60)

    step_symbols = {True: "PASS", False: "FAIL"}
    for step, ok in results.items():
        sym = step_symbols.get(ok, "SKIP")
        print(f"  [{sym}]  {step}")

    print(f"\n  Total time: {elapsed / 60:.1f} min")
    best = WEIGHTS_DIR / "best.pt"
    if best.exists():
        size_mb = best.stat().st_size / 1e6
        print(f"  Model: {best}  ({size_mb:.1f} MB)")
    print(f"  Log:   {LOG_FILE}")
    print("═" * 60 + "\n")

    if any(not v for v in results.values()):
        sys.exit(1)


# ── CLI ──────────────────────────────────────────────────────────────────────
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="CivicSense AI — Full pipeline: clean → train → eval → predict"
    )
    p.add_argument("--epochs",     type=int,   default=50)
    p.add_argument("--batch",      type=int,   default=16)
    p.add_argument("--imgsz",      type=int,   default=640)
    p.add_argument("--device",     default="auto",
                   help="'auto' | '0' (GPU) | 'cpu'")
    p.add_argument("--workers",    type=int,   default=4)
    p.add_argument("--name",       default="civicsense_v1")
    p.add_argument("--resume",     action="store_true")
    p.add_argument("--no-amp",     action="store_true",
                   help="Disable mixed precision (not recommended)")
    p.add_argument("--skip-clean", action="store_true",
                   help="Skip dataset cleaning step")
    p.add_argument("--skip-train", action="store_true",
                   help="Skip training (eval only)")
    p.add_argument("--dry-run",    action="store_true",
                   help="Dry-run the cleaning step")
    p.add_argument("--test-image", default=None,
                   help="Path to an image to test inference after training")
    return p.parse_args()


if __name__ == "__main__":
    run_pipeline(parse_args())
