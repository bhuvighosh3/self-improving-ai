"""Point Firestore at the team project during tests.

Settings reads SIA_ variables from the environment only (not .env), so without this the Firestore
client falls back to the machine's default ADC project, where Firestore is usually disabled, and
every test that imports the dashboard or the agents fails at import time.
"""

import os

TEAM_FIRESTORE_PROJECT = "self-improving-ai-513915"

os.environ.setdefault("SIA_GOOGLE_CLOUD_PROJECT", TEAM_FIRESTORE_PROJECT)
