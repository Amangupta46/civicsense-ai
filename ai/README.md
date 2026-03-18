# CivicSense AI — AI Module

YOLOv8-based civic issue detection system, designed for hackathon-speed deployment.

---

## Directory Structure

```
ai/
├── dataset/
│   ├── dataset.yaml          ← YOLO dataset config (4 classes)
│   ├── images/
│   │   ├── train/            ← Place training images here (.jpg/.png)
│   │   └── val/              ← Place validation images here
│   └── labels/
│       ├── train/            ← YOLO .txt label files (same stem as image)
│       └── val/
│
├── models/
│   ├── predict.py            ← Inference engine (CivicPredictor + predict_issue)
│   ├── train.py              ← Training script (CLI)
│   ├── evaluate.py           ← Evaluation script (mAP, Precision, Recall)
│   └── setup_dataset.py      ← Dataset download / import helper
│
├── weights/
│   └── best.pt               ← Trained weights (copied here after training)
│
├── runs/                     ← Ultralytics training output (auto-created)
└── requirements.txt
```

---

## Quick Start

### 1. Install dependencies

```bash
cd ai
pip install -r requirements.txt
```

### 2. Prepare a dataset (one of three options)

**Option A — Roboflow (fastest for hackathon)**
```bash
# Find a civic dataset at https://universe.roboflow.com
# Search: "pothole detection" or "garbage detection" → Download → YOLOv8 format
python models/setup_dataset.py --source roboflow --url <your_export_url>
```

**Option B — Label your own images**
```
Folder layout:
  ai/dataset/images/train/*.jpg
  ai/dataset/labels/train/*.txt   ← YOLO format

Label file format (one object per line):
  <class_id> <cx> <cy> <w> <h>    (values normalised 0–1)

Class IDs:
  0 = garbage
  1 = pothole
  2 = water_leak
  3 = broken_streetlight
```

**Option C — Use mock mode (skip training)**
> The FastAPI backend automatically falls back to deterministic mock predictions when `weights/best.pt` is absent. No training needed for a demo.

### 3. Train the model

```bash
# From the project root
cd ai
python models/train.py

# With custom parameters
python models/train.py --epochs 100 --batch 8 --device cpu
python models/train.py --epochs 50  --batch 16 --device 0    # GPU
```

Training saves best weights to `ai/weights/best.pt`.

### 4. Evaluate

```bash
python models/evaluate.py
```

Output:
```
  mAP@50      : 0.8740
  mAP@50-95   : 0.6120
  Precision   : 0.9100
  Recall      : 0.8350
```

### 5. Run a single prediction

```bash
python models/predict.py --image /path/to/pothole.jpg
python models/predict.py --image /path/to/garbage.jpg --json   # raw JSON output
```

---

## Classes

| ID | Class | Description |
|----|-------|-------------|
| 0 | `garbage` | Waste / litter / illegal dumping |
| 1 | `pothole` | Road surface damage |
| 2 | `water_leak` | Water pipe leak / waterlogging |
| 3 | `broken_streetlight` | Non-functional street lighting |

---

## Severity Logic

| Confidence | Severity |
|-----------|----------|
| ≥ 0.85 | `high` |
| 0.60 – 0.84 | `medium` |
| < 0.60 | `low` |

---

## FastAPI Integration

The backend `app/services/ai_service.py` automatically discovers and loads `CivicPredictor` from this module. The path resolution works like this:

```
backend/app/services/ai_service.py
  └── sys.path ← adds ../../ai/
       └── from models.predict import CivicPredictor
```

**Endpoints powered by this module:**

| Endpoint | Description |
|----------|-------------|
| `POST /ai/analyze` | Upload image → detect → return JSON (no DB save) |
| `POST /issues/report` | Upload image → detect → save to PostgreSQL |
| `GET  /ai/status` | Returns `loaded` or `mock` |

**Example call from Next.js frontend:**
```ts
const form = new FormData()
form.append('image', file)

const res = await fetch(`${API_URL}/ai/analyze`, {
  method: 'POST',
  body: form,
})
const result = await res.json()
// {
//   "issue_type": "pothole",
//   "severity": "medium",
//   "confidence": 0.74,
//   "bbox": [120, 85, 430, 310],
//   "num_detections": 2,
//   "mock": false
// }
```

---

## Performance Tips

| Tip | Impact |
|-----|--------|
| Use `yolov8n.pt` for hackathon | Tiny model, ~30ms CPU inference |
| Use `yolov8s.pt` for better accuracy | Small model, ~60ms |
| Set `--device 0` if GPU available | 5–10× faster inference |
| Model is loaded once at startup | Zero per-request load cost |
| `torch.no_grad()` in predict.py | Reduces memory + latency |

---

## Mock Mode

When `weights/best.pt` is **absent**, the system runs in **mock mode**:
- Returns deterministic predictions based on image content hash
- Same image always returns the same result (reproducible demos)
- `"mock": true` in the response

This means you can run a full demo **without training a model**.
