import hashlib
import math
from typing import Callable, Optional

def cosine_sim(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb + 1e-12)

class HybridCache:
    def __init__(self, embed_fn: Callable[[str], list[float]], threshold: float = 0.92):
        self.embed_fn = embed_fn
        self.threshold = threshold
        self.exact: dict[str, str] = {}
        self.semantic: list[tuple[list[float], str, str]] = []

    @staticmethod
    def _key(prompt: str) -> str:
        return hashlib.sha256(prompt.strip().lower().encode("utf-8")).hexdigest()

    def get(self, prompt: str) -> Optional[tuple[str, str]]:
        k = self._key(prompt)
        if k in self.exact:
            return self.exact[k], "exact"

        vec = self.embed_fn(prompt)
        best_score, best_resp = -1.0, None
        for emb, _, resp in self.semantic:
            score = cosine_sim(vec, emb)
            if score > best_score:
                best_score, best_resp = score, resp

        if best_resp is not None and best_score >= self.threshold:
            return best_resp, f"semantic({best_score:.2f})"
        return None

    def set(self, prompt: str, response: str) -> None:
        k = self._key(prompt)
        self.exact[k] = response
        self.semantic.append((self.embed_fn(prompt), prompt, response))
