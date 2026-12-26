"""Descriptive bounds for baseline minus candidate violation rates, in pp."""
import argparse
from fractions import Fraction
import json


def rate(total, failures, unknown):
    if any(type(x) is not int or x < 0 for x in (total, failures, unknown)):
        raise ValueError("Contagens devem ser inteiros não negativos.")
    if not total or failures + unknown > total:
        raise ValueError("Coorte vazia ou categorias incompatíveis.")
    return Fraction(100 * failures, total), Fraction(100 * (failures + unknown), total)


def bounds(baseline, candidate, minimum_pp):
    threshold = Fraction(str(minimum_pp))
    if not 0 <= threshold <= 100:
        raise ValueError("Redução mínima entre 0 e 100 pontos percentuais.")
    a, b = rate(*baseline), rate(*candidate)
    lower, upper = a[0] - b[1], a[1] - b[0]
    if lower >= threshold:
        status = "atingido_em_todos_os_completamentos"
    elif upper < threshold:
        status = "abaixo_em_todos_os_completamentos"
    else:
        status = "inconclusivo"
    return {
        "baseline_pct": list(map(float, a)),
        "candidate_pct": list(map(float, b)),
        "improvement_pp": [float(lower), float(upper)],
        "minimum_pp": float(threshold),
        "descriptive_status": status,
        "scope": "Coortes observadas. Sem inferência causal, intervalo de confiança ou decisão de expansão."
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for flag in ("--baseline", "--candidate"):
        cli.add_argument(flag, nargs=3, type=int, required=True,
                         metavar=("TOTAL", "FAILURES", "UNKNOWN"))
    cli.add_argument("--minimum-pp", required=True)
    args = cli.parse_args()
    try:
        print(json.dumps(bounds(args.baseline, args.candidate, args.minimum_pp), ensure_ascii=False))
    except (ValueError, ZeroDivisionError) as error:
        cli.error(str(error))
