# pyre-ignore-all-errors
"""
CivicSense AI -- Automated Dataset Downloader (Step 1 + 2)
===============================================================================

Downloads curated civic issue datasets from Roboflow Universe and merges
them into the unified YOLO-format dataset structure under ai/dataset/.

Sources:
  - Roboflow Universe (programmatic via roboflow SDK)
  - Kaggle       (instructions printed; requires kaggle CLI setup)
  - Open Images  (instructions printed; optional)

Curated Roboflow datasets (known-good at time of writing):
  - garbage-detection-1kayj  (garbage, graffiti, streetlight)
  - pothole-detection         (pothole)
  - waste-detection           (garbage)

Usage:
    # Interactive (will prompt for API key if not set):
    python models/download_dataset.py

    # With API key flag:
    python models/download_dataset.py --api-key YOUR_ROBOFLOW_KEY

    # Dry-run (print plan without downloading):
    python models/download_dataset.py --dry-run

    # Add a specific Roboflow project:
    python models/download_dataset.py --project workspace/project-name/version

Getting a free Roboflow API key:
    1. Go to https://app.roboflow.com
    2. Create a free account
    3. Settings -> Roboflow API -> Copy your Private API Key

Getting the project URL:
    1. Browse https://universe.roboflow.com
    2. Search "pothole detection" or "garbage detection"
    3. Click dataset -> Download -> YOLOv8 format -> "Show download code"
    4. Copy workspace/project/version from the code snippet
===============================================================================
"""
from __future__ import annotations

import argparse
import logging
import os
import shutil
import sys
import yaml
from pathlib import Path
from typing import List, NamedTuple, Optional

AI_DIR      = Path(__file__).resolve().parent.parent
DATASET_DIR = AI_DIR / "dataset"
IMG_ROOT    = DATASET_DIR / "images"
LBL_ROOT    = DATASET_DIR / "labels"
YAML_PATH   = DATASET_DIR / "dataset.yaml"
TMP_DIR     = DATASET_DIR / "_tmp_downloads"

# Supported image extensions
IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("civicsense.download")

# ─────────────────────────────────────────────────────────────────────────────
# Curated dataset registry
# ─────────────────────────────────────────────────────────────────────────────
class RFDataset(NamedTuple):
    workspace: str
    project:   str
    version:   int
    label:     str          # human description

CURATED_DATASETS: List[RFDataset] = [
    # Combined civic issues dataset (~4500 images, 11 classes)
    RFDataset("conversion-wlcms",   "garbage-detection-1kayj", 1,
              "Civic Issues (garbage, graffiti, potholes, streetlight)"),
    # Pothole-specific dataset (~2800 images)
    RFDataset("model-training-6ezyd", "pothole-detection-9uyrx", 1,
              "Pothole Detection"),
    # Garbage / waste detection (~2000 images)
    RFDataset("firatus",             "garbage-detection-gsog0", 1,
              "Garbage / Waste Detection"),
]

# CivicSense canonical class mapping
# Maps raw Roboflow class names -> our 4 classes
CLASS_MAP = {
    "garbage":            "garbage",
    "trash":              "garbage",
    "waste":              "garbage",
    "litter":             "garbage",
    "rubbish":            "garbage",
    "GARBAGE":            "garbage",
    "pothole":            "pothole",
    "POTHOLES":           "pothole",
    "road_damage":        "pothole",
    "crack":              "pothole",
    "water_leak":         "water_leak",
    "water":              "water_leak",
    "flood":              "water_leak",
    "waterlogging":       "water_leak",
    "broken_streetlight": "broken_streetlight",
    "BAD_STREETLIGHT":    "broken_streetlight",
    "streetlight":        "broken_streetlight",
    "broken_light":       "broken_streetlight",
}

