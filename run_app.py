#!/usr/bin/env python3
"""
Startup script for the PDF-to-Questions application
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """Start the Streamlit application"""
    
    # Get the project root
    project_root = Path(__file__).parent
    
    # Set environment variables
    os.environ['PYTHONPATH'] = str(project_root)
    
    print("🚀 Starting PDF-to-Questions Generator...")
    print("=" * 50)
    
    # Check if virtual environment is activated
    if 'VIRTUAL_ENV' not in os.environ:
        print("⚠️  Warning: Virtual environment not detected")
        print("   Make sure to activate your virtual environment:")
        print("   source pdf2qa/bin/activate")
        print()
    
    # Check if API keys are configured
    from config.settings import Config
    if not Config.validate_config():
        print("⚠️  API keys not configured")
        print("   Please set up your API keys in a .env file:")
        print("   GEMINI_API_KEY=your_gemini_api_key")
        print("   GROQ_API_KEY=your_groq_api_key")
        print()
    
    # Start Streamlit
    try:
        print("📱 Starting Streamlit application...")
        print("🌐 The app will be available at: http://localhost:8501")
        print("🛑 Press Ctrl+C to stop the application")
        print()
        
        # Run streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "app/main.py", "--server.port", "8501"
        ])
        
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main()) 