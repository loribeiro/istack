"""Instalação local por links e conferência da revisão opcional do pstack."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PIN = (ROOT / "integrations/pstack/version.lock").read_text().strip()


def check_pstack(folder):
    path = Path(folder).resolve(strict=True)

    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(path), *args], text=True
        ).strip()

    if Path(git("rev-parse", "--show-toplevel")).resolve() != path:
        raise ValueError("Indique a raiz do checkout do pstack.")
    if git("rev-parse", "HEAD") != PIN:
        raise ValueError(f"Revisão divergente. Esperado {PIN}.")
    if git("status", "--porcelain", "--untracked-files=all", "--", "skills", "agents"):
        raise ValueError("Há alterações nas instruções locais do pstack.")
    for name in ("poteto-mode/SKILL.md", "benchmark-checklist/SKILL.md",
                 "poteto-mode/playbooks/investigation.md"):
        if not (path / "skills" / name).is_file():
            raise ValueError(f"Instrução ausente em {name}.")
    return path


def install(project, *, with_pstack=False):
    project = Path(project).resolve(strict=True)
    dest = project / ".agents" / "skills"
    if not project.is_dir() or dest.parent.is_symlink() or dest.is_symlink():
        raise ValueError("Use uma pasta de projeto com destino local.")
    pending = []
    sources = sorted(p.parent for p in (ROOT / "skills").glob("*/SKILL.md"))
    if with_pstack:
        sources.extend(sorted(p.parent for p in (ROOT / "vendor/pstack/skills").glob("*/SKILL.md")))
    if len({p.name for p in sources}) != len(sources):
        raise ValueError("Conflito entre nomes de skills.")
    for source in sources:
        target = dest / source.name
        if target.is_symlink() and target.resolve() == source:
            continue
        if os.path.lexists(target):
            raise ValueError(f"Destino ocupado, nenhum link criado. {target}")
        pending.append((target, source))
    dest.mkdir(parents=True, exist_ok=True)
    for target, source in pending:
        target.symlink_to(os.path.relpath(source, dest), target_is_directory=True)
    return len(pending)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check-pstack", metavar="PASTA")
    group.add_argument("--project", metavar="PASTA")
    parser.add_argument("--with-pstack", action="store_true", help="Inclui as skills incorporadas no projeto")
    args = parser.parse_args()
    if args.with_pstack and not args.project:
        parser.error("--with-pstack requer --project")
    try:
        if args.check_pstack is not None:
            print(check_pstack(args.check_pstack))
        else:
            print(f"{install(args.project, with_pstack=args.with_pstack)} links criados no projeto.")
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))


if __name__ == "__main__":
    main()