# Class index -> name
CLASSES = ["garbage", "pothole", "water_leak", "broken_streetlight"]
CLASS_INDEX = {name: i for i, name in enumerate(CLASSES)}


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────
def _make_dirs() -> None:
    for split in ("train", "val"):
        (IMG_ROOT / split).mkdir(parents=True, exist_ok=True)
        (LBL_ROOT / split).mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)


def _count_images(split: str) -> int:
    d = IMG_ROOT / split
    if not d.exists():
        return 0
    return sum(1 for p in d.iterdir() if p.suffix.lower() in IMG_EXTS)


def _write_yaml() -> None:
    data = {
        "path":  str(DATASET_DIR),
        "train": "images/train",
        "val":   "images/val",
        "nc":    len(CLASSES),
        "names": {i: name for i, name in enumerate(CLASSES)},
    }
    YAML_PATH.write_text(yaml.dump(data, default_flow_style=False))
    log.info("dataset.yaml written to %s", YAML_PATH)


def _remap_label_file(src: Path, dst: Path, name_map: dict) -> int:
    """
    Remap class IDs from a downloaded dataset to CivicSense IDs.
    name_map: {original_class_name: new_class_id}
    Returns number of annotations remapped.
    """
    count = 0
    out_lines = []
    for line in src.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.strip().split()
        if len(parts) != 5:
            continue
        try:
            old_id = int(parts[0])
        except ValueError:
            continue
        if old_id not in name_map:
            continue   # class not in our 4 classes
        new_id = name_map[old_id]
        out_lines.append(f"{new_id} {' '.join(parts[1:])}")
        count += 1
    if out_lines:
        dst.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    return count


def _merge_from_dir(
    src_img_dir: Path,
    src_lbl_dir: Path,
    name_map: dict,
    split: str,
    prefix: str,
) -> tuple[int, int]:
    """Copy + remap images and labels into our dataset structure."""
    dst_img = IMG_ROOT / split
    dst_lbl = LBL_ROOT / split
    n_img = n_ann = 0

    for img_path in sorted(src_img_dir.iterdir()):
        if img_path.suffix.lower() not in IMG_EXTS:
            continue
        lbl_path = src_lbl_dir / (img_path.stem + ".txt")
        if not lbl_path.exists():
            continue

        dst_stem  = f"{prefix}_{img_path.stem}"
        dst_img_p = dst_img / (dst_stem + img_path.suffix)
        dst_lbl_p = dst_lbl / (dst_stem + ".txt")

        shutil.copy2(img_path, dst_img_p)
        n_ann += _remap_label_file(lbl_path, dst_lbl_p, name_map)
        n_img += 1

    return n_img, n_ann


# ─────────────────────────────────────────────────────────────────────────────
# Roboflow downloader
# ─────────────────────────────────────────────────────────────────────────────
def _roboflow_download(
    ds: RFDataset,
    api_key: str,
    dry_run: bool,
) -> Optional[Path]:
    """
    Download a single Roboflow dataset in YOLOv8 format.
    Returns the local path of the downloaded dataset, or None on failure.
    """
    log.info("  Downloading: %s/%s v%d", ds.workspace, ds.project, ds.version)
    log.info("  Description: %s", ds.label)

    if dry_run:
        log.info("  [DRY RUN] Would download to %s/%s", TMP_DIR, ds.project)
        return None

    try:
        import roboflow
    except ImportError:
        log.error("  roboflow SDK not installed. Run: pip install roboflow")
        return None

    try:
        rf = roboflow.Roboflow(api_key=api_key)
        project = rf.workspace(ds.workspace).project(ds.project)
        dataset = project.version(ds.version).download(
            "yolov8",
            location=str(TMP_DIR / ds.project),
            overwrite=False,
        )
        return Path(dataset.location)
    except Exception as exc:
        log.error("  Failed to download %s: %s", ds.project, exc)
        return None


