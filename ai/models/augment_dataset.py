# pyre-ignore-all-errors
"""
CivicSense AI -- Dataset Balancing & Augmentation (Step 4)
===============================================================================

Analyses class distribution in the training split and oversamples
under-represented classes using offline augmentation via albumentations.

Augmentations applied:
  - Horizontal flip
  - Random brightness / contrast
  - Random scale (zoom in/out)
  - Gaussian blur
  - Small rotation (+/- 10 deg)
  - CLAHE (adaptive histogram equalisation for outdoor images)

Target: every class reaches at least BALANCE_RATIO * max_class_count images.

Usage:
    python models/augment_dataset.py
    python models/augment_dataset.py --ratio 0.5   (less aggressive)
    python models/augment_dataset.py --dry-run      (analysis only, no files written)
    python models/augment_dataset.py --max-aug 5    (max augmented copies per image)
===============================================================================
"""
from __future__ import annotations

import argparse
import logging
import random
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Tuple

AI_DIR      = Path(__file__).resolve().parent.parent
IMG_ROOT    = AI_DIR / "dataset" / "images"
LBL_ROOT    = AI_DIR / "dataset" / "labels"

CLASSES     = ["garbage", "pothole", "water_leak", "broken_streetlight"]
IMG_EXTS    = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("civicsense.augment")


# ─────────────────────────────────────────────────────────────────────────────
# Dataset analysis
# ─────────────────────────────────────────────────────────────────────────────
def analyse_split(split: str):
    """Return Counter of {class_id: annotation_count} for a split."""
    lbl_dir = LBL_ROOT / split
    counts = Counter()  # type: ignore
    if not lbl_dir.exists():
        return counts
    for lbl_path in lbl_dir.glob("*.txt"):
        for line in lbl_path.read_text(errors="ignore").splitlines():
            parts = line.strip().split()
            if len(parts) >= 1:
                try:
                    counts[int(parts[0])] += 1
                except ValueError:
                    pass
    return counts


def analyse_images_by_class(split: str):
    """Return {class_id: [image_paths]} for images containing that class."""
    img_dir = IMG_ROOT / split
    lbl_dir = LBL_ROOT / split
    by_class = {i: [] for i in range(len(CLASSES))}  # type: ignore

    if not img_dir.exists():
        return by_class

    for img_path in img_dir.iterdir():
        if img_path.suffix.lower() not in IMG_EXTS:
            continue
        lbl_path = lbl_dir / (img_path.stem + ".txt")
        if not lbl_path.exists():
            continue
        seen = set()
        for line in lbl_path.read_text(errors="ignore").splitlines():
            parts = line.strip().split()
            if len(parts) >= 1:
                try:
                    cls = int(parts[0])
                    seen.add(cls)
                except ValueError:
                    pass
        for cls in seen:
            if cls in by_class:
                by_class[cls].append(img_path)

    return by_class


def print_distribution(split: str, counts) -> None:
    total: int = int(sum(counts.values()))
    print(f"\n  -- {split.upper()} class distribution --")
    for i, name in enumerate(CLASSES):
        count: int = int(counts.get(i, 0))
        pct: float = count / total * 100 if total else 0.0
        bar: str = "#" * int(pct / 3)
        print(f"    [{i}] {name:<22} {count:>5}  {pct:5.1f}%  {bar}")
    print(f"    Total annotations: {total}")


# ─────────────────────────────────────────────────────────────────────────────
# Albumentations pipeline
# ─────────────────────────────────────────────────────────────────────────────
def _build_augmenter():
    """Build and return the albumentations transform pipeline."""
    try:
        import albumentations as A  # type: ignore
    except ImportError:
        log.error("albumentations not installed. Run: pip install albumentations")
        sys.exit(1)

    return A.Compose(
        [
            A.HorizontalFlip(p=0.5),
            A.RandomBrightnessContrast(
                brightness_limit=0.3,
                contrast_limit=0.3,
                p=0.7,
            ),
            A.RandomScale(scale_limit=0.3, p=0.5),
            A.GaussianBlur(blur_limit=(3, 7), p=0.3),
            A.Rotate(limit=10, border_mode=0, p=0.4),
            A.CLAHE(clip_limit=4.0, p=0.3),
            A.HueSaturationValue(
                hue_shift_limit=10,
                sat_shift_limit=30,
                val_shift_limit=20,
                p=0.4,
            ),
        ],
        bbox_params=A.BboxParams(
            format="yolo",
            label_fields=["class_labels"],
            min_visibility=0.3,
            clip=True,
        ),
    )


# ─────────────────────────────────────────────────────────────────────────────
# Single-image augmentation
# ─────────────────────────────────────────────────────────────────────────────
def _load_yolo_labels(lbl_path: Path) -> Tuple[List[int], List[List[float]]]:
    """Parse YOLO label file -> (class_ids, bboxes)."""
    class_ids: List[int] = []
    bboxes: List[List[float]] = []
    for line in lbl_path.read_text(errors="ignore").splitlines():
        parts: List[str] = line.strip().split()
        if len(parts) != 5:
            continue
        try:
            cls: int  = int(parts[0])
            bbox = [float(parts[i]) for i in range(1, len(parts))]
            class_ids.append(cls)
            bboxes.append(bbox)
        except ValueError:
            continue
    return class_ids, bboxes


