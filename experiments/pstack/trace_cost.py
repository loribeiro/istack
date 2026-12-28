"""Benchmark local hook process overhead using synthetic events in a disposable home."""

import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

root = Path(__file__).resolve().parents[2]
command = [sys.executable, "-IB", root / "tools/observability/cli.py"]
with tempfile.TemporaryDirectory() as home:
    env = dict(HOME=home, PATH=os.environ["PATH"])
    subprocess.run([*command, "enable"], cwd=home, env=env, check=True)
    samples = []
    for i in range(10):
        for event in ["UserPromptSubmit", "PreToolUse", "PostToolUse", "Stop"]:
            payload = json.dumps(
                dict(
                    hook_event_name=event,
                    session_id="test",
                    cwd=home,
                    prompt="/istack:impact-mode example",
                    tool_name="Skill" if "Tool" in event else "",
                    tool_input={"skill": "pstack:how"},
                    tool_response={"success": True},
                    tool_use_id=str(i),
                )
            )
            start = time.perf_counter()
            subprocess.run(
                [*command, "hook"],
                input=payload,
                text=True,
                cwd=home,
                env=env,
                check=True,
                capture_output=True,
            )
            samples.append((time.perf_counter() - start) * 1000)
    reports = list(Path(home).rglob("report.md"))
    assert len(reports) == 10 and all("skill.started" in f.read_text() for f in reports)
    print(
        f"{len(samples)} hooks, median {statistics.median(samples):.1f} ms, "
        f"p95 {sorted(samples)[math.ceil(len(samples) * 0.95) - 1]:.1f} ms"
    )
