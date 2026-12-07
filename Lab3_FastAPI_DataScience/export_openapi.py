"""Save the OpenAPI specification that FastAPI generates to openapi.json.

FastAPI builds the same document at /openapi.json while the server runs; this saves a copy for the repository.
"""
import json
from pathlib import Path

from main import app

out = Path(__file__).parent / "openapi.json"
out.write_text(json.dumps(app.openapi(), indent=2), encoding="utf-8")
print("saved", out)
