"""
Configuration manager for license plate detection system.
Loads settings from .env file and provides easy access.
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Optional

# Load .env file
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


class Config:
    """Configuration settings loaded from .env file"""
    
    # ========== Mistral AI ==========
    MISTRAL_API_KEY: str = os.getenv('MISTRAL_API_KEY', '')
    MISTRAL_MODEL: str = os.getenv('MISTRAL_MODEL', 'mistral-small-latest')
    USE_MISTRAL: bool = os.getenv('USE_MISTRAL', 'false').lower() == 'true'
    
    # ========== File Paths ==========
    COCO_MODEL_PATH: str = os.getenv('COCO_MODEL_PATH', 
                                      'D:/Object-Detection-Yolo/yolo-weights/yolo11n.pt')
    LICENSE_PLATE_MODEL_PATH: str = os.getenv('LICENSE_PLATE_MODEL_PATH',
                                               'D:/Object-Detection-Yolo/yolo-weights/best.pt')
    VIDEO_PATH: str = os.getenv('VIDEO_PATH', 
                                 'D:/Object-Detection-Yolo/videos/car_run.mp4')
    OUTPUT_DIR: str = os.getenv('OUTPUT_DIR', 
                                 'D:/Object-Detection-Yolo/output')
    
    # ========== Processing ==========
    PROCESS_EVERY_N_FRAMES: int = int(os.getenv('PROCESS_EVERY_N_FRAMES', '2'))
    CPU_THREADS: int = int(os.getenv('CPU_THREADS', '0'))
    
    # ========== OCR ==========
    OCR_ENGINE: str = os.getenv('OCR_ENGINE', 'easyocr')
    TESSERACT_CMD: str = os.getenv('TESSERACT_CMD', 
                                    'C:/Program Files/Tesseract-OCR/tesseract.exe')
    EASYOCR_MODEL_DIR: str = os.getenv('EASYOCR_MODEL_DIR', './models')
    
    # ========== Detection Thresholds ==========
    VEHICLE_CONFIDENCE_THRESHOLD: float = float(os.getenv('VEHICLE_CONFIDENCE_THRESHOLD', '0.5'))
    PLATE_CONFIDENCE_THRESHOLD: float = float(os.getenv('PLATE_CONFIDENCE_THRESHOLD', '0.5'))
    OCR_CONFIDENCE_THRESHOLD: float = float(os.getenv('OCR_CONFIDENCE_THRESHOLD', '0.5'))
    
    # ========== Display ==========
    SHOW_VIDEO: bool = os.getenv('SHOW_VIDEO', 'true').lower() == 'true'
    SHOW_PLATE_CROP: bool = os.getenv('SHOW_PLATE_CROP', 'true').lower() == 'true'
    SHOW_FPS: bool = os.getenv('SHOW_FPS', 'true').lower() == 'true'
    
    # ========== Tracking ==========
    TRACKER_MAX_AGE: int = int(os.getenv('TRACKER_MAX_AGE', '1'))
    TRACKER_MIN_HITS: int = int(os.getenv('TRACKER_MIN_HITS', '3'))
    TRACKER_IOU_THRESHOLD: float = float(os.getenv('TRACKER_IOU_THRESHOLD', '0.3'))
    
    # ========== Logging ==========
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    SAVE_LOGS: bool = os.getenv('SAVE_LOGS', 'true').lower() == 'true'
    LOG_FILE: str = os.getenv('LOG_FILE', 'detection.log')
    
    # ========== Export ==========
    EXPORT_JSON: bool = os.getenv('EXPORT_JSON', 'true').lower() == 'true'
    JSON_OUTPUT_FILE: str = os.getenv('JSON_OUTPUT_FILE', 'detected_plates.json')
    EXPORT_CSV: bool = os.getenv('EXPORT_CSV', 'false').lower() == 'true'
    CSV_OUTPUT_FILE: str = os.getenv('CSV_OUTPUT_FILE', 'detected_plates.csv')
    
    # ========== Performance ==========
    ENABLE_MULTITHREADING: bool = os.getenv('ENABLE_MULTITHREADING', 'true').lower() == 'true'
    MAX_WORKERS: int = int(os.getenv('MAX_WORKERS', '2'))
    
    # ========== Indian Plate Specific ==========
    VALIDATE_INDIAN_FORMAT: bool = os.getenv('VALIDATE_INDIAN_FORMAT', 'true').lower() == 'true'
    STRICT_FORMAT_VALIDATION: bool = os.getenv('STRICT_FORMAT_VALIDATION', 'false').lower() == 'true'
    ENABLE_ANOMALY_DETECTION: bool = os.getenv('ENABLE_ANOMALY_DETECTION', 'true').lower() == 'true'
    
    @classmethod
    def get_cpu_threads(cls) -> int:
        """Get number of CPU threads to use (0 = all cores)"""
        if cls.CPU_THREADS == 0:
            import multiprocessing
            return multiprocessing.cpu_count()
        return cls.CPU_THREADS
    
    @classmethod
    def ensure_output_dir(cls):
        """Create output directory if it doesn't exist"""
        os.makedirs(cls.OUTPUT_DIR, exist_ok=True)
    
    @classmethod
    def print_config(cls):
        """Print current configuration"""
        print("="*60)
        print("CONFIGURATION")
        print("="*60)
        print(f"Mistral AI: {'Enabled' if cls.USE_MISTRAL else 'Disabled'}")
        print(f"CPU Threads: {cls.get_cpu_threads()}")
        print(f"Process Every N Frames: {cls.PROCESS_EVERY_N_FRAMES}")
        print(f"OCR Engine: {cls.OCR_ENGINE}")
        print(f"Multi-threading: {'Enabled' if cls.ENABLE_MULTITHREADING else 'Disabled'}")
        print(f"Export JSON: {'Yes' if cls.EXPORT_JSON else 'No'}")
        print(f"Validate Indian Format: {'Yes' if cls.VALIDATE_INDIAN_FORMAT else 'No'}")
        print("="*60)


# Create global config instance
config = Config()
