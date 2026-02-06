import os
from google import genai
from google.genai import types

# Your API key
API_KEY = "AIzaSyAMUGiL6obwXFtpS3rFyb1wWynKWgRREJ8"

client = genai.Client(api_key=API_KEY)

print("Testing Gemini API with free tier...")
try:
    response = client.models.generate_content(
        model='gemini-2.0-flash-exp',
        contents='Say hello!'
    )
    print("✓ Success!")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"✗ Error: {e}")
    print("\nTrying gemini-1.5-flash...")
    try:
        response = client.models.generate_content(
            model='gemini-1.5-flash',
            contents='Say hello!'
        )
        print("✓ Success with gemini-1.5-flash!")
        print(f"Response: {response.text}")
    except Exception as e2:
        print(f"✗ Also failed: {e2}")