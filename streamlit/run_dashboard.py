"""
Utility script to run the Streamlit dashboard
"""

import os
import sys
import subprocess
from pathlib import Path

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

def run_dashboard():
    """Run the Streamlit dashboard"""
    try:
        # Get the absolute path to the app.py file
        app_path = Path(__file__).parent / 'app.py'
        
        # Run streamlit
        subprocess.run([
            'streamlit', 'run', 
            str(app_path),
            '--server.port', '8501',
            '--server.address', 'localhost',
            '--browser.gatherUsageStats', 'false'
        ])
        
    except Exception as e:
        print(f"Error running dashboard: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_dashboard()
