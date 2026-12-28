"""Measure serialized Claude request bytes locally. No credits or token estimates."""

import json, os, tempfile, threading
from pathlib import Path
from statistics import median
from paired import snapshot, c, ENTRY


def measure():
    with tempfile.TemporaryDirectory() as d, c.ThreadingHTTPServer(
        ("127.0.0.1", 0), c.Endpoint
    ) as srv:
        folder = Path(d).resolve()
        snapshot(folder)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        env = dict(
            PATH=os.environ["PATH"],
            HOME=d,
            BENCH_HOME=d,
            CLAUDE_CONFIG_DIR=d + "/.claude",
            NO_PROXY="127.0.0.1",
            ANTHROPIC_API_KEY="offline-placeholder",
            CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
            ANTHROPIC_BASE_URL=f"http://127.0.0.1:{srv.server_port}",
        )
        sizes = {k: [] for k in "ABCDEF"}
        for rep in range(5):
            for g in "ABCDEF":
                srv.requests = []
                srv.steps = (
                    [
                        (
                            "Skill",
                            dict(skill="pstack:benchmark-checklist", args="Só análise"),
                        )
                    ]
                    if g == "F"
                    else []
                )
                work = folder / f"case-{rep}{g}"
                work.mkdir()
                prompt = (
                    ENTRY.get(g, ENTRY["E"] if g == "F" else "")
                    + " "
                    + c.CASES["benchmark"][0]
                ).strip()
                row = c.execute(work, env, min(g, "C"), prompt)
                assert len(srv.requests) == 1 + len(srv.steps)
                if g == "F":
                    assert row["skill_results"][0]["status"] == "loaded"

                def size(r):
                    assert r["model"] == c.MODEL
                    return len(
                        json.dumps(
                            {k: r.get(k) for k in ("system", "tools", "messages")},
                            ensure_ascii=False,
                            separators=(",", ":"),
                        ).encode()
                    )

                sizes[g].append([size(r) for r in srv.requests])
        srv.shutdown()
        for g, values in sizes.items():
            print(g, [median(col) for col in zip(*values)])
        return sizes


if __name__ == "__main__":
    print(json.dumps(measure()))
