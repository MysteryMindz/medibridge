"""Create local demo credentials without printing or committing them."""
from pathlib import Path
import json
import secrets

root = Path(__file__).resolve().parents[1]
target = root / '.local/sessions.json'
target.parent.mkdir(exist_ok=True)
if not target.exists():
    target.write_text(json.dumps({secrets.token_urlsafe(32): {'role': role, 'patient_id': 'demo-patient', 'actor': f'demo-{role}'} for role in ('reviewer','patient','caregiver')}, indent=2))
print('Local session file ready at .local/sessions.json. Treat its keys as passwords; do not share or commit.')
