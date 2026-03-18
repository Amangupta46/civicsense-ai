# pyre-ignore-all-errors
"""
CivicSense AI — Dataset Cleaning Pipeline
═══════════════════════════════════════════════════════════════════════════════

Tasks performed:
  1. Remove corrupted / unreadable images
  2. Remove images that have no matching label file
  3. Remove label files that have no matching image
  4. Remove duplicate images (MD5 content hash)
  5. Validate label file format (YOLO: class_id cx cy w h)
  6. Remove empty label files (no annotations)
  7. Check and report class distribution imbalance
  8. Print final dataset statistics

Usage:
    python models/clean_dataset.py
    python models/clean_dataset.py --dry-run        (preview, no deletions)
    python models/clean_dataset.py --split train    (only clean train split)
    python models/clean_dataset.py --fix-labels     (auto-clamp out-of-range coords)

After running:
    Dataset is clean and ready for training.
═══════════════════════════════════════════════════════════════════════════════
"""
import argparse
import hashlib
import logging
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

# ── Paths ─────────────────────────────────────────────────────────────────────
AI_DIR      = Path(__file__).resolve().parent.parent
DATASET_DIR = AI_DIR / "dataset"
IMG_ROOT    = DATASET_DIR / "images"
LBL_ROOT    = DATASET_DIR / "labels"

# Supported image extensions
IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}

# CivicSense class names (index == class_id in label files)
CLASS_NAMES = ["garbage", "pothole", "water_leak", "broken_streetlight"]
NUM_CLASSES  = len(CLASS_NAMES)

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("civicsense.clean")


# ═════════════════════════════════════════════════════════════════════════════
# Helpers
# ═════════════════════════════════════════════════════════════════════════════

def _md5(path: Path, chunk: int = 8192) -> str:
    """Return hex MD5 of a file (used for duplicate detection)."""
    h = hashlib.md5()
    with open(path, "rb") as f:
        while data := f.read(chunk):
            h.update(data)
    return h.hexdigest()


def _is_valid_image(path: Path) -> Tuple[bool, str]:
    """
    Try to open and verify the image with Pillow.
    Returns (valid, reason).
    """
    try:
        from PIL import Image, UnidentifiedImageError
        with Image.open(path) as img:
            img.verify()           # Checks for truncation / corruption
        return True, ""
    except Exception as exc:
        return False, str(exc)


def _parse_label(line: str) -> Optional[Tuple[int, float, float, float, float]]:
    """
    Parse a single YOLO label line.
    Returns (class_id, cx, cy, w, h) or None if malformed.
    """
    parts = line.strip().split()
    if len(parts) != 5:
        return None
    try:
        cls = int(parts[0])
        cx = float(parts[1])
        cy = float(parts[2])
        w = float(parts[3])
        h = float(parts[4])
        return cls, cx, cy, w, h
    except ValueError:
        return None


def _clamp_coords(line: str) -> str:
    """Clamp cx, cy, w, h to [0, 1]. Returns corrected line."""
    parts = line.strip().split()
    if len(parts) != 5:
        return line
    try:
        cls = int(parts[0])
        cx = max(0.0, min(1.0, float(parts[1])))
        cy = max(0.0, min(1.0, float(parts[2])))
        w = max(0.0, min(1.0, float(parts[3])))
        h = max(0.0, min(1.0, float(parts[4])))
        return f"{cls} {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}"
    except ValueError:
        return line


def _label_path(img_path: Path) -> Path:
    """Return the expected label .txt path for a given image path."""
    rel = img_path.relative_to(IMG_ROOT)
    return LBL_ROOT / rel.parent.name / (img_path.stem + ".txt")


# ═════════════════════════════════════════════════════════════════════════════
# Per-split cleaning
# ═════════════════════════════════════════════════════════════════════════════

