# Setup Guide for Indian License Plate Detection

## Quick Setup (5 minutes)

### 1. Clone Repository
```bash
git clone https://github.com/YOUR_USERNAME/Object-Detection-Yolo.git
cd Object-Detection-Yolo
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Download YOLO Weights

Models will auto-download on first run, or manually download:

- **Vehicle Detection**: [yolo11n.pt](https://github.com/ultralytics/assets/releases/download/v0.0.0/yolo11n.pt)
- **License Plate Detection**: Contact repo owner or train your own

Place in `yolo-weights/` folder.

### 4. Configure Settings
```bash
# Copy example config
cp .env.example .env

# Edit .env with your paths
notepad .env  # Windows
nano .env     # Linux/Mac
```

### 5. Add Test Video
Place a video file in `videos/` folder or use the example video path in `.env`

### 6. Run!
```bash
# Fast mode
python run.py

# Accurate mode
python run.py --accurate
```

## Optional: Faster OCR (Tesseract)

For 10x faster OCR, install Tesseract:

### Windows
1. Download: https://github.com/UB-Mannheim/tesseract/wiki
2. Install to: `C:/Program Files/Tesseract-OCR/`
3. Install Python package:
   ```bash
   pip install pytesseract
   ```

### Linux
```bash
sudo apt install tesseract-ocr
pip install pytesseract
```

### Mac
```bash
brew install tesseract
pip install pytesseract
```

## Troubleshooting

### "No module named 'cv2'"
```bash
pip install opencv-python
```

### "No OCR engine available"
```bash
# Install at least one:
pip install pytesseract  # Fast
pip install easyocr      # Accurate
```

### "Model not found"
Check that `yolo-weights/` contains:
- `yolo11n.pt`
- `best.pt`

### Video not found
Update `VIDEO_PATH` in `.env` to point to your video file.

---

**Ready to detect plates!** 🚀
