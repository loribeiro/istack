"""Run the common panel and calibration under a single allowance."""

import argparse
import fcntl
import os
from paired import ROOT, live
from review import report
from calibrate import main as calibration

if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", required=True)
    args = parser.parse_args()
    root = ROOT / ".opus-runs/rc2"
    root.mkdir(parents=True, exist_ok=True)
    if not (root / "abc").exists():
        (root / "abc").symlink_to("../abc", target_is_directory=True)
    with (root / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        live(root / "candidate", 15, candidate=True)
        report(root, candidate=True)
        calibration(root, 15)
