"""Cenário sintético por minuto. Cada tentativa repetida tem efeito idêntico."""
from collections import deque
from dataclasses import dataclass
from math import ceil


@dataclass(frozen=True)
class Plan:
    render: int = 12
    publish: int = 9
    dedupe: bool = False


def run(plan, *, minutes=60, arrivals=10, repeats=5, deadline=10):
    if min(minutes, plan.render, plan.publish, deadline) <= 0 or not 0 <= repeats <= arrivals:
        raise ValueError("Capacidades, duração e prazo positivos. Repetições entre 0 e chegadas.")
    jobs, ready = deque(), deque()
    submitted, delivered = {}, {}
    seen = set()
    attempts = tick = 0
    while tick < minutes or jobs or ready:
        if tick < minutes:
            for index in range(arrivals):
                key = (tick, index)
                submitted[key] = tick
                jobs.append(key)
                if index < repeats and not plan.dedupe:
                    jobs.append(key)
        for _ in range(min(plan.render, len(jobs))):
            key = jobs.popleft()
            attempts += 1
            if key not in seen:
                seen.add(key)
                ready.append(key)
        for _ in range(min(plan.publish, len(ready))):
            key = ready.popleft()
            delivered[key] = tick + 1
        tick += 1
        if tick == minutes:
            cutoff = dict(waiting=len(jobs), ready=len(ready), published=len(delivered),
                          open=len(submitted) - len(delivered), rendered=len(seen))
    durations = sorted(delivered[k] - t for k, t in submitted.items())
    completed = sorted(finish - submitted[key] for key, finish in delivered.items()
                       if finish <= minutes)
    cutoff["p95_published"] = completed[ceil(0.95 * len(completed)) - 1] if completed else None
    return dict(**cutoff, attempts=attempts, on_time=sum(d <= deadline for d in durations),
                p95=durations[ceil(0.95 * len(durations)) - 1] if durations else None,
                end=tick, delivered=delivered)


PLANS = {
    "Atual": Plan(),
    "Dobrar renderização": Plan(render=24),
    "Consolidar": Plan(dedupe=True),
    "Ampliar publicação": Plan(publish=12),
    "Consolidar e ampliar publicação": Plan(dedupe=True, publish=12),
}


def table():
    yield "| Plano | Tentativas totais | Fila de renderização em 60 min | Fila de publicação em 60 min | Publicados em 60 min | No prazo após drenar | p95 final (min) |"
    yield "|---|---:|---:|---:|---:|---:|---:|"
    for name, policy in PLANS.items():
        row = run(policy)
        yield (f"| {name} | {row['attempts']} | {row['waiting']} | {row['ready']} | "
               f"{row['published']} | {row['on_time']} | {row['p95']} |")


if __name__ == "__main__":
    print("\n".join(table()))
