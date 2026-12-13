"""Start both local servers and stop the process groups on exit."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

root=Path(__file__).resolve().parents[1]
python=root/(".venv/Scripts/python.exe" if os.name=="nt" else ".venv/bin/python")
npm="npm.cmd" if os.name=="nt" else "npm"
processes=[]
exit_code=0
try:
    options={"cwd":root}
    if os.name!="nt": options["start_new_session"]=True
    processes.append(subprocess.Popen([str(python),"-m","uvicorn","app.main:app","--app-dir","backend","--host","127.0.0.1","--port","8000"],**options))
    processes.append(subprocess.Popen([npm,"run","dev:frontend"],**options))
    while all(p.poll() is None for p in processes):
        time.sleep(.3)
    exit_code=next((p.returncode for p in processes if p.returncode is not None),1)
except KeyboardInterrupt:
    pass
finally:
    for process in processes:
        if process.poll() is None:
            if os.name=="nt":
                subprocess.run(["taskkill","/PID",str(process.pid),"/T","/F"],capture_output=True)
            else:
                os.killpg(process.pid,signal.SIGTERM)
            try: process.wait(timeout=5)
            except subprocess.TimeoutExpired: process.kill()
sys.exit(exit_code)

