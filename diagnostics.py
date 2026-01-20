import subprocess
from datetime import datetime, timezone

# This dictionary is version controlled. Adding a diagnostic changes dashboard behavior.
DIAGNOSTICS = {
    "uptime": {
        "label": "Uptime",
        "args": ["uptime"],
    }
}

def _run(args):
    ran_at = datetime.now(timezone.utc).isoformat()
    try:
        completed = subprocess.run(args, capture_output=True, text=True, timeout=3, check=False)
        return {
            "ran_at": ran_at,
            "args": args,
            "returncode": completed.returncode,
            "stdout": completed.stdout,
            "stderr": completed.stderr,
        }
    except Exception as err:
        return {
            "ran_at": ran_at,
            "args": args,
            "returncode": None,
            "stdout": "",
            "stderr": f"{type(err).__name__}: {err}",
        }

def run_diagnostic(key):
    diag = DIAGNOSTICS[key]
    result = _run(diag["args"])
    result["key"] = key
    result["label"] = diag["label"]
    return result
