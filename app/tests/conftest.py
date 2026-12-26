"""Every test run uses its own database and never sees a real API key."""

import os
import tempfile
from pathlib import Path

os.environ["SVARA_DB_PATH"] = str(Path(tempfile.mkdtemp(prefix="svara-test-")) / "test.sqlite3")
os.environ.pop("GEMINI_API_KEY", None)
os.environ["SVARA_LAB"] = "1"  # the older features keep their own tests; test_product_scope.py checks the default, which is off
