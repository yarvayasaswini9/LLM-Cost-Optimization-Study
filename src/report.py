import csv
import json
from collections import defaultdict
from pathlib import Path

def load_queries(path: str = "data/eval_queries.jsonl") -> list[dict]:
    rows = []
    with Path(path).open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows

def export_summary_csv(jsonl_path: str = "reports/runs.jsonl", csv_path: str = "reports/summary.csv") -> None:
    agg = defaultdict(lambda: {"calls": 0, "cache_hits": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0})
    with Path(jsonl_path).open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            s = agg[r["strategy"]]
            s["calls"] += 1
            s["cache_hits"] += int(bool(r["cache_hit"]))
            s["input_tokens"] += int(r["input_tokens"])
            s["output_tokens"] += int(r["output_tokens"])
            s["cost_usd"] += float(r["cost_usd"])

    out = Path(csv_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["strategy", "calls", "cache_hits", "cache_hit_pct", "input_tokens", "output_tokens", "total_cost_usd"],
        )
        writer.writeheader()
        for strategy, s in sorted(agg.items()):
            pct = (s["cache_hits"] / s["calls"] * 100.0) if s["calls"] else 0.0
            writer.writerow({
                "strategy": strategy,
                "calls": s["calls"],
                "cache_hits": s["cache_hits"],
                "cache_hit_pct": round(pct, 2),
                "input_tokens": s["input_tokens"],
                "output_tokens": s["output_tokens"],
                "total_cost_usd": round(s["cost_usd"], 8),
            })
