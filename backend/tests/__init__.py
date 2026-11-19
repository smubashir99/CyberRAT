"""
CyberRAT — automated backend tests.

Run from the backend folder (with the virtual environment active):
    python -m unittest discover -s tests -v
"""
import os
import sys

# Make the backend folder importable (so "import app" works).
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Safe settings for every test run. They are set BEFORE config.py loads .env,
# and load_dotenv() never overwrites a variable that already exists, so:
#   - no real emails are sent (OTP is returned in the response instead)
#   - the Brevo API is never called
os.environ["MAIL_DEBUG_MODE"] = "true"
os.environ["BREVO_API_KEY"] = ""
