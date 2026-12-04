"""Content-addressed, committed pre-registration."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
FILES = ["preregistration/settings.json", "preregistration/PROTOCOL.md", "src/yardstick/primary.py"]


def settings():
    return json.loads((ROOT / FILES[0]).read_text())


def fingerprint():
    h = hashlib.sha256()
    for name in FILES:
        value = (ROOT / name).read_bytes()
        if name.endswith(".json"):
            value = json.dumps(json.loads(value), sort_keys=True, separators=(",", ":")).encode()
        h.update(name.encode() + b"\0" + value + b"\0")
    return h.hexdigest()


def verify(real=False):
    expected = (ROOT / "preregistration/SHA256").read_text().strip()
    if fingerprint() != expected:
        raise RuntimeError("Frozen protocol fingerprint mismatch")
    if real:
        names = FILES + ["preregistration/SHA256"]
        for name in names:
            committed = subprocess.check_output(["git", "show", f"HEAD:{name}"], cwd=ROOT)
            if committed != (ROOT / name).read_bytes():
                raise RuntimeError("Commit frozen files before real-data run")
        if subprocess.check_output(["git", "status", "--porcelain", "--", "src", "preregistration"], cwd=ROOT):
            raise RuntimeError("Commit implementation before real-data run")
    return expected
