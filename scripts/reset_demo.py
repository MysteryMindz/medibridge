"""Archive the fictional database; never remove session credentials."""
import argparse
import os
from pathlib import Path
from datetime import datetime,timezone

parser=argparse.ArgumentParser()
parser.add_argument("--confirm-offline",action="store_true",help="Confirm the app server is stopped.")
args=parser.parse_args()
if not args.confirm_offline: raise SystemExit("Stop the server, then pass --confirm-offline.")
root=Path(__file__).resolve().parents[1]
data=Path(os.environ.get("MEDIBRIDGE_DATA_DIR",str(root/".local"))).resolve()
source=(data/"medibridge.db").resolve()
target=(data/("archived-demo-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".db")).resolve()
if source.parent!=data or target.parent!=data: raise SystemExit("Unsafe database location.")
if source.exists():
    if target.exists(): raise SystemExit("Archive target already exists.")
    source.rename(target)
    print("Previous fictional database archived:",target.name)
else:
    print("No database exists. Start the app to create one.")

