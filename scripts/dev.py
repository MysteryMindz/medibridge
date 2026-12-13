"""Start both local servers; stop children when either exits or Ctrl+C arrives."""
import os
from pathlib import Path
import subprocess
import sys
import time

root = Path(__file__).resolve().parents[1]
python = root / ('.venv/Scripts/python.exe' if os.name == 'nt' else '.venv/bin/python')
npm = 'npm.cmd' if os.name == 'nt' else 'npm'
processes = []
try:
    processes.append(subprocess.Popen([str(python), '-m', 'uvicorn', 'app.main:app', '--app-dir', 'backend', '--host', '127.0.0.1', '--port', '8000'], cwd=root))
    processes.append(subprocess.Popen([npm, 'run', 'dev:frontend'], cwd=root))
    while all(p.poll() is None for p in processes):
        time.sleep(.3)
except KeyboardInterrupt:
    pass
finally:
    for process in processes:
        if process.poll() is None:
            if os.name == 'nt':
                subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'], capture_output=True)
            else:
                process.terminate()
