"""
Indian License Plate Detection System
Optimized for CPU - Fast & Accurate

Usage:
    python run.py              # Fast mode (5-10 FPS)
    python run.py --accurate   # Accurate mode (0.5-1 FPS)
"""

import cv2
import numpy as np
import sys
import os
import argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import time
import json
from typing import Dict, List, Tuple, Optional
from collections import defaultdict

sys.path.append(str(Path(__file__).parent.parent))

from ultralytics import YOLO
from sort.sort import Sort
import torch

try:
    from dotenv import load_dotenv
    load_dotenv()
except:
    pass

# ========== CONFIGURATION ==========
class Config:
    def __init__(self, fast_mode=True):
        # Models
        self.COCO_MODEL = os.getenv('COCO_MODEL_PATH', 'yolo-weights/yolo11n.pt')
        self.PLATE_MODEL = os.getenv('LICENSE_PLATE_MODEL_PATH', 'yolo-weights/best.pt')
        self.VIDEO_PATH = os.getenv('VIDEO_PATH', 'videos/car_run.mp4')
        
        # Mode-dependent settings
        if fast_mode:
            self.PROCESS_EVERY = int(os.getenv('PROCESS_EVERY_N_FRAMES', '5'))
            self.INFERENCE_SIZE = int(os.getenv('INFERENCE_SIZE', '416'))
            self.VEHICLE_CONF = 0.6
            self.PLATE_CONF = 0.6
            self.OCR_CONF = 0.6
            self.MAX_WORKERS = 4
            self.MODE_NAME = "FAST"
        else:
            self.PROCESS_EVERY = int(os.getenv('PROCESS_EVERY_N_FRAMES', '2'))
            self.INFERENCE_SIZE = int(os.getenv('INFERENCE_SIZE', '640'))
            self.VEHICLE_CONF = 0.5
            self.PLATE_CONF = 0.5
            self.OCR_CONF = 0.5
            self.MAX_WORKERS = 2
            self.MODE_NAME = "ACCURATE"
        
        self.CPU_THREADS = int(os.getenv('CPU_THREADS', '0')) or os.cpu_count()
        self.OUTPUT_JSON = os.getenv('JSON_OUTPUT_FILE', 'detected_plates.json')
        self.SHOW_VIDEO = os.getenv('SHOW_VIDEO', 'true').lower() == 'true'
        self.ENABLE_CACHE = fast_mode

# ========== INDIAN PLATE VALIDATION ==========
INDIAN_STATES = {
    'AN', 'AP', 'AR', 'AS', 'BR', 'CH', 'CG', 'DD', 'DL', 'DN', 'GA', 'GJ', 
    'HP', 'HR', 'JH', 'JK', 'KA', 'KL', 'LA', 'LD', 'MH', 'ML', 'MN', 'MP', 
    'MZ', 'NL', 'OD', 'OR', 'PB', 'PY', 'RJ', 'SK', 'TN', 'TR', 'TS', 'UK', 'UP', 'WB'
}

STATE_NAMES = {
    'MH': 'Maharashtra', 'DL': 'Delhi', 'KA': 'Karnataka', 'TN': 'Tamil Nadu',
    'GJ': 'Gujarat', 'UP': 'Uttar Pradesh', 'WB': 'West Bengal', 'RJ': 'Rajasthan',
    'TS': 'Telangana', 'AP': 'Andhra Pradesh', 'HR': 'Haryana', 'PB': 'Punjab'
}

def validate_indian_plate(text: str) -> Dict:
    """Validate Indian license plate format"""
    clean = text.replace(' ', '').replace('-', '').upper()
    result = {'valid': False, 'format': None, 'state': None, 'state_name': None}
    
    if len(clean) < 8 or clean[:2] not in INDIAN_STATES:
        return result
    
    if not (clean[2].isdigit() and clean[3].isdigit()):
        return result
    
    result['state'] = clean[:2]
    result['state_name'] = STATE_NAMES.get(clean[:2], clean[:2])
    
    # New format: XX##XX####
    if len(clean) >= 10 and clean[4:6].isalpha() and clean[6:].isdigit():
        result['valid'] = True
        result['format'] = 'new'
        result['text'] = f"{clean[:2]} {clean[2:4]} {clean[4:6]} {clean[6:]}"
    # Old format: XX######
    elif len(clean) >= 8 and clean[4:].isdigit():
        result['valid'] = True
        result['format'] = 'old'
        result['text'] = f"{clean[:2]} {clean[2:4]} {clean[4:]}"
    
    return result

# ========== OCR ==========
OCR_AVAILABLE = False
OCR_ENGINE = "None"

