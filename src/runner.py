from collections import defaultdict
from src.telemetry import TelemetryLogger, timed_call
from src.cache import HybridCache
from src.router import route_model
from src.compressor import compress_prompt

def fake_embed(text: str) -> list[float]:
    tokens = text.lower().split()
    buckets = [0.0] * 16
    for t in tokens:
        buckets[hash(t) % 16] += 1.0
    return buckets

def fake_llm_call(tier: str, prompt: str, max_tokens: int = 256):
    in_tok = max(1, len(prompt) // 4)
    out_tok = min(max_tokens, 60 if tier == "mini" else 140)
    return f"[{tier}] answer for: {prompt[:40]}", in_tok, out_tok, 0

def run_experiment(queries: list[dict], logger: TelemetryLogger):
    cache = HybridCache(embed_fn=fake_embed, threshold=0.92)

    for item in queries:
        q = item["query"]
        ctx = item.get("context", [])

        raw_prompt = f"System: Helpful assistant.\nContext: {' '.join(ctx)}\nQuery: {q}"
        _, rec_base = timed_call("baseline", "frontier", lambda: fake_llm_call("frontier", raw_prompt, 512))
        logger.log(rec_base)

        comp_prompt = compress_prompt("Helpful assistant.", ctx, q, max_chunks=2)
        cached = cache.get(comp_prompt)
        if cached is not None:
            _, rec_opt = timed_call("optimized", "mini", lambda: (cached[0], 0, 0, 0), cache_hit=True)
        else:
            tier = route_model(q, context_chars=sum(len(c) for c in ctx))
            resp, rec_opt = timed_call("optimized", tier, lambda: fake_llm_call(tier, comp_prompt, 200))
            cache.set(comp_prompt, resp)
        logger.log(rec_opt)

def print_summary(logger: TelemetryLogger):
    by_strat = defaultdict(lambda: {"cost": 0.0, "calls": 0, "hits": 0, "latency": 0.0})
    for r in logger.records:
        s = by_strat[r.strategy]
        s["cost"] += r.cost_usd
        s["calls"] += 1
        s["hits"] += int(r.cache_hit)
        s["latency"] += r.latency_ms

    print(f"{'Strategy':<12} {'Calls':>6} {'Cache%':>7} {'Total$':>10} {'AvgMs':>8}")
    for name, s in by_strat.items():
        hit_pct = (s["hits"] / s["calls"] * 100) if s["calls"] else 0
        avg_ms = s["latency"] / s["calls"] if s["calls"] else 0
        print(f"{name:<12} {s['calls']:>6} {hit_pct:>6.1f}% {s['cost']:>10.6f} {avg_ms:>8.1f}")

if __name__ == "__main__":
    sample_queries = [
        {"query": "Extract order ID from invoice", "context": ["Invoice #9912", "Invoice #9912"]},
        {"query": "Extract the order ID from this invoice", "context": ["Invoice #9912"]},
        {"query": "Compare SQL vs NoSQL trade-offs for ledger writes", "context": ["ACID matters"]},
    ]
    logger = TelemetryLogger()
    run_experiment(sample_queries, logger)
    print_summary(logger)
