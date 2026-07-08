# import os

# # Default URL for local development
# API_URL = os.getenv(
#     "API_URL",
#     "http://127.0.0.1:8000"
# )

import os
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL")

if not API_URL:
    raise RuntimeError("API_URL is missing in the .env file.")