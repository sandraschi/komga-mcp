import os

from dotenv import load_dotenv

load_dotenv()
BACKEND_PORT = int(os.getenv("BACKEND_PORT", "11187"))
FRONTEND_PORT = int(os.getenv("FRONTEND_PORT", "11188"))
MOCK_MODE = os.getenv("MOCK_MODE", "1") == "1" or not os.getenv("KOMGA_URL")
API_URL = os.getenv("KOMGA_URL", "http://localhost:25600")
API_KEY = os.getenv("KOMGA_API_KEY", "")
