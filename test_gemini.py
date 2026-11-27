import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("API key not found. Check your .env file.")
else:
    client = genai.Client(
        api_key=api_key
        
    )

    print("Connecting to Gemini...")

    try:
        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents="Explain ocean salinity in two simple sentences."
        )

        print("\nGemini Answer:")
        print(response.text)

    except Exception as e:
        print("\nGemini connection failed:")
        print(e)