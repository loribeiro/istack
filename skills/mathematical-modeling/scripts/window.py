"""Exact single-window selection for small, independent, ready jobs."""
import argparse
from itertools import combinations
import json


def solve(window, cleanup, items):
    if any(type(x) is not int or x < 0 for x in (window, cleanup)):
        raise ValueError("Janela e limpeza devem ser inteiros não negativos.")
    if len(items) > 18:
        raise ValueError("Máximo de 18 itens.")
    names = set()
    for name, duration, value in items:
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("Identificador vazio ou repetido.")
        if type(duration) is not int or duration <= 0 or type(value) is not int:
            raise ValueError("Duração inteira positiva e valor inteiro obrigatórios.")
        names.add(name)

    best, count, plans = 0, 0, []
    for size in range(len(items) + 1):
        for group in combinations(items, size):
            used = sum(row[1] for row in group) + (cleanup if group else 0)
            if used > window:
                continue
            value = sum(row[2] for row in group)
            if value < best:
                continue
            if value > best:
                best, count, plans = value, 0, []
            count += 1
            if len(plans) < 5:
                plans.append({"items": [row[0] for row in group], "slack": window - used})
    return {"value": best, "optimal_count": count, "plans": plans}


def parse_item(text):
    try:
        name, pair = text.split("=", 1)
        duration, value = map(int, pair.split(","))
        return name.strip(), duration, value
    except ValueError as error:
        raise argparse.ArgumentTypeError("Use nome=duração,valor") from error


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("window", type=int)
    cli.add_argument("cleanup", type=int)
    cli.add_argument("items", nargs="*", type=parse_item)
    args = cli.parse_args()
    try:
        print(json.dumps(solve(args.window, args.cleanup, args.items), ensure_ascii=False))
    except ValueError as error:
        cli.error(str(error))
