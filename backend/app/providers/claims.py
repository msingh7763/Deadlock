"""Evidence-grounded atomic claim extraction provider."""

import re
from typing import Iterable

from app.db.models import ExtractedEvidence
from app.schemas.claim import ClaimExtractionItem, ClaimType, Certainty, Polarity


class ClaimExtractionProvider:
    """Conservative local extractor; no claim is created without an exact quote."""

    version = "phase5-v1"
    model_name = "deterministic-evidence-parser"

    def extract(self, evidence: ExtractedEvidence) -> list[ClaimExtractionItem]:
        content = (evidence.normalized_content or evidence.content).strip()
        results: list[ClaimExtractionItem] = []
        for sentence in self._sentences(content):
            item = self._parse(sentence, evidence)
            if item is not None and item.evidence_quote in content:
                results.append(item)
        return results

    def _sentences(self, content: str) -> Iterable[str]:
        parts = re.split(r"(?<=[.!?])\s+|\s*;\s*|,\s+but\s+", content)
        return (part.strip(" .") for part in parts if part.strip(" ."))

    def _parse(self, sentence: str, evidence: ExtractedEvidence) -> ClaimExtractionItem | None:
        certainty = Certainty.ASSERTED
        lowered = sentence.lower()
        if re.search(r"\b(might|may|could|possibly)\b", lowered):
            certainty = Certainty.POSSIBLE
        elif re.search(r"\b(i think|likely|probably)\b", lowered):
            certainty = Certainty.LIKELY

        attribution = None
        said = re.match(r"^(.+?)\s+(?:said|stated|reported)\s+that\s+(.+)$", sentence, re.I)
        if said:
            attribution = {"actor": said.group(1).strip(), "verb": "said"}
            sentence = said.group(2).strip()
            lowered = sentence.lower()

        modal = re.match(r"^(.+?)\s+(?:might|may|could)\s+(?:be|have)\s+(.+)$", sentence, re.I)
        match = None
        if modal:
            subject, value = modal.group(1).strip(), modal.group(2).strip(" .")
            predicate = "status"
            claim_type = ClaimType.STATUS
            negative = value.lower().startswith(("not ", "never "))
            if negative:
                value = re.sub(r"^(not|never)\s+", "", value, flags=re.I)
        else:
            match = re.match(r"^(.+?)\s+(?:is|are|was|were)\s+(.+)$", sentence, re.I)
            if not match:
                match = None
        if modal or match:
            if match:
                subject, value = match.group(1).strip(), match.group(2).strip(" .")
                negative = value.lower().startswith(("not ", "never "))
                if negative:
                    value = re.sub(r"^(not|never)\s+", "", value, flags=re.I)
                predicate = "status"
                claim_type = ClaimType.STATUS
        else:
            match = re.match(r"^(.+?)\s+has\s+(not\s+)?informed\s+(.+)$", sentence, re.I)
            if not match:
                return None
            subject, value = match.group(1).strip(), match.group(3).strip(" .")
            predicate = "has_not_informed" if match.group(2) else "informed"
            negative = bool(match.group(2))
            claim_type = ClaimType.COMMUNICATION

        qualifiers: dict[str, object] = {}
        metadata = evidence.metadata_json or {}
        for key in ("start", "end", "page_number", "timestamp", "speaker", "language"):
            if metadata.get(key) is not None:
                qualifiers[key] = metadata[key]
        temporal = re.search(r"\b(today|yesterday|tomorrow|last week|next week)\b", sentence, re.I)
        if temporal:
            qualifiers["relative_time"] = temporal.group(1)
        return ClaimExtractionItem(
            claim_text=sentence,
            normalized_claim_text=re.sub(r"\s+", " ", sentence).lower(),
            subject=subject,
            predicate=predicate,
            object=value,
            qualifiers_json=qualifiers,
            claim_type=claim_type,
            polarity=Polarity.NEGATIVE if negative else Polarity.POSITIVE,
            certainty=certainty,
            confidence=evidence.confidence if evidence.confidence is not None else 0.8,
            attribution=attribution,
            evidence_quote=sentence,
        )