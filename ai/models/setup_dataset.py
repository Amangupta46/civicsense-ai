# pyre-ignore-all-errors
"""
CivicSense AI — Dataset Download & Setup Helper
═══════════════════════════════════════════════════════════════════════════════

This script downloads sample / demo images from open public datasets so you
can do a quick hackathon demo without labelling your own data.

Currently supported sources:
  1. Roboflow public exports (via direct URL)
  2. Local folder import

Usage:
    python models/setup_dataset.py --source roboflow --url <export_url>
    python models/setup_dataset.py --source local --dir /path/to/images

For production, replace with your own labelled dataset.
Label format: YOLO .txt  (class_id cx cy w h — all normalised 0-1)

Class mapping in dataset.yaml:
    0: garbage
    1: pothole
    2: water_leak
    3: broken_streetlight
═══════════════════════════════════════════════════════════════════════════════
"""
import argparse
import logging
import os
import shutil
import sys
import zipfile
from pathlib import Path

log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s")

AI_DIR   = Path(__file__).resolve().parent.parent
DEST_IMG = AI_DIR / "dataset" / "images"
DEST_LBL = AI_DIR / "dataset" / "labels"


def _make_dirs() -> None:
    for split in ("train", "val"):
        (DEST_IMG / split).mkdir(parents=True, exist_ok=True)
        (DEST_LBL / split).mkdir(parents=True, exist_ok=True)
    log.info("Directory structure ready under %s", AI_DIR / "dataset")


def download_roboflow(url: str) -> None:
    """
    Download a Roboflow YOLOv8-format export zip and extract it.

    To get a URL:
      1. Go to https://roboflow.com/universe (search for 'pothole', 'garbage', etc.)
      2. Click Dataset → Download → YOLO v8 → Get Download Code
      3. Copy the URL from the code snippet.
    """
    try:
        import urllib.request
    except ImportError:
        log.error("urllib not available")
        sys.exit(1)

    _make_dirs()
    tmp_zip = AI_DIR / "dataset" / "_download.zip"

    log.info("Downloading from %s ...", url)
    urllib.request.urlretrieve(url, tmp_zip)
    log.info("Extracting ...")

    with zipfile.ZipFile(tmp_zip, "r") as z:
        z.extractall(AI_DIR / "dataset" / "_extracted")

    tmp_zip.unlink()

    # Roboflow zips have a nested structure — flatten it
    extracted = AI_DIR / "dataset" / "_extracted"
    for split in ("train", "val"):
        for sub, dest in (("images", DEST_IMG), ("labels", DEST_LBL)):
            src = extracted / split / sub
            if src.exists():
                for f in src.iterdir():
                    shutil.copy2(f, dest / split / f.name)

    shutil.rmtree(extracted, ignore_errors=True)
    log.info("Dataset extracted into %s", AI_DIR / "dataset")


def import_local(source_dir: str) -> None:
    """
    Copy images + labels from a local folder into the dataset structure.

    Expected layout of source_dir:
        images/train/*.jpg
        images/val/*.jpg
        labels/train/*.txt
        labels/val/*.txt
    """
    _make_dirs()
    src = Path(source_dir)
    if not src.exists():
        log.error("Source directory not found: %s", src)
        sys.exit(1)

    count = 0
    for split in ("train", "val"):
        for sub, dest in (("images", DEST_IMG), ("labels", DEST_LBL)):
            src_sub = src / sub / split
            if src_sub.exists():
                for f in src_sub.iterdir():
                    shutil.copy2(f, dest / split / f.name)
                    count += 1

    log.info("Imported %d files from %s", count, src)


def print_status() -> None:
    print("\n  Dataset Status")
    print("  " + "─" * 38)
    for split in ("train", "val"):
        imgs = list((DEST_IMG / split).glob("*")) if (DEST_IMG / split).exists() else []
        lbls = list((DEST_LBL / split).glob("*.txt")) if (DEST_LBL / split).exists() else []
        print(f"  {split:<6} images: {len(imgs):>5}   labels: {len(lbls):>5}")
    print()


def main() -> None:
    p = argparse.ArgumentParser(description="CivicSense AI — Dataset Setup")
    p.add_argument("--source", choices=["roboflow", "local", "status"],
                   default="status")
    p.add_argument("--url", help="Roboflow export URL")
    p.add_argument("--dir", help="Local source directory")
    args = p.parse_args()

    if args.source == "roboflow":
        if not args.url:
            log.error("--url is required for --source roboflow")
            sys.exit(1)
        download_roboflow(args.url)
    elif args.source == "local":
        if not args.dir:
            log.error("--dir is required for --source local")
            sys.exit(1)
        import_local(args.dir)

    print_status()


if __name__ == "__main__":
    main()
