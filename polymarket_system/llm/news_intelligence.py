from dataclasses import dataclass


@dataclass
class NewsSignal:
    regime_change_score: float
    summary: str


class NewsIntelligence:
    """Camada opcional de sinais textuais; decisão final permanece quantitativa."""

    def extract_features(self, documents: list[str]) -> NewsSignal:
        joined = " ".join(documents).lower()
        score = 0.0
        if any(token in joined for token in ["breaking", "surpresa", "emergency", "hack", "rate cut"]):
            score = 0.8
        return NewsSignal(regime_change_score=score, summary=joined[:280])