def _augment_one(
    img_path: Path,
    lbl_dir_src: Path,
    img_dir_dst: Path,
    lbl_dir_dst: Path,
    transform,
    aug_index: int,
) -> bool:
    """
    Apply augmentation to one image+label pair and save the result.
    Returns True on success.
    """
    try:
        from PIL import Image  # type: ignore
        import numpy as np  # type: ignore
    except ImportError:
        log.error("Pillow/numpy not installed. Run: pip install Pillow numpy")
        return False

    lbl_path = lbl_dir_src / (img_path.stem + ".txt")
    if not lbl_path.exists():
        return False

    class_ids, bboxes = _load_yolo_labels(lbl_path)
    if not bboxes:
        return False

    try:
        with Image.open(img_path) as pil_img:
            img_np = np.array(pil_img.convert("RGB"))
    except Exception as exc:
        log.debug("Could not open %s: %s", img_path, exc)
        return False

    try:
        result = transform(image=img_np, bboxes=bboxes, class_labels=class_ids)
    except Exception as exc:
        log.debug("Augmentation failed for %s: %s", img_path.name, exc)
        return False

    if not result["bboxes"]:
        return False   # all bboxes were removed by crop/scale

    # Write augmented image
    aug_stem = f"aug{aug_index:04d}_{img_path.stem}"
    dst_img  = img_dir_dst / (aug_stem + ".jpg")
    dst_lbl  = lbl_dir_dst / (aug_stem + ".txt")

    try:
        from PIL import Image as PILImage  # type: ignore
        PILImage.fromarray(result["image"]).save(dst_img, "JPEG", quality=90)
    except Exception as exc:
        log.debug("Could not save %s: %s", dst_img, exc)
        return False

    # Write augmented labels
    lines = []
    for cls_id, bbox in zip(result["class_labels"], result["bboxes"]):
        cx, cy, w, h = [max(0.0, min(1.0, v)) for v in bbox]
        if w > 0.001 and h > 0.001:
            lines.append(f"{cls_id} {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}")

    if not lines:
        dst_img.unlink(missing_ok=True)
        return False

    dst_lbl.write_text("\n".join(lines) + "\n")
    return True


# ─────────────────────────────────────────────────────────────────────────────
# Main balancing logic
# ─────────────────────────────────────────────────────────────────────────────
def balance_and_augment(
    split: str = "train",
    balance_ratio: float = 0.6,
    max_aug_per_image: int = 8,
    dry_run: bool = False,
) -> None:
    """
    For each under-represented class, generate augmented images
    until it reaches at least `balance_ratio` * max_class_count.

    Args:
        split:              Dataset split to balance (usually 'train').
        balance_ratio:      Target = ratio * max_count. E.g. 0.6 = 60% of dominant class.
        max_aug_per_image:  Hard cap on synthetic copies per source image.
        dry_run:            Print plan without writing files.
    """
    img_dir = IMG_ROOT / split
    lbl_dir = LBL_ROOT / split

    if not img_dir.exists():
        log.error("Image directory not found: %s", img_dir)
        return

    counts   = analyse_split(split)
    by_class = analyse_images_by_class(split)

    print_distribution(split, counts)

    if not counts:
        log.warning("No annotations found in %s — skipping augmentation", split)
        return

    max_count = max(counts.values())
    target    = int(max_count * balance_ratio)

    log.info("Max class count   : %d", max_count)
    log.info("Balance ratio     : %.1f", balance_ratio)
    log.info("Target per class  : %d annotations", target)

    needs_aug = {
        cls_id: max(0, target - counts.get(cls_id, 0))
        for cls_id in range(len(CLASSES))
        if counts.get(cls_id, 0) < target
    }

    if not needs_aug:
        log.info("[%s] Classes are already balanced. No augmentation needed.", split)
        return

    log.info("Classes needing augmentation:")
    for cls_id, need in needs_aug.items():
        log.info("  [%d] %-22s  current=%-5d need=%d more",
                 cls_id, CLASSES[cls_id], counts.get(cls_id, 0), need)

    if dry_run:
        log.info("[DRY RUN] Would generate augmented images. Run without --dry-run to apply.")
        return

    transform = _build_augmenter()
    aug_counter = 0

    for cls_id, needed_count in needs_aug.items():
        source_images = by_class.get(cls_id, [])
        if not source_images:
            log.warning("  No source images for class %d (%s) — cannot augment",
                        cls_id, CLASSES[cls_id])
            continue

        generated = 0
        attempts  = 0
        rng       = random.Random(cls_id * 42)

        while generated < needed_count:  # type: ignore
            img_path = rng.choice(source_images)
            success  = _augment_one(
                img_path, lbl_dir, img_dir, lbl_dir,
                transform, aug_counter,
            )
            aug_counter += 1  # type: ignore
            attempts    += 1  # type: ignore
            if success:
                generated += 1  # type: ignore

            # Safety: avoid infinite loops if source pool is tiny
            if attempts > needed_count * max_aug_per_image * 2:  # type: ignore
                log.warning("  Hit max attempts for class %d — stopping early", cls_id)
                break

        log.info("  [%d] %-22s  generated %d augmented images",
                 cls_id, CLASSES[cls_id], generated)

    print("\n" + "=" * 55)
    print("  Augmentation complete")
    print(f"  New augmented images: {aug_counter}")
    print("  Re-checking distribution:")
    final_counts = analyse_split(split)
    print_distribution(split, final_counts)
    print("=" * 55 + "\n")


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="CivicSense AI -- Dataset class balancing via augmentation"
    )
    p.add_argument("--split",   default="train", choices=["train", "val"])
    p.add_argument("--ratio",   type=float, default=0.6,
                   help="Target ratio vs. dominant class (default 0.6 = 60%%)")
    p.add_argument("--max-aug", type=int,   default=8,
                   help="Max augmented copies per source image")
    p.add_argument("--dry-run", action="store_true",
                   help="Analyse only, do not generate files")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    balance_and_augment(
        split=args.split,
        balance_ratio=args.ratio,
        max_aug_per_image=args.max_aug,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