def _build_name_map(classes_yaml_path: Path) -> dict:
    """
    Build a mapping: {original_class_id -> civicsense_class_id}
    based on the names: [] in the downloaded dataset.yaml.
    Classes not recognized are skipped (not added to our dataset).
    """
    try:
        with open(classes_yaml_path) as f:
            data = yaml.safe_load(f)
        raw_names = data.get("names", [])
        if isinstance(raw_names, dict):
            raw_names = [raw_names[i] for i in sorted(raw_names)]
    except Exception:
        return {}

    name_map = {}
    for old_id, raw_name in enumerate(raw_names):
        canonical = CLASS_MAP.get(raw_name) or CLASS_MAP.get(raw_name.lower())
        if canonical and canonical in CLASS_INDEX:
            name_map[old_id] = CLASS_INDEX[canonical]
            log.info("    Class map: [%d] '%s' -> [%d] '%s'",
                     old_id, raw_name, CLASS_INDEX[canonical], canonical)
    return name_map


def _process_downloaded(ds_path: Path, prefix: str) -> dict:
    """
    Walk a downloaded Roboflow dataset and merge into our structure.
    Returns: {"train": n_imgs, "val": n_imgs}
    """
    # Roboflow download layout: <project>/{train,valid}/{images,labels}/
    stats = {}
    for rf_split, our_split in (("train", "train"), ("valid", "val"), ("val", "val")):
        split_dir = ds_path / rf_split
        if not split_dir.exists():
            continue

        img_dir = split_dir / "images"
        lbl_dir = split_dir / "labels"
        if not img_dir.exists():
            img_dir = split_dir          # some exports flatten the structure
            lbl_dir = split_dir

        yaml_path = ds_path / "data.yaml"
        if not yaml_path.exists():
            yaml_path = ds_path / "dataset.yaml"

        name_map = _build_name_map(yaml_path)
        if not name_map:
            log.warning("  No recognized classes found in %s", yaml_path)
            continue

        n_img, n_ann = _merge_from_dir(img_dir, lbl_dir, name_map, our_split, prefix)
        stats[our_split] = stats.get(our_split, 0) + n_img
        log.info("  [%s] merged %d images, %d annotations", our_split, n_img, n_ann)

    return stats


# ─────────────────────────────────────────────────────────────────────────────
# Public download function
# ─────────────────────────────────────────────────────────────────────────────
def download_datasets(
    api_key: str,
    extra_projects: Optional[List[str]] = None,
    dry_run: bool = False,
    skip_existing: bool = True,
) -> None:
    """
    Main download orchestrator.
    Downloads curated + any extra projects, merges into ai/dataset/.
    """
    _make_dirs()

    already = _count_images("train")
    if already > 0 and skip_existing:
        log.info("Dataset already has %d training images. Use --force to re-download.", already)
        _write_yaml()
        return

    datasets = list(CURATED_DATASETS)

    # Parse extra project args (format: workspace/project/version)
    if extra_projects:
        for spec in extra_projects:
            parts = spec.split("/")
            if len(parts) == 3:
                try:
                    datasets.append(RFDataset(parts[0], parts[1], int(parts[2]),
                                              f"Custom: {spec}"))
                except ValueError:
                    log.warning("Invalid project spec '%s' — expected workspace/project/version", spec)
            else:
                log.warning("Invalid project spec '%s' — expected workspace/project/version", spec)

    total_train = total_val = 0

    log.info("=" * 55)
    log.info("CivicSense AI -- Dataset Download Plan")
    log.info("  %d datasets queued", len(datasets))
    log.info("  Target directory: %s", DATASET_DIR)
    log.info("=" * 55)

    for ds in datasets:
        log.info("")
        log.info("[%d/%d] %s", datasets.index(ds) + 1, len(datasets), ds.label)
        ds_path = _roboflow_download(ds, api_key, dry_run)
        if ds_path is None:
            continue
        prefix = ds.project.replace("-", "_")[:20]
        stats = _process_downloaded(ds_path, prefix)
        total_train += stats.get("train", 0)
        total_val   += stats.get("val", 0)

    if not dry_run:
        _write_yaml()

        # Cleanup temp
        if TMP_DIR.exists():
            shutil.rmtree(TMP_DIR)
            log.info("Cleaned up temp downloads")

    # ── Final stats ──────────────────────────────────────────────────────────
    print("\n" + "=" * 55)
    print("  CivicSense AI -- Dataset Download Complete")
    print("=" * 55)
    if dry_run:
        print("  ** DRY RUN -- nothing was downloaded")
    else:
        print(f"  Training images : {total_train}")
        print(f"  Val images      : {total_val}")
        print(f"  Total           : {total_train + total_val}")
        target_min, target_max = 3000, 6000
        if total_train < target_min:
            print(f"  NOTE: Only {total_train} images (<{target_min} target).")
            print("  Consider adding more datasets with --project workspace/project/version")
        elif total_train > target_max:
            print(f"  NOTE: {total_train} images (>{target_max} target).")
            print("  Consider sampling to speed up training.")
        else:
            print(f"  [OK] Dataset size is within target ({target_min}-{target_max} images)")
        print(f"\n  Next step: python models/clean_dataset.py --fix-labels")
    print("=" * 55 + "\n")


