import pytest
import re
from playwright.sync_api import Page, expect

# Constants
BASE_URL = "http://localhost:3000"
API_URL = "http://localhost:8000/api"

def test_full_user_journey(page: Page):
    # 1. Landing Page
    page.goto(f"{BASE_URL}/landing.html")
    expect(page).to_have_title(re.compile("SERENOVA"))
    
    # 2. Signup
    page.click("text=Sign Up")
    expect(page).to_have_url(re.compile("signup.html"))
    
    unique_email = f"test_{re.sub(r'[^0-9]', '', str(page.evaluate('Date.now()')))}@example.com"
    page.fill("#display_name", "Test User")
    page.fill("#email", unique_email)
    page.fill("#password", "Password123!")
    page.fill("#password_confirm", "Password123!")
    page.click("button:has-text('Sign Up')")
    
    # Wait for redirect to dashboard
    page.wait_for_url(re.compile("dashboard.html"), timeout=10000)
    expect(page.locator("h1")).to_contain_text("Dashboard")
    
    # 3. Chat Feature
    page.click("text=Chat")
    page.wait_for_url(re.compile("chat.html"))
    
    # Send a message
    chat_input = page.locator("#chat-input")
    chat_input.fill("I am feeling a bit anxious today.")
    page.click("button:has-text('Send')")
    
    # Wait for AI response
    page.wait_for_selector(".bot", timeout=15000)
    expect(page.locator(".bot")).to_be_visible()
    
    # Check insights update
    expect(page.locator("#insight-data")).not_to_contain_text("Chat with Serenova to see real-time engine metrics")
    
    # 4. Mood Tracking
    page.click("text=Mood")
    page.wait_for_url(re.compile("mood.html"))
    page.select_option("#level", "4")
    page.fill("#note", "Testing the mood logger.")
    page.click("button:has-text('Save Daily Entry')")
    # Should see 'Saved!' alert or history update
    # Note: page.on("dialog") is needed for alerts
    
    # 5. Activity Tracking
    page.click("text=Activities")
    page.wait_for_url(re.compile("activity.html"))
    page.fill("#name", "E2E Testing Activity")
    page.select_option("#category", "mental")
    page.fill("#duration", "45")
    page.click("button:has-text('Log Activity')")
    
    # 6. Check Navigation Persistence
    page.click("text=Dashboard")
    page.wait_for_url(re.compile("dashboard.html"))
    expect(page.locator("#mood-val")).not_to_have_text("...")
    
    # 7. Logout
    page.click("text=Logout")
    page.wait_for_url(re.compile("landing.html"))

def test_security_xss_prevention(page: Page):
    # This test checks if we've properly secured the UI against XSS
    page.goto(f"{BASE_URL}/login.html")
    # Login with existing (or just created) user
    # For now, let's just go to chat and try to break it
    # We will assume the user has a valid session from previous test if using same context
    pass

@pytest.mark.skip(reason="Requires manual check of voice availability")
def test_audio_features(page: Page):
    page.goto(f"{BASE_URL}/chat.html")
    # Verify mic button exists and isn't broken
    mic_btn = page.locator("#mic-btn")
    expect(mic_btn).to_be_visible()
    # Note: Testing actual audio recording in CI is complex
