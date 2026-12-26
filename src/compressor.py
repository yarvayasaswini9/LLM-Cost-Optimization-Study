import re

def compress_prompt(system_msg: str, context_chunks: list[str], query: str, max_chunks: int = 3) -> str:
    clean_sys = re.sub(r"\s+", " ", system_msg).strip()
    seen = set()
    kept_chunks = []
    for chunk in context_chunks[:max_chunks]:
        sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", chunk) if s.strip()]
        unique_sents = []
        for s in sents:
            key = s.lower()
            if key not in seen:
                seen.add(key)
                unique_sents.append(s)
        if unique_sents:
            kept_chunks.append(" ".join(unique_sents))

    raw_len = len(clean_sys) + sum(len(c) for c in kept_chunks) + len(query)
    context_block = " ".join(kept_chunks)
    if raw_len <= 400:
        return f"{clean_sys} {context_block} {query.strip()}".strip()

    bulleted = "\n".join(f"- {c}" for c in kept_chunks)
    return (
        f"SYS: {clean_sys}\n"
        f"CTX:\n{bulleted}\n"
        f"Q: {query.strip()}\n"
        f"Rules: Be concise; omit filler."
    )
