"""Compare instruction sizes. No Claude credentials or inference required."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
LIMITS = {"catalog.combined": 1000, "catalog": 100, "help": 350, "help.quick": 500,
          "help.adaptive": 1200, "impact-mode": 800}
SPECIALTY = 750
REFERENCE = 1200


def read_skills(revision=None):
    if not revision:
        root = ROOT / "skills"
        return {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8")
                for p in sorted(root.rglob("*.md"))}

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True)

    commit = git("rev-parse", "--verify", "--end-of-options", revision + "^{commit}").strip()
    files = git("ls-tree", "-r", "--name-only", commit, "skills").splitlines()
    return {p.removeprefix("skills/"): git("show", f"{commit}:{p}")
            for p in files if p.endswith(".md")}


def measure(files, count, *, legacy_help=False):
    """Count only the skills index, entry bodies, guides and named reading paths."""
    sizes = {}
    index = []
    for path, text in sorted(files.items()):
        name, part = path.split("/", 1)
        if part != "SKILL.md":
            if part != "guide.md":
                sizes[path] = count(text.strip())
            continue
        _, meta, body = text.split("---\n", 2)
        fields = dict(line.split(": ", 1) for line in meta.splitlines() if ": " in line)
        if fields.get("disable-model-invocation") != "true":
            description = fields["description"].strip('"')
            index.append(f"/istack:{name} - {description}")
        sizes[name] = count(body.strip())
        guide = f"{name}/guide.md"
        if guide in files:
            sizes[name] += count(files[guide].strip())

    sizes["catalog"] = count("\n".join(index))
    # In 0.7 the three references below were mandatory even for straightforward requests.
    quick = sizes["help"] + sizes.get("help/references/handoff.md", 0)
    if legacy_help:
        quick += sum(sizes[f"help/references/{ref}.md"] for ref in ("prompt", "sharpen", "routing"))
    sizes["help.quick"] = quick
    sizes["help.adaptive"] = quick + sizes["help/references/grill.md"]
    return sizes


def limit(name):
    return LIMITS.get(name, REFERENCE if "/" in name else SPECIALTY)


def report(current, previous):
    print("### Contexto do istack · o200k_base\n")
    print("| Instruções | Antes | Agora | Δ | Limite |")
    print("|---|---:|---:|---:|---:|")
    for key in sorted(current.keys() | previous.keys()):
        old, new = previous.get(key), current.get(key)
        delta = f"{new-old:+d}" if old is not None and new is not None else "—"
        print(f"| {key} | {old if old is not None else '—'} | "
              f"{new if new is not None else '—'} | {delta} | {limit(key)} |")
    print("\nRotas de referência, sem histórico, ferramentas ou inferência. "
          "O catálogo é uma estimativa local. Não some linhas que compartilham instruções.")
    return [key for key, n in current.items() if n > limit(key)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Commit usado apenas para a comparação")
    args = parser.parse_args()
    try:
        import tiktoken
    except ImportError:
        sys.exit("Para medir tokens, instale tiktoken==0.12.0 no ambiente de desenvolvimento.")
    encoder = tiktoken.get_encoding("o200k_base")

    def count(text):
        return len(encoder.encode_ordinary(text))

    current = measure(read_skills(), count)
    bundled = []
    for file in sorted((ROOT / "vendor/pstack/skills").glob("*/SKILL.md")):
        meta = file.read_text().split("---\n", 2)[1].splitlines()
        if "disable-model-invocation: true" not in meta:
            description = next(line.split(": ", 1)[1] for line in meta if line.startswith("description: "))
            bundled.append(f"/pstack:{file.parent.name} - " + description.strip('"'))
    current["catalog.combined"] = current["catalog"] + count("\n".join(bundled))
    previous = {}
    if args.base and not re.fullmatch("0+", args.base):
        before = read_skills(args.base)
        if "help/references/grill.md" in before:
            manifest = subprocess.check_output(
                ["git", "show", "--end-of-options", f"{args.base}:.claude-plugin/plugin.json"],
                cwd=ROOT, text=True)
            previous = measure(before, count, legacy_help=json.loads(manifest)["version"] in
                               {"0.6.0", "0.7.0"})
    exceeded = report(current, previous)
    if exceeded:
        sys.exit("Orçamento excedido em " + ", ".join(exceeded))


if __name__ == "__main__":
    main()
