"""Test a local Claude Code installation with a disposable home and configuration."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def check(work):
    binary = shutil.which("claude")
    if not binary:
        raise SystemExit("Claude Code não encontrado no PATH.")
    cli = str(Path(binary).absolute())
    env = {k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "SystemRoot") if k in os.environ}
    env.update(HOME=str(work), CLAUDE_CONFIG_DIR=str(work / ".claude"),
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", NO_COLOR="1")

    def plugin(*args):
        result = subprocess.run([cli, "plugin", *args], cwd=work, env=env,
                                capture_output=True, text=True, timeout=90)
        if result.returncode:
            raise SystemExit(result.stdout + result.stderr)
        return result.stdout

    # Include exactly tracked paths, even when the developer has local links or caches.
    source = work / "marketplace"
    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).split(b"\0")
    for raw in filter(None, paths):
        path = Path(os.fsdecode(raw))
        if (ROOT / path).is_symlink():
            raise SystemExit(f"Link inesperado na distribuição: {path}")
        (source / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, source / path)
    for filename in ("plugin.json", "marketplace.json"):
        print(plugin("validate", "--strict", str(source / ".claude-plugin" / filename)).strip())
    manifest = json.loads((source / ".claude-plugin/plugin.json").read_text())
    plugin("marketplace", "add", str(source))
    plugin("install", "istack@istack")
    entries = json.loads(plugin("list", "--json"))
    matches = [p for p in entries if p["id"] == "istack@istack" and p["enabled"]
               and p["version"] == manifest["version"]]
    if len(matches) != 1:
        raise SystemExit("Plugin ausente, desativado ou em outra versão.")
    installed = Path(matches[0]["installPath"]).resolve()
    if not installed.is_relative_to(work.resolve()):
        raise SystemExit("Instalação fora da configuração descartável.")
    for folder in ("skills", "tools", "integrations"):
        for file in (source / folder).rglob("*"):
            if file.is_file() and file.read_bytes() != (installed / file.relative_to(source)).read_bytes():
                raise SystemExit(f"Conteúdo divergente no pacote: {file.name}")
    details = plugin("details", "istack@istack")
    names = sorted(f.parent.name for f in (source / "skills").glob("*/SKILL.md"))
    if not names or any(name not in details for name in names):
        raise SystemExit(f"Inventário de skills incompleto.\n{details}")
    print(f"istack {manifest['version']} · {len(names)} skills reconhecidas.")
    plugin("uninstall", "istack@istack")
    plugin("marketplace", "remove", "istack")
    if any(p["id"] == "istack@istack" for p in json.loads(plugin("list", "--json"))):
        raise SystemExit("O plugin ainda consta na lista de instalações.")


if __name__ == "__main__":
    with TemporaryDirectory(prefix="istack-claude-") as folder:
        check(Path(folder))
