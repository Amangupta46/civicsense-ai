# pyre-ignore-all-errors
"""
CivicSense AI -- RTX 3050 6GB Optimised YOLOv8 Training Script
===============================================================================

Hardware target: NVIDIA RTX 3050 (6GB VRAM) | Intel i5-13450HX | 16GB RAM

Key optimisations for RTX 3050 6GB:
  [OK] AMP (Automatic Mixed Precision) -- fp16 on GPU, ~2x speedup, halves VRAM
  [OK] batch=12 / imgsz=640 -- safe for 6GB VRAM with AMP
  [OK] workers=4 -- matches the 10-core i5-13450HX without over-subscribing
  [OK] cache=True -- pins dataset in RAM (16GB available) for faster epoch times
  [OK] cos_lr=True -- cosine learning-rate schedule for smooth convergence
  [OK] patience=15 -- early stopping prevents wasted epochs

Usage:
    python models/train.py                      # auto-detect GPU
    python models/train.py --device cpu         # force CPU
    python models/train.py --epochs 100 --batch 8   # custom
    python models/train.py --resume             # resume last run

Output:
    ai/weights/best.pt   (best validation mAP checkpoint)
    ai/weights/last.pt   (final epoch checkpoint)
═══════════════════════════════════════════════════════════════════════════════
"""
import argparse
import logging
import shutil
import subprocess
import sys
from pathlib import Path

AI_DIR       = Path(__file__).resolve().parent.parent
DATASET_YAML = AI_DIR / "dataset" / "dataset.yaml"
WEIGHTS_DIR  = AI_DIR / "weights"
RUNS_DIR     = AI_DIR / "runs"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("civicsense.train")


# ───────────────────────────────────────────────────────────────────────────
# GPU detection
# ───────────────────────────────────────────────────────────────────────────
def _detect_gpu() -> str:
    """Return 'cuda' if an NVIDIA GPU is available, else 'cpu'."""
    try:
        import torch
        if torch.cuda.is_available():
            name = torch.cuda.get_device_name(0)
            vram_gb = torch.cuda.get_device_properties(0).total_memory / 1e9
            log.info("GPU detected: %s  (%.1f GB VRAM)", name, vram_gb)
            return "0"
        else:
            log.warning("No CUDA GPU found — training on CPU (will be slow)")
            return "cpu"
    except ImportError:
        log.warning("torch not installed — training on CPU")
        return "cpu"


def _check_vram_headroom(batch: int, imgsz: int) -> None:
    """Warn if batch × imgsz may exceed 4 GB VRAM (RTX 3050 limit)."""
    try:
        import torch
        if not torch.cuda.is_available():
            return
        vram_gb = torch.cuda.get_device_properties(0).total_memory / 1e9
        # Rough empirical formula: ~0.012 GB per (image_px² / 1e6) per batch item (AMP fp16)
        est = batch * (imgsz ** 2 / 1e6) * 0.012
        if est > vram_gb * 0.85:
            log.warning(
                "Estimated VRAM usage (~%.1f GB) may exceed available %.1f GB. "
                "Consider --batch 8 or --imgsz 416.",
                est, vram_gb,
            )
    except Exception:
        pass


# ───────────────────────────────────────────────────────────────────────────
# Dataset validation (quick)
# ───────────────────────────────────────────────────────────────────────────
def _validate_dataset() -> int:
    """Return number of training images found. Exit(1) if none."""
    train_dir = AI_DIR / "dataset" / "images" / "train"
    val_dir   = AI_DIR / "dataset" / "images" / "val"

    exts = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
    for d in (train_dir, val_dir):
        d.mkdir(parents=True, exist_ok=True)

    train_imgs = [p for p in train_dir.iterdir() if p.suffix.lower() in exts]
    val_imgs   = [p for p in val_dir.iterdir()   if p.suffix.lower() in exts]

    if not train_imgs:
        log.error(
            "No training images found in %s\n\n"
            "  Options:\n"
            "    A) Download from Roboflow:\n"
            "       python models/setup_dataset.py --source roboflow --url <url>\n"
            "    B) Import local folder:\n"
            "       python models/setup_dataset.py --source local --dir /your/data\n"
            "    C) Run hackathon demo in mock mode (no training needed):\n"
            "       Just start the FastAPI backend — mock predictions work out-of-the-box",
            train_dir,
        )
        sys.exit(1)

    log.info("Dataset: %d train images, %d val images", len(train_imgs), len(val_imgs))
    return len(train_imgs)


