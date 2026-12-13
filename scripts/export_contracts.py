"""Export authoritative request schemas and OpenAPI for teammate clients."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
from app.main import create_app
from app.core.models import DraftInput, DraftPatch, Approval, Enrollment, Validation, ReportInput

(ROOT / 'contracts').mkdir(exist_ok=True)
(ROOT / 'contracts/openapi.json').write_text(json.dumps(create_app().openapi(), indent=2) + '\n')
for model in (DraftInput, DraftPatch, Approval, Enrollment, Validation, ReportInput):
    (ROOT / f'contracts/{model.__name__}.schema.json').write_text(json.dumps(model.model_json_schema(), indent=2) + '\n')