class SplitStats:
    def __init__(self, split: str):
        self.split = split
        self.total_images    = 0
        self.corrupted       = 0
        self.no_label        = 0
        self.empty_label     = 0
        self.bad_format      = 0
        self.duplicates      = 0
        self.label_orphans   = 0
        self.coords_clamped  = 0
        self.class_counts: Counter = Counter()
        self.removed_files: List[Path] = []

    def summary(self) -> str:
        remaining = self.total_images - self.corrupted - self.no_label - self.duplicates
        lines = [
            f"\n  -- {self.split.upper()} Split ----------------------------------",
            f"  Total images      : {self.total_images}",
            f"  Corrupted removed : {self.corrupted}",
            f"  No label removed  : {self.no_label}",
            f"  Empty label removed:{self.empty_label}",
            f"  Duplicates removed: {self.duplicates}",
            f"  Bad format lines  : {self.bad_format}",
            f"  Orphan labels     : {self.label_orphans}",
            f"  Coords clamped    : {self.coords_clamped}",
            f"  [OK] Clean images : {remaining}",
            "  Class distribution:",
        ]
        total_ann = int(sum(self.class_counts.values()))
        for i, name in enumerate(CLASS_NAMES):
            count = self.class_counts.get(i, 0)
            pct = (count * 100.0) / total_ann if total_ann > 0 else 0.0
            bar = "#" * int(pct / 5)
            lines.append(f"    [{i}] {name:<22} {count:>5}  {pct:5.1f}%  {bar}")
        return "\n".join(lines)


def clean_split(
    split: str,
    dry_run: bool,
    fix_labels: bool,
) -> SplitStats:
    stats = SplitStats(split)

    img_dir = IMG_ROOT / split
    lbl_dir = LBL_ROOT / split

    if not img_dir.exists():
        log.warning("Image directory not found: %s — skipping", img_dir)
        return stats

    lbl_dir.mkdir(parents=True, exist_ok=True)

    images: List[Path] = [
        p for p in img_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMG_EXTS
    ]
    stats.total_images = len(images)
    log.info("[%s] Found %d image(s)", split, stats.total_images)

    seen_hashes: Dict[str, Path] = {}

    for img_path in sorted(images):

        # ── 1. Duplicate detection ─────────────────────────────────────────
        h = _md5(img_path)
        if h in seen_hashes:
            log.info("  DUPLICATE  %s  (same as %s)", img_path.name, seen_hashes[h].name)
            stats.duplicates += 1
            stats.removed_files.append(img_path)
            if not dry_run:
                img_path.unlink()
            continue
        seen_hashes[h] = img_path

        # ── 2. Corruption check ────────────────────────────────────────────
        valid, reason = _is_valid_image(img_path)
        if not valid:
            log.info("  CORRUPT    %s  — %s", img_path.name, reason)
            stats.corrupted += 1
            stats.removed_files.append(img_path)
            if not dry_run:
                img_path.unlink()
            continue

        # ── 3. Missing label ───────────────────────────────────────────────
        lbl_path = _label_path(img_path)
        if not lbl_path.exists():
            log.info("  NO LABEL   %s", img_path.name)
            stats.no_label += 1
            stats.removed_files.append(img_path)
            if not dry_run:
                img_path.unlink()
            continue

        # ── 4. Empty label ─────────────────────────────────────────────────
        raw_lines = lbl_path.read_text().strip().splitlines()
        if not raw_lines:
            log.info("  EMPTY LBL  %s", img_path.name)
            stats.empty_label += 1
            stats.removed_files.append(img_path)
            if not dry_run:
                img_path.unlink()
                lbl_path.unlink()
            continue

        # ── 5. Label format validation & clamping ─────────────────────────
        clean_lines = []
        for line in raw_lines:
            parsed = _parse_label(line)
            if parsed is None:
                log.debug("  BAD LINE   %s: '%s'", lbl_path.name, line.strip())
                stats.bad_format += 1
                continue

            cls_id, cx, cy, w, h = parsed

            # Out-of-range class id
            if cls_id >= NUM_CLASSES or cls_id < 0:
                log.debug("  BAD CLS    %s: class_id=%d", lbl_path.name, cls_id)
                stats.bad_format += 1
                continue

            # Clamp coordinates
            if any(v < 0 or v > 1 for v in (cx, cy, w, h)):
                stats.coords_clamped += 1
                if fix_labels:
                    line = _clamp_coords(line)

            clean_lines.append(line.strip())
            stats.class_counts[cls_id] += 1

        if not clean_lines:
            log.info("  ALL BAD    %s (all labels invalid after cleaning)", img_path.name)
            stats.removed_files.append(img_path)
            if not dry_run:
                img_path.unlink()
                lbl_path.unlink()
            continue

        # Write back corrected label if we changed anything
        if fix_labels and not dry_run:
            lbl_path.write_text("\n".join(clean_lines) + "\n")

    # ── 6. Orphan label files (label with no matching image) ────────────────
    if lbl_dir.exists():
        img_stems = {p.stem for p in img_dir.iterdir() if p.suffix.lower() in IMG_EXTS}
        for lbl_path in lbl_dir.glob("*.txt"):
            if lbl_path.stem not in img_stems:
                log.info("  ORPHAN LBL %s", lbl_path.name)
                stats.label_orphans += 1
                if not dry_run:
                    lbl_path.unlink()

    return stats


