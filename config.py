import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY missing from .env file. Please add your key to proceed.")

# Directory & Storage Settings
DATA_DIRECTORY = "./data"
PERSIST_DIRECTORY = "./chroma_db"
COLLECTION_NAME = "supply_chain_kb"

# Model Settings
EMBEDDING_MODEL = "text-embedding-3-small"
LLM_MODEL = "gpt-4o"