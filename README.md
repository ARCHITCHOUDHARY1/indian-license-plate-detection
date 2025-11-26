# 🚗 Indian License Plate Detection System

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![YOLO11](https://img.shields.io/badge/YOLO-v11-green.svg)](https://github.com/ultralytics/ultralytics)

Fast & accurate license plate detection for Indian vehicles using YOLO11 and OCR. Optimized for CPU with 5-10 FPS processing speed.

## ✨ Features

- 🇮🇳 **All Indian States** - Recognizes plates from all 28 states + 8 UTs
- ⚡ **Fast Mode** - 5-10 FPS on CPU (10-20x faster than standard)
- 🎯 **High Accuracy** - Validates Indian plate formats (old & new)
- 🔄 **Auto OCR** - Smart selection between Tesseract (fast) and EasyOCR (accurate)
- 💾 **JSON Export** - Structured output with plate data and metadata
- 🎥 **Real-time Display** - Live video preview with detections


## ⚡ Quick Start

```powershell
# Install dependencies
pip install -r requirements.txt

# Run 
python run.py

# Run (Accurate Mode - 0.5-1 FPS)
python run.py --accurate

# Use custom video
python run.py --video path/to/video.mp4
```

## 📦 Installation

### Required
```powershell
pip install -r requirements.txt
```

### Optional (10x faster OCR)
Install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
```powershell
pip install pytesseract
```

## 🎯 Features

- ✅ **Indian plate formats**: Old (MH 12 1234) & New (MH 12 AB 1234)
- ✅ **All 38 Indian states/UTs** recognized
- ✅ **Fast mode**: 5-10 FPS on CPU
- ✅ **Auto OCR selection**: Tesseract (fast) or EasyOCR (accurate)
- ✅ **Smart caching**: Skips redundant processing
- ✅ **JSON export**: Detected plates with metadata

## 📁 Project Structure

```
Object-Detection-Yolo/
├── run.py                    # Main detection script (optimized)
├── .env                      # Configuration
├── requirements.txt          # Dependencies
├── yolo-weights/             # YOLO models
│   ├── yolo11n.pt            # Vehicle detection
│   └── best.pt               # License plate detection
├── videos/                   # Input videos
├── number_plate_detection/   # Core modules
├── sort/                     # SORT tracking algorithm
└── models/                   # OCR models (auto-downloaded)
```

## ⚙️ Configuration

Edit `.env` file:

```bash
# Paths
COCO_MODEL_PATH=yolo-weights/yolo11n.pt
LICENSE_PLATE_MODEL_PATH=yolo-weights/best.pt
VIDEO_PATH=videos/car_run.mp4

# Performance
PROCESS_EVERY_N_FRAMES=5  
INFERENCE_SIZE=416        
CPU_THREADS=0             

# OCR
TESSERACT_CMD=C:/Program Files/Tesseract-OCR/tesseract.exe

# Display
SHOW_VIDEO=true
JSON_OUTPUT_FILE=detected_plates.json
```

## 🚀 Performance

| Mode | Command | FPS | Use Case |
|------|---------|-----|----------|
| Fast | `python run.py` | 5-10 | Real-time processing |
| Accurate | `python run.py --accurate` | 0.5-1 | Maximum accuracy |

**Optimizations:**
- Frame skipping (process every Nth frame)
- Lower resolution inference
- Tesseract OCR (10x faster than EasyOCR)
- Plate caching (skip duplicates)
- Multi-threaded processing

## 📊 Output

### Console
```
Frame 45: MH 12 AB 1234 (0.92) - Maharashtra
Frame 67: DL 01 CA 5678 (0.88) - Delhi
```

### JSON File (`detected_plates.json`)
```json
[
  {
    "frame": 45,
    "text": "MH 12 AB 1234",
    "confidence": 0.92,
    "state": "Maharashtra",
    "format": "new"
  }
]
```

## 🇮🇳 Supported States

All 28 states + 8 UTs including:
- Maharashtra (MH), Delhi (DL), Karnataka (KA)
- Tamil Nadu (TN), Gujarat (GJ), Uttar Pradesh (UP)
- And 32 more...

## 🔧 Troubleshooting

### No plates detected
- Lower confidence thresholds in `.env`
- Use `--accurate` mode
- Decrease `PROCESS_EVERY_N_FRAMES` to 2

### Too slow
- Install Tesseract for faster OCR
- Increase `PROCESS_EVERY_N_FRAMES` to 10
- Lower `INFERENCE_SIZE` to 320

### OCR errors
- Install Tesseract (recommended)
- Or use EasyOCR (fallback, slower)

## 📝 Requirements

- Python 3.9+
- Windows/Linux/Mac
- CPU (GPU optional but not required)

## 🎓 Model Training

Models included:
- **Vehicle detection**: YOLO11n (COCO dataset)
- **Plate detection**: Custom trained on license plates

To retrain on your data:
```python
from ultralytics import YOLO
model = YOLO('yolo11n.pt')
model.train(data='your_dataset.yaml', epochs=100)
```

## 📄 License

Open source - modify as needed for your use case.

---

**Ready to detect Indian license plates!** 🚗🇮🇳
