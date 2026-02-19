import requests
import base64
import os
import json

# Configuration
BASE_URL = "http://127.0.0.1:8000/api"
AUTH_URL = f"{BASE_URL}/auth/login/"
ANALYZE_URL = f"{BASE_URL}/emotion/analyze/"

# Credentials
EMAIL = "test@example.com"
PASSWORD = "password123" 
SIGNUP_URL = f"{BASE_URL}/auth/register/"

def get_auth_token():
    print(f"[-] Attempting to log in as {EMAIL}...")
    try:
        response = requests.post(AUTH_URL, json={"email": EMAIL, "password": PASSWORD})
        if response.status_code == 200:
            token = response.json().get("data", {}).get("tokens", {}).get("access")
            if token:
                print(f"[+] Login successful. Token: {token[:10]}...")
                return token
            else:
                 print(f"[!] Login response missing token structure: {response.json()}")
                 return None
        elif response.status_code == 401 or response.status_code == 400:
             print("[!] Login failed. Trying to sign up with strong credentials...")
             # Try signup
             signup_data = {
                 "email": EMAIL, 
                 "password": PASSWORD, 
                 "password_confirm": PASSWORD, # Required by serializer
                 "full_name": "Diagnosis Doctor"
             }
             resp = requests.post(SIGNUP_URL, json=signup_data)
             if resp.status_code == 201:
                 print("[+] Signup successful. Logging in...")
                 return get_auth_token() # Retry login
             else:
                 print(f"[!] Signup failed: {resp.text}")
                 return None
        else:
            print(f"[!] Login failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"[!] Connection error during login: {e}")
        return None

def test_text_analysis(token):
    print("\n[-] Testing Text Analysis...")
    headers = {"Authorization": f"Bearer {token}"}
    data = {"text": "I am feeling very happy today!", "source_type": "journal"}
    
    try:
        response = requests.post(ANALYZE_URL, json=data, headers=headers)
        if response.status_code == 200:
            print(f"[+] Text Analysis Success: {response.json()}")
        else:
            print(f"[!] Text Analysis Failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"[!] Error: {e}")

def test_file_upload(token):
    print("\n[-] Testing File Upload (Dummy Text File mimicking audio/video)...")
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create dummy files
    with open("test_audio.wav", "wb") as f:
        f.write(b"RIFF" + b"\x00"*40) # Fake WAV header
    
    files = {
        'audio': ('test_audio.wav', open('test_audio.wav', 'rb'), 'audio/wav'),
        'source_type': (None, 'audio')
    }
    
    try:
        # Note: requests handles multipart/form-data boundary automatically when 'files' is passed
        # We generally do NOT set Content-Type header manually when using 'files'
        response = requests.post(ANALYZE_URL, files=files, headers=headers)
        
        if response.status_code == 200:
            print(f"[+] File Upload Success: {response.json()}")
        else:
            # 400 likely means validation error, 500 means server crash
            print(f"[!] File Upload Failed: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"[!] Error: {e}")
    finally:
        # Cleanup
        if os.path.exists("test_audio.wav"):
            os.remove("test_audio.wav")

if __name__ == "__main__":
    print(f"[*] Starting Diagnostics for {BASE_URL}")
    
    # 0. Check Server Connectivity
    try:
        requests.get(f"{BASE_URL}/status/", timeout=2)
        print("[+] Server is reachable.")
    except Exception as e:
        print(f"[!] Server unreachable: {e}")
        print("[!] Aborting tests.")
        exit(1)

    # 1. Auth & Test
    token = get_auth_token()
    if token:
        test_text_analysis(token)
        test_file_upload(token)
    else:
        print("[!] Cannot proceed without auth token.")
