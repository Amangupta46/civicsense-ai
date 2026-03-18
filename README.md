# 🚀 CivicSense AI

An AI-powered smart city solution that detects and reports real-world civic issues like potholes, garbage, and infrastructure damage using computer vision.

---

## 🌍 Problem Statement

Urban areas face persistent civic challenges such as potholes, waste accumulation, and damaged infrastructure.
These issues often go unnoticed or are reported too late, leading to safety risks and poor urban management.

---

## 💡 Our Solution

**CivicSense AI** uses advanced computer vision to automatically detect civic issues from images.

* Users upload an image via the web interface
* The backend processes it using a YOLO model
* Detected issues are returned with bounding boxes
* Data can be stored and tracked using PostgreSQL

---

## 🧠 Key Features

* ✅ AI-powered detection of potholes & garbage
* ✅ Image upload with real-time predictions
* ✅ Full-stack architecture (Next.js + FastAPI + PostgreSQL)
* ✅ Clean UI with responsive design
* ✅ Scalable backend with database integration
* ✅ Model managed using Git LFS

---

## 🛠️ Tech Stack

* **Frontend:** Next.js (React Framework)
* **Backend:** FastAPI (Python)
* **Database:** PostgreSQL
* **AI/ML:** YOLO (Ultralytics)
* **Version Control:** Git + GitHub + Git LFS

---

## ⚙️ System Architecture

```id="4mf3f1"
User → Next.js Frontend → FastAPI Backend → YOLO Model → PostgreSQL Database
```

---

## ⚙️ How It Works

1. User uploads an image through the frontend
2. Frontend sends request to FastAPI backend
3. Backend loads YOLO model and performs detection
4. Detected objects (potholes, garbage) are identified
5. Results are:

   * Returned to frontend (visualized with bounding boxes)
   * Stored in PostgreSQL (optional for tracking)

---

## ▶️ Setup & Installation

### 1. Clone Repository

```bash id="33bg20"
git clone https://github.com/Amangupta46/civicsense-ai.git
cd civicsense-ai
```

---

### 2. Install Git LFS (Required)

```bash id="o98fjz"
git lfs install
git lfs pull
```

---

### 3. Backend Setup (FastAPI)

```bash id="3xv5pn"
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

---

### 4. Frontend Setup (Next.js)

```bash id="65d9dp"
cd frontend
npm install
npm run dev
```

---

### 5. Database Setup (PostgreSQL)

Create a PostgreSQL database and update your `.env`:

```env id="h1e6go"
DATABASE_URL=postgresql://username:password@localhost:5432/civicsense
```

---

## 📦 Model Information

* YOLO-based object detection model
* Stored using Git LFS
* Detects:

  * Potholes
  * Garbage
  * Road damage

---

## 📸 Demo

(Add screenshots here)

* Image Upload UI
* Detection Output (bounding boxes)
* Dashboard / Map View

---

## 📁 Project Structure

```id="wq4kl9"
civicsense-ai/
│
├── frontend/        # Next.js frontend
├── backend/         # FastAPI backend
├── ai/              # Model + training pipeline
├── database/        # DB configs (if any)
├── README.md
```

---

## 🚀 Future Improvements

* Real-time CCTV-based detection
* Geo-tagging of issues on map
* Admin dashboard for authorities
* Mobile application integration

---

## 👨‍💻 Author

**Aman Gupta**
GitHub: https://github.com/Amangupta46

---

## 🏁 Conclusion

CivicSense AI bridges the gap between citizens and authorities by enabling automated, real-time detection of civic issues — contributing towards smarter, safer, and cleaner cities.

---

