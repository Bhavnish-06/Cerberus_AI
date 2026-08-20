# Configuration File for Project
import os
from dotenv import load_dotenv
from google import genai
from elevenlabs import ElevenLabs


# Loads Environment
load_dotenv()

# Read API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
ELEVENLABS_AGENT_ID = os.getenv("ELEVENLABS_AGENT_ID")
ELEVENLABS_PHONE_NUMBER_ID = os.getenv("ELEVENLABS_PHONE_NUMBER_ID")
MONGODB_USERNAME = os.getenv("MONGODB_USERNAME")
MONGODB_PASSWORD = os.getenv("MONGODB_PASSWORD")
MONGODB_CLUSTER = os.getenv("MONGODB_CLUSTER")
MONGODB_URI = f"mongodb+srv://{MONGODB_USERNAME}:{MONGODB_PASSWORD}@a{MONGODB_CLUSTER}"

# Initialise CLients
gemini_client = genai.Client(api_key=GEMINI_API_KEY)
"""
Create an Gemini client and use my API key so I can talk to Gemini's servers
    Gemini → the service you're connecting to.
    GEMINI_API_KEY → your secret password.
    gemini_client → the "connection" you save so you can use Gemini later without logging in again.
"""
elevenlabs_client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
# Create an ElevenLabs client and authenticate it