"""
Load your private NASA API key without putting it in the code.

The key is read, in order, from:
  1. the NASA_API_KEY environment variable
  2. a .env file in the repository root or in this folder, with a line like
       NASA_API_KEY=your-key-here

.env files are listed in .gitignore, so the key never goes to GitHub.
Copy .env.example to .env and paste your key from https://api.nasa.gov.
Anyone else who downloads the code uses their own key, or NASA's DEMO_KEY.
"""

import os
from pathlib import Path

DEMO_KEY = "DEMO_KEY"
_HERE = Path(__file__).resolve().parent
_ENV_FILES = [_HERE.parent / ".env", _HERE / ".env"]


def load_env():
    """Copy KEY=value lines from any .env file into the environment (existing values win)."""
    for path in _ENV_FILES:
        if not path.is_file():
            continue
        for line in path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip().removeprefix("export ").strip()
            value = value.strip().strip('"').strip("'")
            if key and value:
                os.environ.setdefault(key, value)


def nasa_api_key():
    """Your NASA API key, or NASA's shared DEMO_KEY (rate-limited) if none is set."""
    load_env()
    key = os.environ.get("NASA_API_KEY", "").strip()
    if not key:
        print("No NASA_API_KEY found; using NASA's DEMO_KEY (rate-limited). See .env.example.")
        return DEMO_KEY
    return key
