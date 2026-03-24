# test_system.py
import requests
import json
import base64
import numpy as np
import cv2
import wave
import struct

BASE_URL = "http://localhost:8100"

def test_text():
    print("--- Testing Text Analysis ---")
    data = {"text": "I am so happy and excited for today!"}
    res = requests.post(f"{BASE_URL}/analyze/text", json=data)
    print("Status:", res.status_code)
    if res.status_code == 200:
        j = res.json()
        print("Dominant Emotion:", j.get("dominant"))
        print("Scores (top 3):", list(j.get("scores", {}).items())[:3])
    else:
        print("Error:", res.text)
    print()

def test_audio():
    print("--- Testing Audio Analysis with Whisper Fallback ---")
    # create dummy 1-second wav
    with wave.open("dummy.wav", "w") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(16000)
        # write 16000 zero samples
        data = struct.pack("<h", 0) * 16000 * 2
        f.writeframes(data)
    
    with open("dummy.wav", "rb") as f:
        files = {"file": ("dummy.wav", f, "audio/wav")}
        data = {"transcript": ""} # Empty to trigger whisper
        res = requests.post(f"{BASE_URL}/analyze/audio", files=files, data=data)
        
    print("Status:", res.status_code)
    if res.status_code == 200:
        j = res.json()
        print("Transcribed by Whisper:", repr(j.get("transcript")))
        print("Dominant Emotion:", j.get("dominant"))
    else:
        print("Error:", res.text)
    print()

def test_video():
    print("--- Testing Video/Frame Analysis ---")
    # Create empty black jpeg
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    _, buffer = cv2.imencode('.jpg', img)
    b64_str = "data:image/jpeg;base64," + base64.b64encode(buffer).decode('utf-8')
    
    data = {"frame": b64_str, "transcript": "Testing video frame."}
    res = requests.post(f"{BASE_URL}/analyze/frame", json=data)
    print("Status:", res.status_code)
    if res.status_code == 200:
        j = res.json()
        print("Dominant Emotion:", j.get("dominant"))
    else:
        print("Error:", res.text)
    print()

if __name__ == "__main__":
    test_text()
    test_audio()
    test_video()
