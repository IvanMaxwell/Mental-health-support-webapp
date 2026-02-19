import pytest
from playwright.sync_api import sync_playwright
import time

def test_emotion_detection_flow():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        # 1. Login
        page.goto("http://localhost:3000/login.html")
        page.fill("#email", "test@example.com")
        page.fill("#password", "password123")
        page.click("button:has-text('Login')")
        
        # Wait for home page
        page.wait_for_url("**/home.html")
        print("Logged in successfully.")

        # 2. Go to Analytics Page
        page.goto("http://localhost:3000/analyze.html")
        
        # 3. Test Text Detection with a strongly emotional phrase
        # We want to see if it moves away from 'neutral'
        phrase = "I am so incredibly happy and full of joy today!"
        page.fill("#text-input", phrase)
        page.click("button:has-text('Analyze Text')")
        
        # Wait for result
        page.wait_for_selector("#text-result:not([style*='display: none'])")
        
        emotion = page.inner_text("#text-emotion").lower()
        accuracy = page.inner_text("#text-acc")
        
        print(f"Detected Emotion: {emotion}")
        print(f"Accuracy: {accuracy}%")

        # STRICT ASSERTIONS
        # It should NOT be neutral for this phrase
        assert emotion != "neutral", f"Expected emotional detection for '{phrase}', got 'neutral'"
        assert int(accuracy) > 50, f"Expected >50% confidence for strong phrase, got {accuracy}%"
        
        # 4. Test another emotion (Sadness)
        phrase_sad = "I feel lonely and very sad tonight."
        page.fill("#text-input", phrase_sad)
        page.click("button:has-text('Analyze Text')")
        
        time.sleep(2) # Give it a moment to update
        emotion_sad = page.inner_text("#text-emotion").lower()
        print(f"Detected Sad Emotion: {emotion_sad}")
        
        assert "luna" in emotion_sad or "sad" in emotion_sad, f"Expected luna/sad for '{phrase_sad}', got '{emotion_sad}'"

        browser.close()

if __name__ == "__main__":
    # If running directly, we assume the server is up on 3000 and 8000
    try:
        test_emotion_detection_flow()
        print("✅ Detection Test PASSED")
    except Exception as e:
        print(f"❌ Detection Test FAILED: {e}")
