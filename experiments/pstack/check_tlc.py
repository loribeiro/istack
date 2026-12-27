"""Run statechart against two temporary variants of the shipped Counter model."""
from pathlib import Path
import subprocess
import tempfile

scripts = Path(__file__).resolve().parents[2] / "vendor/pstack/skills/statechart/scripts"
original = (scripts / "test/corpus/Counter/Counter.tla").read_text()
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "Counter.cfg").write_text(
        "SPECIFICATION Spec\nINVARIANT Low\nPROPERTY StaysSmall\nCHECK_DEADLOCK FALSE\n")
    for name, model, expected in [
        ("broken", original, ["Low breaks", "shortest path has 2 steps", "Inc: 2"]),
        ("fixed", original.replace("x < 3", "x < 1"), ["2 states", "Low, StaysSmall"]),
    ]:
        (d / "Counter.tla").write_text(model)
        result = subprocess.run([scripts / "statechart", "Counter.tla", "--out", name],
                       cwd=d, timeout=180)
        if result.returncode != (1 if name == "broken" else 0):
            raise SystemExit(f"Unexpected statechart exit code {result.returncode} for {name}")
        report = (d / name / "report.md").read_text()
        if not all(item in report for item in expected):
            raise SystemExit(report)
