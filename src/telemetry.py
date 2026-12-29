from dataclasses import dataclass, asdict
from pathlib import Path
import time
import json

PRICING_PER_1M = {
    "frontier": {"input": 2.50, "cached_input": 0.625, "output": 10.00, "thinking": 10.00},
    "mini": {"input": 0.15, "cached_input": 0.0375, "output": 0.60, "thinking": 0.60},
}

@dataclass
class CallRecord:
    strategy: str
    model: str
    cache_hit: bool
    input_tokens: int
    cached_tokens: int
    output_tokens: int
    thinking_tokens: int
    latency_ms: float
    cost_usd: float
    passed: bool = True
    quality_score: float = 1.0

def estimate_cost(
    model_tier: str,
    input_tokens: int,
    output_tokens: int,
    cached_tokens: int = 0,
    thinking_tokens: int = 0,
) -> float:
    rates = PRICING_PER_1M[model_tier]
    billable_input = max(0, input_tokens - cached_tokens)
    thinking_rate = rates.get("thinking", rates["output"])
    return (
        (billable_input / 1_000_000) * rates["input"]
        + (cached_tokens / 1_000_000) * rates["cached_input"]
        + (output_tokens / 1_000_000) * rates["output"]
        + (thinking_tokens / 1_000_000) * thinking_rate
    )

class TelemetryLogger:
    def __init__(self, path: str = "reports/runs.jsonl"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.records: list[CallRecord] = []

    def log(self, rec: CallRecord) -> None:
        self.records.append(rec)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(rec)) + "\n")

def timed_call(strategy: str, model_tier: str, fn, cache_hit: bool = False, judge_fn=None):
    t0 = time.perf_counter()
    result = fn()
    if len(result) == 5:
        text, in_tok, out_tok, cached_tok, thinking_tok = result
    else:
        text, in_tok, out_tok, cached_tok = result
        thinking_tok = 0
    latency_ms = (time.perf_counter() - t0) * 1000
    cost = 0.0 if cache_hit else estimate_cost(model_tier, in_tok, out_tok, cached_tok, thinking_tok)
    passed, q_score = True, 1.0
    if judge_fn is not None:
        verdict = judge_fn(text)
        passed = bool(verdict["passed"])
        q_score = float(verdict["score"])
    rec = CallRecord(
        strategy, model_tier, cache_hit,
        in_tok, cached_tok, out_tok, thinking_tok, latency_ms, cost, passed, q_score
    )
    return text, rec
