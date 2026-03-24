# scripts/preprocess_crema.py
"""
Process CREMA-D dataset from Kaggle into .pkl files ready for training.
Expects the Kaggle dataset to be extracted in `data/raw/crema/`

Structure expected:
data/raw/crema/
  ├── AudioWAV/  (contains .wav files)
  └── VideoFlash/ (contains .flv or .mp4 files)

Labels:
ANG (Anger), DIS (Disgust), FEA (Fear), HAP (Happiness), NEU (Neutral), SAD (Sadness).
"""

import os
import glob
import pickle
import logging
import numpy as np
import cv2
import tempfile
import librosa
import mediapipe as mp
from pathlib import Path

log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

RAW_DIR = Path(r"C:\Users\Home\Downloads\zip\analysis\data\raw\CREMA-D\content\CREMA-D")
OUT_DIR = Path("data/processed")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# 136 facial landmarks we track
KEY_LANDMARKS = [162,234,93,58,172,136,149,148,152,377,378,365,397,288,323,454,
                 389,71,63,105,66,107,336,296,334,293,301,168,197,5,4,75,97,2,
                 326,305,33,160,158,133,153,144,362,385,387,263,373,380,61,39,
                 37,0,267,269,291,405,314,17,84,181,78,82,13,312,308,317,14,87]

LABEL_MAP = {
    "ANG": "anger",
    "DIS": "disgust",
    "FEA": "fear",
    "HAP": "happiness",
    "NEU": "neutral",
    "SAD": "sadness"
}

def extract_audio_features(wav_path, max_len=150):
    try:
        y, sr = librosa.load(wav_path, sr=16000)
        mfcc  = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=40).T  
        spec  = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=48)
        spec  = librosa.power_to_db(spec).T  
        T     = min(mfcc.shape[0], spec.shape[0])
        feats = np.concatenate([mfcc[:T], spec[:T]], axis=1)  # (T, 88)
        
        if feats.shape[0] > max_len:
            feats = feats[:max_len]
        elif feats.shape[0] < max_len:
            feats = np.pad(feats, ((0, max_len - feats.shape[0]), (0, 0)))
        return feats.astype(np.float32)
    except Exception as e:
        log.warning(f"Audio failed {wav_path}: {e}")
        return np.zeros((max_len, 88), dtype=np.float32)

def extract_video_landmarks(video_path, max_frames=75):
    try:
        cap = cv2.VideoCapture(video_path)
        frames_extracted = []
        
        fm = mp.solutions.face_mesh.FaceMesh(
            static_image_mode=False, 
            max_num_faces=1, 
            min_detection_confidence=0.4
        )
        
        while cap.isOpened() and len(frames_extracted) < max_frames:
            success, image = cap.read()
            if not success:
                break
            
            res = fm.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            if res.multi_face_landmarks:
                lms = res.multi_face_landmarks[0].landmark
                pts = []
                for i in KEY_LANDMARKS:
                    pts.extend([lms[i].x, lms[i].y])
                frames_extracted.append(pts)
            else:
                frames_extracted.append(np.zeros(136).tolist())
                
        cap.release()
        fm.close()
        
        feats = np.array(frames_extracted, dtype=np.float32)
        if feats.shape[0] == 0:
            return np.zeros((max_frames, 136), dtype=np.float32)
            
        if feats.shape[0] < max_frames:
            feats = np.pad(feats, ((0, max_frames - feats.shape[0]), (0, 0)))
            
        return feats
    except Exception as e:
        log.warning(f"Video failed {video_path}: {e}")
        return np.zeros((max_frames, 136), dtype=np.float32)

def process_crema():
    audio_files = list((RAW_DIR / "AudioWAV").glob("*.wav"))
    if not audio_files:
        log.error(f"No audio files found! Please download CREMA-D and extract to {RAW_DIR}")
        return

    log.info(f"Found {len(audio_files)} CREMA-D files. Starting processing...")
    
    dataset = []
    
    # Process files
    for idx, audio_path in enumerate(audio_files):
        filename = audio_path.stem
        # Format: 1001_DFA_ANG_XX
        parts = filename.split("_")
        if len(parts) < 3: continue
        
        emotion_code = parts[2]
        if emotion_code not in LABEL_MAP: continue
        
        # Audio
        audio_feats = extract_audio_features(str(audio_path))
        
        # Video
        video_path_flv = RAW_DIR / "VideoFlash" / f"{filename}.flv"
        video_path_mp4 = RAW_DIR / "VideoFlash" / f"{filename}.mp4"
        
        video_feats = np.zeros((75, 136), dtype=np.float32)
        if video_path_mp4.exists():
            video_feats = extract_video_landmarks(str(video_path_mp4))
        elif video_path_flv.exists():
             video_feats = extract_video_landmarks(str(video_path_flv))
             
        # Mock Text Transcript (CREMA-D has fixed sentences per code: IEO, TIE, IOM, IWW)
        # For simplicity, we assign empty or simple text
        text_transcript = "segment_" + filename

        labels = {emo: 1.0 if emo == LABEL_MAP[emotion_code] else 0.0 for emo in ["happiness", "sadness", "anger", "surprise", "disgust", "fear"]}
        
        dataset.append({
            "text":   text_transcript,
            "audio":  audio_feats,
            "video":  video_feats,
            "labels": labels,
        })
        
        if (idx + 1) % 100 == 0:
            log.info(f"Processed {idx + 1}/{len(audio_files)} samples...")

    # Splitting 80/10/10
    np.random.shuffle(dataset)
    n = len(dataset)
    train_data = dataset[:int(0.8 * n)]
    val_data   = dataset[int(0.8 * n):int(0.9 * n)]
    test_data  = dataset[int(0.9 * n):]

    with open(OUT_DIR / "mosei_train.pkl", "wb") as f: pickle.dump(train_data, f)
    with open(OUT_DIR / "mosei_val.pkl", "wb") as f:   pickle.dump(val_data, f)
    with open(OUT_DIR / "mosei_test.pkl", "wb") as f:  pickle.dump(test_data, f)
    
    log.info("Finished processing CREMA-D! Output saved to data/processed/")

if __name__ == "__main__":
    process_crema()
