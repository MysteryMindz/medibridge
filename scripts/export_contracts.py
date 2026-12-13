"""Export authoritative API and provider-port contracts."""
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"backend"))
from app.main import create_app
from app.core.models import DraftInput,DraftPatch,Approval,Enrollment,Validation,ReportInput
from app.core.ports import ExtractionResult,SelectionContext,SelectionDecision
from app.core.review_models import TaskInput,AttemptInput,VariantInput,HelpInput

(ROOT/"contracts").mkdir(exist_ok=True)
(ROOT/"contracts/openapi.json").write_text(json.dumps(create_app().openapi(),indent=2)+"\n",encoding="utf-8")
for model in (DraftInput,DraftPatch,Approval,Enrollment,Validation,ReportInput,ExtractionResult,SelectionContext,SelectionDecision,TaskInput,AttemptInput,VariantInput,HelpInput):
    (ROOT/f"contracts/{model.__name__}.schema.json").write_text(json.dumps(model.model_json_schema(),indent=2)+"\n",encoding="utf-8")

