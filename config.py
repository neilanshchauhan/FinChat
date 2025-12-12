import os
from dotenv import load_dotenv

load_dotenv()

class Config:    
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    DATA_PATH = 'data/data.csv'
    
    DATE_RANGE_START = '2023-06-01'
    DATE_RANGE_END = '2023-09-30'
    
    MODEL_NAME = 'gemini-2.5-flash'  
    TEMPERATURE = 0.1  # Low temperature for consistent code generation
    
    MAX_CODE_LINES = 100
    TIMEOUT_SECONDS = 30