# ───────────────────────────────────────────────────────────────────────────
# Copy weights to canonical location
# ───────────────────────────────────────────────────────────────────────────
def _copy_weights(experiment_name: str) -> None:
    WEIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    run_weights = RUNS_DIR / "detect" / experiment_name / "weights"
    for stem in ("best", "last"):
        src = run_weights / f"{stem}.pt"
        dst = WEIGHTS_DIR / f"{stem}.pt"
        if src.exists():
            shutil.copy2(src, dst)
            log.info("Saved %s → %s  (%.1f MB)", stem, dst, dst.stat().st_size / 1e6)
        else:
            log.warning("Weight file not found: %s", src)


# ───────────────────────────────────────────────────────────────────────────
# CLI args
# ───────────────────────────────────────────────────────────────────────────
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="CivicSense AI -- RTX 3050 6GB optimised YOLOv8 training"
    )
    p.add_argument("--model",    default="yolov8s.pt",
                   help="Base YOLOv8 model (default: yolov8s.pt -- best quality/speed for RTX 3050 6GB)")
    p.add_argument("--epochs",   type=int,   default=100)
    p.add_argument("--imgsz",    type=int,   default=640)
    p.add_argument("--batch",    type=int,   default=12,
                   help="Batch size (12 = optimal for RTX 3050 6GB with AMP)")
    p.add_argument("--device",   default="auto",
                   help="'auto' | '0' (GPU) | 'cpu'")
    p.add_argument("--workers",  type=int,   default=4,
                   help="DataLoader workers (4 = optimal for i5-13450HX)")
    p.add_argument("--patience", type=int,   default=15,
                   help="Early stopping patience")
    p.add_argument("--lr0",      type=float, default=0.01)
    p.add_argument("--lrf",      type=float, default=0.001,
                   help="Final learning rate (as fraction of lr0)")
    p.add_argument("--name",     default="civicsense_v1",
                   help="Experiment name")
    p.add_argument("--resume",   action="store_true",
                   help="Resume training from last checkpoint")
    p.add_argument("--skip-clean", action="store_true",
                   help="Skip dataset cleaning (use if already cleaned)")
    p.add_argument("--no-amp",   action="store_true",
                   help="Disable AMP / mixed precision (not recommended on RTX 3050)")
    return p.parse_args()


