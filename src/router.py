def route_model(prompt: str, context_chars: int = 0) -> str:
    p = prompt.lower()
    hard_signals = (
        "derive", "prove", "architect", "trade-off", "compare",
        "debug", "multi-step", "edge case", "sql migration"
    )
    if context_chars > 6000:
        return "frontier"
    if any(sig in p for sig in hard_signals) or len(prompt.split()) > 80:
        return "frontier"
    return "mini"
