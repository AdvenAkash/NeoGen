
import subprocess, tempfile, os, sys
from typing import Tuple

def run_python_code_and_capture(py_code: str) -> Tuple[int, str, str]:
    with tempfile.TemporaryDirectory() as td:
        script = os.path.join(td, "prog.py")
        with open(script, "w", encoding="utf-8") as f:
            f.write(py_code)
        p = subprocess.run([sys.executable, script], capture_output=True, text=True)
        return p.returncode, p.stdout, p.stderr

def compare_output(actual: str, expected: str) -> Tuple[bool, str]:
    # Normalize line endings and trailing spaces
    a = actual.strip().replace("\r\n", "\n")
    e = expected.strip().replace("\r\n", "\n")
    ok = a == e
    diff = "" if ok else f"--- expected ---\n{e}\n--- actual ---\n{a}\n"
    return ok, diff
