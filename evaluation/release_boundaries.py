"""Reproducible report for C-authored API failure fixtures; no external calls.
Run from any directory: python evaluation/release_boundaries.py
Exit status is pytest's status. Output contains case IDs/status, not request data.
"""
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET


def main():
    root=Path(__file__).resolve().parents[1]
    command=[sys.executable,"-m","pytest","-q","backend/tests/providers/test_release_boundaries.py"]
    with tempfile.TemporaryDirectory(prefix="medibridge-boundaries-") as directory:
        xml=Path(directory)/"results.xml"
        started=time.perf_counter()
        completed=subprocess.run([*command,"--junitxml="+str(xml)],cwd=root,capture_output=True,text=True)
        elapsed=time.perf_counter()-started
        cases=[]
        if xml.exists():
            for case in ET.parse(xml).iter("testcase"):
                state="failed" if case.find("failure") is not None else "error" if case.find("error") is not None else "skipped" if case.find("skipped") is not None else "passed"
                cases.append({"case":case.attrib["name"],"status":state})
        report={"kind":"offline_API_failure_fixtures","python":platform.python_version(),
            "command":"python -m pytest -q backend/tests/providers/test_release_boundaries.py",
            "attempted":len(cases),"passed":sum(c["status"]=="passed" for c in cases),
            "failed":sum(c["status"] in {"failed","error"} for c in cases),
            "skipped":sum(c["status"]=="skipped" for c in cases),"pytest_exit_code":completed.returncode,
            "suite_seconds":round(elapsed,3),"live_provider_calls":0,"cases":cases,
            "limitations":"Synthetic API boundaries, not measured Tamil comprehension, phone behavior, clinical outcomes, model quality or provider latency."}
        print(json.dumps(report,indent=2))
        if not cases:
            print("No test cases collected; inspect pytest locally.",file=sys.stderr)
        return completed.returncode if completed.returncode else (0 if cases else 1)


if __name__=="__main__":
    raise SystemExit(main())