# ───────────────────────────────────────────────────────────────────────────
# Main
# ───────────────────────────────────────────────────────────────────────────
def main() -> None:
    args = parse_args()

    # ── Pre-checks ────────────────────────────────────────────────────────
    if not DATASET_YAML.exists():
        log.error("dataset.yaml not found: %s", DATASET_YAML)
        sys.exit(1)

    # ── Auto clean dataset first (unless skipped) ─────────────────────────
    if not args.resume and not args.skip_clean:
        log.info("Running dataset cleaning before training…")
        clean_script = Path(__file__).parent / "clean_dataset.py"
        if clean_script.exists():
            result = subprocess.run(
                [sys.executable, str(clean_script)],
                capture_output=False,
            )
            if result.returncode != 0:
                log.warning("Dataset cleaning exited with code %d — continuing anyway", result.returncode)
        else:
            log.warning("clean_dataset.py not found — skipping pre-clean")

    # ── Validate dataset has images ───────────────────────────────────────
    _validate_dataset()

    # ── GPU detection ─────────────────────────────────────────────────────
    device = _detect_gpu() if args.device == "auto" else args.device

    # ── VRAM headroom check ───────────────────────────────────────────────
    if device != "cpu":
        _check_vram_headroom(args.batch, args.imgsz)

    # ── Import Ultralytics ────────────────────────────────────────────────
    try:
        from ultralytics import YOLO  # type: ignore
    except ImportError:
        log.error("ultralytics not installed — run: pip install ultralytics")
        sys.exit(1)

    # ── Banner ────────────────────────────────────────────────────────────
    amp_enabled = not args.no_amp and device != "cpu"
    log.info("=" * 60)
    log.info("CivicSense AI — YOLOv8 Training (RTX 3050 Optimised)")
    log.info("  Base model  : %s",  args.model)
    log.info("  Epochs      : %d",  args.epochs)
    log.info("  Image size  : %d",  args.imgsz)
    log.info("  Batch size  : %d",  args.batch)
    log.info("  Device      : %s",  device)
    log.info("  AMP (fp16)  : %s",  "ON" if amp_enabled else "OFF")
    log.info("  Workers     : %d",  args.workers)
    log.info("  Early stop  : %d epochs", args.patience)
    log.info("  Experiment  : %s",  args.name)
    log.info("=" * 60)

    # ── Load model ────────────────────────────────────────────────────────
    model = YOLO(args.model)

    # ── Train ─────────────────────────────────────────────────────────────
    results = model.train(
        data      = str(DATASET_YAML),
        epochs    = args.epochs,
        imgsz     = args.imgsz,
        batch     = args.batch,
        device    = device,
        workers   = args.workers,
        patience  = args.patience,
        lr0       = args.lr0,
        lrf       = args.lrf,
        name      = args.name,
        project   = str(RUNS_DIR / "detect"),
        resume    = args.resume,

        # ── Mixed Precision (RTX 3050 key optimisation) ──────────────────
        amp       = amp_enabled,     # fp16 on GPU → 2× speed, ½ VRAM

        # ── RAM caching (16GB available on target machine) ───────────────
        cache     = True,            # Pin dataset in RAM after first epoch

        # ── Learning rate schedule ────────────────────────────────────────
        cos_lr    = True,            # Cosine annealing decay

        # ── Civic image augmentations ─────────────────────────────────────
        # Civic images are typically outdoor / street-level
        hsv_h     = 0.015,           # Slight hue shift (lighting variation)
        hsv_s     = 0.7,             # Saturation (overcast vs sunny)
        hsv_v     = 0.4,             # Brightness (time-of-day)
        flipud    = 0.0,             # No vertical flip (objects have gravity)
        fliplr    = 0.5,             # Horizontal flip OK
        mosaic    = 1.0,             # Mosaic augmentation
        mixup     = 0.1,             # MixUp
        copy_paste = 0.1,            # Copy-Paste (good for small objects)
        degrees   = 5.0,             # Slight rotation (camera tilt)
        translate = 0.1,             # Small translation
        scale     = 0.5,             # Scale variation

        # ── Pretrained backbone ───────────────────────────────────────────
        pretrained = True,

        # ── Output ────────────────────────────────────────────────────────
        verbose   = True,
        plots     = True,            # Save training curves / confusion matrix
    )

    log.info("Training complete!")

    # ── Copy weights ──────────────────────────────────────────────────────
    _copy_weights(args.name)

    # ── Quick evaluation summary ──────────────────────────────────────────
    try:
        box = results.results_dict
        print("\n" + "=" * 55)
        print("  CivicSense AI -- Training Final Metrics")
        print("=" * 55)
        for k in ("metrics/mAP50(B)", "metrics/mAP50-95(B)",
                  "metrics/precision(B)", "metrics/recall(B)"):
            if k in box:
                label = k.replace("metrics/", "").replace("(B)", "")
                print(f"  {label:<20} {box[k]:.4f}")
        print("=" * 55)
    except Exception:
        pass  # metrics may not be directly accessible from results object

    print(f"\n  Weights saved to: {WEIGHTS_DIR / 'best.pt'}")
    print(f"  Run evaluation  : python models/evaluate.py")
    print(f"  Run prediction  : python models/predict.py --image /path/to/img.jpg\n")


if __name__ == "__main__":
    main()
