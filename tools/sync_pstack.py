"""Build the two-host pstack distribution from a pinned Git commit."""
import argparse
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "integrations/pstack"
POLICY = json.loads((CONFIG / "invocation-policy.json").read_text())
DEST = ROOT / "vendor/pstack"


def build(repo, out):
    pin = (CONFIG / "version.lock").read_text().strip()
    if not re.fullmatch("[0-9a-f]{40}", pin):
        raise ValueError("Invalid upstream commit")
    archive = subprocess.check_output(["git", "-C", repo, "archive", pin, "LICENSE",
                                       "README.md", "skills", "agents", "docs", "assets",
                                       "mirror-assets", "plugin.json"])
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for member in tar:
            path = out / member.name
            if not path.resolve().is_relative_to(out.resolve()):
                raise ValueError(member.name)
            if member.isdir():
                continue
            if not member.isfile():
                raise ValueError(member.name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(tar.extractfile(member).read())
            path.chmod(0o755 if member.mode & 0o111 else 0o644)
    manifest = json.loads((out / "plugin.json").read_text())
    upstream = manifest["version"]
    manifest["version"] = POLICY["version"]
    manifest["description"] = f"istack build of pstack {upstream} with selective automatic invocation."
    (out / ".claude-plugin").mkdir()
    (out / ".claude-plugin/plugin.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (out / "ORIGIN.md").write_text(
        f"Based on [backnotprop/pstack {upstream}](https://github.com/backnotprop/pstack/tree/{pin}). "
        "See LICENSE. Generated with tools/sync_pstack.py. The Claude manifest, selected "
        "descriptions and invocation policies differ from upstream.\n")
    for name, description in POLICY["skills"].items():
        folder = out / "skills" / name
        file = folder / "SKILL.md"
        start, meta, body = file.read_text().split("---\n", 2)
        if "disable-model-invocation: true" not in meta.splitlines():
            raise ValueError(f"Review upstream invocation policy for {name}")
        meta = meta.replace("disable-model-invocation: true\n", "")
        meta, count = re.subn(r"^description: .+$", lambda _: "description: " + json.dumps(description),
                              meta, flags=re.M)
        if count != 1:
            raise ValueError(name)
        file.write_text("---\n" + meta + "---\n" + body)
        policy = folder / "agents/openai.yaml"
        if "allow_implicit_invocation: false" not in policy.read_text():
            raise ValueError(name)
        policy.write_text("policy:\n  allow_implicit_invocation: true\n")


def inventory(path):
    return {f.relative_to(path): (f.read_bytes(), bool(f.stat().st_mode & 0o111))
            for f in path.rglob("*") if f.is_file()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        stage = Path(temp) / "pstack"
        build(args.checkout, stage)
        if args.check:
            if inventory(stage) != inventory(DEST):
                raise SystemExit("Generated pstack differs from vendor/pstack")
        else:
            if DEST.exists():
                subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "vendor/pstack"],
                               cwd=ROOT, check=True)
                if subprocess.check_output(["git", "ls-files", "-o", "--", "vendor/pstack"], cwd=ROOT):
                    raise SystemExit("Untracked files in vendor/pstack")
                shutil.rmtree(DEST)
            shutil.copytree(stage, DEST)
