import os
from pathlib import Path
from uuid import uuid4

STORAGE_ROOT = os.getenv("STORAGE_PATH", "/data/storage")

def ensure_storage():
    Path(STORAGE_ROOT).mkdir(parents=True, exist_ok=True)

def get_doc_version_path(client_name, case_id, document_id, version_no, filename):
    # safe folder: STORAGE_ROOT/client_name/case_id/document_id/v{n}/filename
    client_safe = "".join(c for c in client_name if c.isalnum() or c in " _-").strip() or "client"
    base = Path(STORAGE_ROOT) / client_safe / case_id / document_id / f"v{version_no}"
    base.mkdir(parents=True, exist_ok=True)
    return str(base / filename)
