import os
from dotenv import load_dotenv

load_dotenv()

HF_API_URL = os.getenv("HF_API_URL", "http://127.0.0.1:9000/models/everfelps/Intention-classifier-Artefato-SPR2")
HF_TOKEN = os.getenv("HF_TOKEN", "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")