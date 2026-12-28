"""Test a local Claude Code installation with a disposable home and configuration."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from sync_pstack import POLICY, DEST

ROOT = Path(__file__).resolve().parents[1]


def check_catalog(cli, work, env):
    """Read /context locally in a disposable profile, with no live inference endpoint."""
    config = work / ".claude/settings.json"
    original = config.read_text()
    settings = json.loads(original)
    isolated = dict(env, ANTHROPIC_BASE_URL="http://127.0.0.1:1",
                    ANTHROPIC_API_KEY="offline-placeholder", NO_PROXY="127.0.0.1",
                    no_proxy="127.0.0.1")
    totals = []
    try:
        for enabled in (False, True):
            for name in ("istack", "pstack"):
                settings["enabledPlugins"][name+"@istack"] = enabled
            config.write_text(json.dumps(settings))
            table = subprocess.check_output(
                [cli, "-p", "--model", "claude-opus-5-6", "--no-session-persistence", "/context"],
                cwd=work, env=isolated, text=True, timeout=45)
            row = re.search(r"\| Skills \| ([0-9.,]+)(k?) \|", table)
            if not row:
                raise SystemExit("Formato de /context ou catálogo base incompatível.")
            names = set(re.findall(r"\| (\S+) \| Plugin \(istack\) \|", table))
            expected = {"impact-mode", "help"} if enabled else set()
            if names != expected:
                raise SystemExit(f"Catálogo inesperado do istack: {sorted(names)}")
            deps = set(re.findall(r"\| (\S+) \| Plugin \(pstack\) \|", table))
            if deps != (set(POLICY["skills"]) | {"setup-pstack"} if enabled else set()):
                raise SystemExit(f"Catálogo inesperado do pstack: {sorted(deps)}")
            totals.append((row[1]+row[2], int(float(row[1])*1000) if row[2] else int(row[1].replace(",", "")), 50 if row[2] else 0))
    finally:
        config.write_text(original)
    base, both = totals
    delta = both[1] - base[1]
    print(f"Skills nativas {base[0]} · com ambos {both[0]} · diferença estimada {delta}")
    if delta <= 0 or delta + base[2] + both[2] > 1000:
        raise SystemExit("Catálogo combinado acima do limite ou leitura inválida.")


def check(work, *, context=False):
    binary = shutil.which("claude")
    if not binary:
        raise SystemExit("Claude Code não encontrado no PATH.")
    cli = str(Path(binary).absolute())
    # The dependency is public. Respect network settings without passing account tokens.
    keep = {"PATH", "LANG", "LC_ALL", "SYSTEMROOT", "HTTPS_PROXY", "HTTP_PROXY",
            "ALL_PROXY", "NO_PROXY", "GIT_SSL_CAINFO", "SSL_CERT_FILE"}
    env = {k: v for k, v in os.environ.items() if k.upper() in keep}
    env.update(HOME=str(work), CLAUDE_CONFIG_DIR=str(work / ".claude"),
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", NO_COLOR="1",
               CLAUDE_CODE_PLUGIN_PREFER_HTTPS="1", GIT_TERMINAL_PROMPT="0")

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

    def installed_plugin(name):
        matches = [p for p in entries if p["id"] == f"{name}@istack"]
        if len(matches) != 1 or not matches[0]["enabled"] or matches[0].get("errors"):
            raise SystemExit(f"Instalação inválida de {name}: {matches}")
        path = Path(matches[0]["installPath"]).resolve(strict=True)
        if not path.is_relative_to(work.resolve()):
            raise SystemExit("Instalação fora da configuração descartável.")
        return path, matches[0]["version"]

    installed, version = installed_plugin("istack")
    dependency, dep_version = installed_plugin("pstack")
    if version != manifest["version"] or installed == dependency:
        raise SystemExit("Versão do istack ou diretório da dependência incorreto.")
    if dep_version != POLICY["version"]:
        raise SystemExit(f"Versão inesperada {dep_version}")
    for file in DEST.rglob("*"):
        if file.is_file() and (dependency / file.relative_to(DEST)).read_bytes() != file.read_bytes():
            raise SystemExit(f"Pacote divergente em {file}")
    for folder in ("skills", "tools", "integrations", "hooks", "schemas"):
        for file in (source / folder).rglob("*"):
            if file.is_file() and file.read_bytes() != (installed / file.relative_to(source)).read_bytes():
                raise SystemExit(f"Conteúdo divergente no pacote: {file.name}")
    for name, path, release, count in (("istack", installed, version, 18),
                                       ("pstack", dependency, dep_version, 60)):
        details = plugin("details", f"{name}@istack")
        files = list((path / "skills").glob("*/SKILL.md"))
        names = {f.parent.name for f in files}
        if len(names) != count or not names.issubset(set(re.findall(r"[a-z0-9-]+", details))):
            raise SystemExit(f"Inventário de skills incompleto.\n{details}")
        if name == "pstack":
            adapter = (installed / "skills/impact-mode/references/pstack.md").read_text()
            guide = "\n".join(f.read_text() for f in (installed / "skills/help").rglob("*.md"))
            commands = set(re.findall(r"/pstack:([a-z0-9-]+)", adapter + "\n" + guide))
            if "poteto-mode" not in commands or not commands.issubset(names):
                raise SystemExit(f"Comandos do adaptador divergentes: {commands - names}")
            manual = {f.parent.name for f in files
                      if "disable-model-invocation: true" in f.read_text().split("---", 2)[1]}
            if manual != names - {"setup-pstack"} - set(POLICY["skills"]):
                raise SystemExit("Revise as regras de invocação do pstack.")
        print(f"{name} {release} · {len(names)} skills reconhecidas.")
    if context:
        check_catalog(cli, work, env)
    plugin("uninstall", "istack@istack")
    plugin("marketplace", "remove", "istack")
    if json.loads(plugin("list", "--json")):
        raise SystemExit("O plugin ainda consta na lista de instalações.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", action="store_true",
                        help="Compare a categoria Skills no /context do Claude Code 2.1.153.")
    with TemporaryDirectory(prefix="istack-claude-") as folder:
        check(Path(folder), context=parser.parse_args().context)
