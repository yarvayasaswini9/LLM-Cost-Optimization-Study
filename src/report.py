from typing import Optional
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

def load_measured_billing_per_1k(billing_csv: Optional[str]) -> Optional[float]:
    if not billing_csv:
        return None
    p = Path(billing_csv)
    if not p.exists():
        return None
    total_cost = 0.0
    total_requests = 0.0
    with p.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cost_val = row.get("billed_usd") or row.get("cost") or row.get("Net cost") or row.get("Subtotal") or "0"
            req_val = row.get("requests") or row.get("usage_amount") or "0"
            try:
                total_cost += float(str(cost_val).replace("$", "").replace(",", "").strip() or 0)
                total_requests += float(str(req_val).replace(",", "").strip() or 0)
            except ValueError:
                continue
    if total_requests <= 0:
        return None
    return (total_cost / total_requests) * 1000.0

def export_summary_csv(
    jsonl_path: str = "reports/runs.jsonl",
    csv_path: str = "reports/summary.csv",
    billing_csv: Optional[str] = "data/billing_export.csv",
) -> None:
    agg = defaultdict(lambda: {
        "calls": 0,
        "cache_hits": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "thinking_tokens": 0,
        "cost_usd": 0.0,
    })
    with Path(jsonl_path).open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            s = agg[r["strategy"]]
            s["calls"] += 1
            s["cache_hits"] += int(bool(r["cache_hit"]))
            s["input_tokens"] += int(r.get("input_tokens", 0))
            s["output_tokens"] += int(r.get("output_tokens", 0))
            s["thinking_tokens"] += int(r.get("thinking_tokens", 0))
            s["cost_usd"] += float(r.get("cost_usd", 0.0))

    measured_baseline_per_1k = load_measured_billing_per_1k(billing_csv)

    out = Path(csv_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "strategy",
        "calls",
        "cache_hits",
        "cache_hit_pct",
        "input_tokens",
        "output_tokens",
        "thinking_tokens",
        "estimated_cost_per_1k_usd",
        "measured_baseline_cost_per_1k_usd",
        "billing_source",
        "total_cost_usd",
    ]
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for strategy, s in sorted(agg.items()):
            calls = s["calls"]
            pct = (s["cache_hits"] / calls * 100.0) if calls else 0.0
            est_per_1k = (s["cost_usd"] / calls * 1000.0) if calls else 0.0
            measured_val = (
                round(measured_baseline_per_1k, 6)
                if (strategy == "baseline" and measured_baseline_per_1k is not None)
                else ""
            )
            billing_src = (
                billing_csv
                if (strategy == "baseline" and measured_baseline_per_1k is not None)
                else "token_estimate"
            )
            writer.writerow({
                "strategy": strategy,
                "calls": calls,
                "cache_hits": s["cache_hits"],
                "cache_hit_pct": round(pct, 2),
                "input_tokens": s["input_tokens"],
                "output_tokens": s["output_tokens"],
                "thinking_tokens": s["thinking_tokens"],
                "estimated_cost_per_1k_usd": round(est_per_1k, 6),
                "measured_baseline_cost_per_1k_usd": measured_val,
                "billing_source": billing_src,
                "total_cost_usd": round(s["cost_usd"], 8),
            })
