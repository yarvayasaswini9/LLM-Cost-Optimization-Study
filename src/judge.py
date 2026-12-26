import re

def _tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9#@.]+", text.lower()) if len(w) > 2}

def score_response(query: str, context: list[str], response: str) -> dict:
    if not response or not response.strip():
        return {"passed": False, "score": 0.0, "reason": "empty_response"}

    ctx_text = " ".join(context).strip()
    if not ctx_text:
        return {"passed": True, "score": 1.0, "reason": "no_context_required"}

    # Check whether key entities/numbers from context (e.g., #9912, $142.50, email) appear
    anchors = re.findall(r"#\w+|\$[\d.,]+|[\w.+-]+@[\w.-]+", ctx_text)
    if anchors:
        matched = sum(1 for a in anchors if a.lower() in response.lower())
        ratio = matched / len(anchors)
        return {
            "passed": ratio >= 0.5,
            "score": round(ratio, 3),
            "reason": f"anchors_{matched}/{len(anchors)}",
        }

    ctx_toks = _tokens(ctx_text)
    resp_toks = _tokens(response)
    overlap = len(ctx_toks & resp_toks) / max(1, len(ctx_toks))
    return {
        "passed": overlap >= 0.25,
        "score": round(overlap, 3),
        "reason": f"overlap_{overlap:.2f}",
    }
