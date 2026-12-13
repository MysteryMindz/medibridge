"""Serve a built frontend and API together on loopback by default."""
import argparse
from pathlib import Path
import sys
import uvicorn

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"backend"))
parser=argparse.ArgumentParser()
parser.add_argument("--host",default="127.0.0.1")
parser.add_argument("--port",type=int,default=8000)
args=parser.parse_args()
if not (root/"frontend/dist/index.html").exists():
    raise SystemExit("Build frontend first: npm run build")
from app.main import app
uvicorn.run(app,host=args.host,port=args.port)

