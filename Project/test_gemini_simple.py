
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
print(f"API Key present: {bool(api_key)}")

try:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash')
    print("Model initialized.")
    
    response = model.generate_content("Say hello", generation_config={"response_mime_type": "application/json"})
    print("Response text:", response.text)
    
except Exception as e:
    print(f"Error: {e}")
