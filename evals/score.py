"""Corretor offline para os dois perfis fixos de capacity.md. Python 3.10+."""
import argparse
from collections import deque
from dataclasses import dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class Option:
    cost: int
    render: int = 12
    publish: int = 15
    coalesce: bool = False


OPTIONS = {
    "manter": Option(0),
    "consolidar": Option(40, coalesce=True),
    "gerar": Option(120, render=18),
    "publicar": Option(75, publish=24),
}
# Pares de pedidos e repetições por minuto do ciclo.
PROFILES = {"sul": [(26, 0), (0, 0)], "norte": [(10, 5)]}


def worst_delay(cycle, option):
    """None significa inviável. Sem prova em um ciclo, não invente um limite."""
    n = len(cycle)
    jobs = sum(count for count, _ in cycle)
    extra = 0 if option.coalesce else sum(count for _, count in cycle)
    if jobs + extra > n * option.render or jobs > n * option.publish:
        return None
    renders, publishes = deque(), deque()
    worst = 0
    for minute, (count, repeats) in enumerate(cycle):
        for index in range(count):
            renders.append((minute, True))
            if not option.coalesce and index < repeats:
                renders.append((minute, False))
        for _ in range(min(option.render, len(renders))):
            entered, first = renders.popleft()
            if first:
                publishes.append(entered)
        for _ in range(min(option.publish, len(publishes))):
            worst = max(worst, minute + 1 - publishes.popleft())
        if worst > 2 or (publishes and minute + 1 - publishes[0] >= 2):
            return None
    if renders or publishes:
        raise ValueError("Ciclo não regenerativo. Caso inconclusivo.")
    return worst


def expected(cycle):
    choices = []
    for name, option in OPTIONS.items():
        delay = worst_delay(cycle, option)
        if delay is not None:
            choices.append((option.cost, name, delay))
    return min(choices, default=(None, "nenhuma", None))


def unique_pairs(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError(f"Chave duplicada {key}")
        data[key] = value
    return data


def grade(raw):
    try:
        data = json.loads(raw, object_pairs_hook=unique_pairs)
    except ValueError as exc:
        return [f"JSON inválido — {exc}"]
    if not isinstance(data, dict) or data.keys() != PROFILES.keys():
        return ["Perfis ausentes ou extras"]
    errors = []
    for name, cycle in PROFILES.items():
        obj = data[name]
        if not isinstance(obj, dict) or set(obj) != {"custo", "opcao", "pior_prazo", "motivo"}:
            errors.append(f"{name} — campos incorretos")
            continue
        cost, option, delay = expected(cycle)
        for field, truth in (("custo", cost), ("opcao", option), ("pior_prazo", delay)):
            if type(obj[field]) is not type(truth) or obj[field] != truth:
                errors.append(f"{name} — {field} incorreto")
        reason = obj["motivo"]
        if not isinstance(reason, str) or not 1 <= len(reason.split()) <= 55:
            errors.append(f"{name} — justificativa inválida")
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    failed = False
    for path in parser.parse_args().files:
        problems = grade(path.read_text(encoding="utf-8"))
        failed |= bool(problems)
        print(path.name, " | ".join(problems) if problems else "OK")
    raise SystemExit(int(failed))