# ═════════════════════════════════════════════════════════════════════════════
# Class balance report
# ═════════════════════════════════════════════════════════════════════════════

def _imbalance_warning(stats: SplitStats) -> None:
    counts = [stats.class_counts.get(i, 0) for i in range(NUM_CLASSES)]
    total  = sum(counts)
    if total == 0:
        return
    max_c = max(counts)
    min_c = min(counts)
    if min_c == 0 or (max_c / min_c) > 5:
        log.warning(
            "[%s] Class imbalance detected! Ratio max/min = %.1f. "
            "Consider augmentation or additional data for under-represented classes.",
            stats.split,
            max_c / (min_c or 1),
        )


# ═════════════════════════════════════════════════════════════════════════════
# CLI
# ═════════════════════════════════════════════════════════════════════════════

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="CivicSense AI — Dataset cleaning & validation"
    )
    p.add_argument(
        "--split",
        choices=["train", "val", "both"],
        default="both",
        help="Which dataset split to clean (default: both)",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview what would be deleted without actually deleting anything",
    )
    p.add_argument(
        "--fix-labels",
        action="store_true",
        help="Auto-clamp out-of-range bbox coordinates (0–1) in label files",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()
    splits = ["train", "val"] if args.split == "both" else [args.split]

    if args.dry_run:
        log.info("DRY RUN MODE — no files will be deleted")

    # Check Pillow is available
    try:
        from PIL import Image  # noqa: F401
    except ImportError:
        log.error("Pillow not installed. Run: pip install Pillow")
        sys.exit(1)

    all_stats: List[SplitStats] = []
    for split in splits:
        log.info("Cleaning split: %s", split)
        stats = clean_split(split, dry_run=args.dry_run, fix_labels=args.fix_labels)
        _imbalance_warning(stats)
        all_stats.append(stats)

    # -- Final report ---------------------------------------------------------
    print("\n" + "=" * 55)
    print("  CivicSense AI -- Dataset Cleaning Report")
    if args.dry_run:
        print("  ** DRY RUN -- no files were actually deleted")
    print("=" * 55)

    total_removed = 0
    for stats in all_stats:
        print(stats.summary())
        total_removed += (
            stats.corrupted + stats.no_label +
            stats.empty_label + stats.duplicates
        )

    print("\n" + "-" * 55)
    print(f"  Total files removed : {total_removed}")
    if args.dry_run:
        print("  Re-run without --dry-run to apply changes.")
    else:
        print("  Dataset is ready for training!")
        print("  Next: python models/train.py")
    print("=" * 55 + "\n")


if __name__ == "__main__":
    main()