# Try Tesseract first (faster)
try:
    import pytesseract
    pytesseract.pytesseract.tesseract_cmd = os.getenv('TESSERACT_CMD', 'C:/Program Files/Tesseract-OCR/tesseract.exe')
    OCR_AVAILABLE = True
    OCR_ENGINE = "Tesseract"
except:
    # Fallback to EasyOCR
    try:
        import easyocr
        reader = easyocr.Reader(['en'], gpu=False, verbose=False,
                               model_storage_directory=Path(__file__).parent / 'models')
        OCR_AVAILABLE = True
        OCR_ENGINE = "EasyOCR"
    except:
        pass

def enhance_plate(plate_crop):
    """Fast plate enhancement"""
    h, w = plate_crop.shape[:2]
    if h < 20 or w < 50:
        return None
    
    resized = cv2.resize(plate_crop, (w*2, h*2), interpolation=cv2.INTER_LINEAR)
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY) if len(resized.shape) == 3 else resized
    
    if OCR_ENGINE == "Tesseract":
        # Simple threshold for Tesseract
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return thresh
    else:
        # Adaptive threshold for EasyOCR
        normalized = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)
        filtered = cv2.bilateralFilter(normalized, 5, 50, 50)
        thresh = cv2.adaptiveThreshold(filtered, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                       cv2.THRESH_BINARY, 11, 2)
        return thresh

def read_plate(plate_crop) -> Tuple[Optional[str], float]:
    """Read license plate using available OCR"""
    if not OCR_AVAILABLE:
        return None, 0.0
    
    enhanced = enhance_plate(plate_crop)
    if enhanced is None:
        return None, 0.0
    
    try:
        if OCR_ENGINE == "Tesseract":
            config = r'--oem 3 --psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
            text = pytesseract.image_to_string(enhanced, config=config)
            text = text.strip().upper().replace(' ', '').replace('-', '')
            if len(text) >= 8:
                conf = min(0.95, 0.7 + (len(text) - 8) * 0.05)
                return text, conf
        else:
            detections = reader.readtext(enhanced)
            for bbox, text, score in detections:
                text = text.upper().replace(' ', '').replace('-', '')
                if len(text) >= 8:
                    return text, score
    except:
        pass
    
    return None, 0.0