# ─────────────────────────────────────────────────────────────────────────────
# Kaggle + Open Images instructions (printed, not automated)
# ─────────────────────────────────────────────────────────────────────────────
def print_kaggle_instructions() -> None:
    print("""
  Kaggle Datasets (manual setup required):
  -----------------------------------------
  1. Install kaggle CLI:  pip install kaggle
  2. Get API token from:  https://www.kaggle.com/account
  3. Place kaggle.json in ~/.kaggle/kaggle.json
  4. Download civic datasets:

     kaggle datasets download -d sovitrath/road-damage-dataset
     kaggle datasets download -d sachinpatel21/pothole-image-dataset
     kaggle datasets download -d asdasdasasdas/garbage-classification

  5. Unzip and convert to YOLO format, then run:
     python models/setup_dataset.py --source local --dir /path/to/extracted

  Open Images (via fiftyone):
  -----------------------------------------
  pip install fiftyone
  python -c "
  import fiftyone.zoo as foz
  ds = foz.load_zoo_dataset('open-images-v7', split='train',
       label_types=['detections'],
       classes=['Waste_container', 'Garbage_truck'])
  ds.export('dataset/oi_export', dataset_type=foz.types.YOLOv5Dataset)
  "
""")


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="CivicSense AI -- Automated dataset download from Roboflow"
    )
    p.add_argument("--api-key", default=os.environ.get("ROBOFLOW_API_KEY", ""),
                   help="Roboflow private API key (or set env ROBOFLOW_API_KEY)")
    p.add_argument("--project", action="append", dest="projects",
                   metavar="workspace/project/version",
                   help="Additional Roboflow project to download (repeatable)")
    p.add_argument("--dry-run", action="store_true",
                   help="Print the download plan without actually downloading")
    p.add_argument("--force", action="store_true",
                   help="Re-download even if images already exist")
    p.add_argument("--kaggle-help", action="store_true",
                   help="Print instructions for downloading from Kaggle")
    return p.parse_args()


def main() -> None:
    args = parse_args()

    if args.kaggle_help:
        print_kaggle_instructions()
        return

    api_key = args.api_key
    if not api_key and not args.dry_run:
        print("\n  Roboflow API key not found.")
        print("  Set it with:  --api-key YOUR_KEY")
        print("  Or set env:   set ROBOFLOW_API_KEY=YOUR_KEY")
        print("\n  Get a free key at: https://app.roboflow.com -> Settings -> API")
        print("\n  Running in --dry-run mode to show the download plan:\n")
        args.dry_run = True

    download_datasets(
        api_key=api_key,
        extra_projects=args.projects,
        dry_run=args.dry_run,
        skip_existing=not args.force,
    )


if __name__ == "__main__":
    main()
