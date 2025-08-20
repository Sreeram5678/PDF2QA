import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for the PDF-to-Questions project"""
    
    # API Keys
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    
    # Paths
    MODEL_PATH = os.getenv("MODEL_PATH", "models/")
    DATA_PATH = "data/"
    PROCESSED_DATA_PATH = "data/processed/"
    RAW_DATA_PATH = "data/raw/"
    
    # Processing Settings
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 1000))
    MAX_QUESTIONS = int(os.getenv("MAX_QUESTIONS", 50))
    SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", 0.8))
    
    # API Settings
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama3-8b-8192")
    
    # ML Settings
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    QUESTION_TYPES = os.getenv("QUESTION_TYPES", "mcq,tf,short_answer").split(",")
    
    # Streamlit Settings
    STREAMLIT_TITLE = "PDF-to-Questions Generator"
    STREAMLIT_DESCRIPTION = "Generate intelligent questions from PDF documents using ML and AI"
    
    @classmethod
    def validate_config(cls):
        """Validate that required configuration is set"""
        missing_keys = []
        
        if not cls.GEMINI_API_KEY:
            missing_keys.append("GEMINI_API_KEY")
        if not cls.GROQ_API_KEY:
            missing_keys.append("GROQ_API_KEY")
            
        if missing_keys:
            print(f"Warning: Missing API keys: {', '.join(missing_keys)}")
            print("Please set these in your .env file or environment variables")
            return False
        return True 