# ========== DETECTOR ==========
class LicensePlateDetector:
    def __init__(self, config: Config):
        self.config = config
        
        print(f"\n{'='*60}")
        print(f"INDIAN LICENSE PLATE DETECTION - {config.MODE_NAME} MODE")
        print(f"{'='*60}\n")
        print(f"OCR Engine: {OCR_ENGINE}")
        print(f"CPU Threads: {config.CPU_THREADS}")
        print(f"Inference Size: {config.INFERENCE_SIZE}")
        print(f"Frame Skip: Every {config.PROCESS_EVERY} frames")
        print(f"Workers: {config.MAX_WORKERS}")
        
        torch.set_num_threads(config.CPU_THREADS)
        
        print("\nLoading YOLO models...")
        self.vehicle_model = YOLO(config.COCO_MODEL)
        self.plate_model = YOLO(config.PLATE_MODEL)
        self.tracker = Sort()
        
        self.executor = ThreadPoolExecutor(max_workers=config.MAX_WORKERS)
        self.vehicle_classes = [1, 2, 3, 4, 5, 6, 7]
        self.results = []
        self.plate_cache = defaultdict(list)
        
        print("✓ System ready!\n")
    
    def process_video(self, video_path: str):
        """Process video"""
        cap = cv2.VideoCapture(video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        
        print(f"Video: {total_frames} frames @ {fps} FPS")
        print(f"Est. time: ~{(total_frames / self.config.PROCESS_EVERY) * 0.5 / 60:.1f} minutes")
        print("Press 'q' to quit\n")
        
        frame_num = 0
        processed = 0
        start_time = time.time()
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_num += 1
            
            if frame_num % self.config.PROCESS_EVERY == 0:
                processed += 1
                self._process_frame(frame, frame_num)
                
                if processed % 50 == 0:
                    elapsed = time.time() - start_time
                    current_fps = processed / elapsed
                    eta = (total_frames / self.config.PROCESS_EVERY - processed) / current_fps if current_fps > 0 else 0
                    print(f"Processed: {processed}/{total_frames//self.config.PROCESS_EVERY} | "
                          f"FPS: {current_fps:.2f} | ETA: {eta/60:.1f}min | Detected: {len(self.results)}")
            
            if self.config.SHOW_VIDEO and frame_num % self.config.PROCESS_EVERY == 0:
                elapsed = time.time() - start_time
                current_fps = processed / elapsed if elapsed > 0 else 0
                
                cv2.putText(frame, f"FPS: {current_fps:.2f}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(frame, f"Detected: {len(self.results)}", (10, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                
                cv2.imshow('License Plate Detection', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        cap.release()
        cv2.destroyAllWindows()
        
        # Summary
        elapsed = time.time() - start_time
        print(f"\n{'='*60}")
        print("PROCESSING COMPLETE")
        print(f"{'='*60}")
        print(f"Frames: {frame_num} | Processed: {processed}")
        print(f"Time: {elapsed:.2f}s | FPS: {processed/elapsed:.2f}")
        print(f"Plates detected: {len(self.results)}")
        
        self._save_results()
    
    def _process_frame(self, frame, frame_num):
        """Process single frame"""
        # Resize for speed
        h, w = frame.shape[:2]
        scale = self.config.INFERENCE_SIZE / max(h, w)
        if scale < 1:
            frame_resized = cv2.resize(frame, None, fx=scale, fy=scale)
        else:
            frame_resized = frame
        
        # Parallel detection
        future_vehicles = self.executor.submit(
            lambda: self.vehicle_model(frame_resized, conf=self.config.VEHICLE_CONF, verbose=False)[0]
        )
        future_plates = self.executor.submit(
            lambda: self.plate_model(frame_resized, conf=self.config.PLATE_CONF, verbose=False)[0]
        )
        
        vehicle_det = future_vehicles.result()
        plate_det = future_plates.result()
        
        scale_back = 1 / scale if scale < 1 else 1
        
        # Filter vehicles
        vehicles = []
        for det in vehicle_det.boxes.data.tolist():
            x1, y1, x2, y2, score, class_id = det
            if int(class_id) in self.vehicle_classes and score >= self.config.VEHICLE_CONF:
                vehicles.append([x1*scale_back, y1*scale_back, x2*scale_back, y2*scale_back, score])
        
        # Track
        tracks = self.tracker.update(np.asarray(vehicles)) if vehicles else np.empty((0, 5))
        
        # Process plates
        for det in plate_det.boxes.data.tolist():
            x1, y1, x2, y2, score, class_id = det
            
            if score < self.config.PLATE_CONF:
                continue
            
            x1, y1, x2, y2 = x1*scale_back, y1*scale_back, x2*scale_back, y2*scale_back
            plate_crop = frame[int(y1):int(y2), int(x1):int(x2)]
            
            if plate_crop.size == 0:
                continue
            
            # OCR
            text, conf = read_plate(plate_crop)
            if text is None or conf < self.config.OCR_CONF:
                continue
            
            # Validate
            validation = validate_indian_plate(text)
            if not validation['valid']:
                continue
            
            plate_text = validation['text']
            
            # Cache check
            if self.config.ENABLE_CACHE:
                cache_key = frame_num // 30
                if any(plate_text == cached[0] for cached in self.plate_cache.get(cache_key, [])):
                    continue
                self.plate_cache[cache_key].append((plate_text, conf, frame_num))
            
            print(f"Frame {frame_num}: {plate_text} ({conf:.2f}) - {validation['state_name']}")
            
            self.results.append({
                'frame': frame_num,
                'text': plate_text,
                'confidence': float(conf),
                'state': validation['state_name'],
                'format': validation['format']
            })
    
    def _save_results(self):
        """Save results"""
        if self.results:
            with open(self.config.OUTPUT_JSON, 'w') as f:
                json.dump(self.results, f, indent=2)
            print(f"\nResults saved: {self.config.OUTPUT_JSON}")
            
            print(f"\n{'='*60}")
            print("DETECTED PLATES")
            print(f"{'='*60}")
            for r in self.results:
                print(f"Frame {r['frame']:4d}: {r['text']:15s} ({r['confidence']:.2f}) - {r['state']}")
    
    def cleanup(self):
        self.executor.shutdown()

# ========== MAIN ==========
def main():
    parser = argparse.ArgumentParser(description='Indian License Plate Detection')
    parser.add_argument('--accurate', action='store_true', help='Use accurate mode (slower)')
    parser.add_argument('--video', type=str, help='Path to video file')
    args = parser.parse_args()
    
    if not OCR_AVAILABLE:
        print("ERROR: No OCR engine available!")
        print("Install: pip install pytesseract  OR  pip install easyocr")
        return
    
    config = Config(fast_mode=not args.accurate)
    if args.video:
        config.VIDEO_PATH = args.video
    
    detector = LicensePlateDetector(config)
    
    try:
        detector.process_video(config.VIDEO_PATH)
    except KeyboardInterrupt:
        print("\n\nStopped by user")
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        detector.cleanup()
    
    print(f"\n{'='*60}\n")

if __name__ == "__main__":
    main()
