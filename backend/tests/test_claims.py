import uuid

from app.db import crud
from app.db.models import ExtractedEvidence
from app.providers.claims import ClaimExtractionProvider
from app.schemas.evidence import EvidenceType
from conftest import TestingSessionLocal


def test_provider_splits_and_preserves_claim_context():
    evidence = ExtractedEvidence(
        workspace_id=uuid.uuid4(),
        source_id=uuid.uuid4(),
        evidence_type=EvidenceType.TEXT_CONTENT.value,
        content="The API integration is complete, but Rahul has not informed the frontend team.",
        metadata_json={"page_number": 3},
        confidence=0.9,
    )
    claims = ClaimExtractionProvider().extract(evidence)
    assert len(claims) == 2
    assert claims[0].subject == "The API integration"
    assert claims[0].object == "complete"
    assert claims[1].predicate == "has_not_informed"
    assert claims[1].polarity.value == "NEGATIVE"
    assert claims[1].object == "the frontend team"
    assert claims[0].qualifiers_json["page_number"] == 3


def test_provider_preserves_uncertainty_and_attribution():
    evidence = ExtractedEvidence(
        workspace_id=uuid.uuid4(), source_id=uuid.uuid4(),
        evidence_type=EvidenceType.TEXT_CONTENT.value,
        content="Rahul said that the API is not deployed. The deployment might be failed.",
        metadata_json={},
    )
    claims = ClaimExtractionProvider().extract(evidence)
    assert claims[0].attribution == {"actor": "Rahul", "verb": "said"}
    assert claims[0].polarity.value == "NEGATIVE"
    assert claims[1].certainty.value == "POSSIBLE"


async def test_claim_api_and_retry_idempotency(client):
    workspace = (await client.post("/api/workspaces/", json={"name": "Claims"})).json()
    source = (await client.post(f"/api/workspaces/{workspace['id']}/sources/text", json={"text": "API is complete."})).json()
    async with TestingSessionLocal() as db:
        evidence = ExtractedEvidence(
            workspace_id=uuid.UUID(workspace["id"]), source_id=uuid.UUID(source["id"]),
            evidence_type=EvidenceType.TEXT_CONTENT.value, content="API is complete.", metadata_json={}
        )
        db.add(evidence)
        await db.commit()
        await db.refresh(evidence)
        item = ClaimExtractionProvider().extract(evidence)[0]
        data = {
            "workspace_id": evidence.workspace_id,
            "claim_text": item.claim_text,
            "normalized_claim_text": item.normalized_claim_text,
            "subject": item.subject,
            "predicate": item.predicate,
            "object": item.object,
            "qualifiers_json": item.qualifiers_json,
            "claim_type": item.claim_type.value,
            "polarity": item.polarity.value,
            "certainty": item.certainty.value,
            "confidence": item.confidence,
            "attribution": item.attribution,
            "extraction_status": "ACCEPTED",
            "extraction_version": "phase5-v1",
            "idempotency_key": "retry-key",
        }
        provenance = {"evidence_id": evidence.id, "support_type": "DIRECT", "source_location": "content", "evidence_quote": item.evidence_quote}
        await crud.create_claim_with_provenance(db, data, provenance)
        await crud.create_claim_with_provenance(db, data, provenance)
        await db.commit()

    result = await client.get(f"/api/workspaces/{workspace['id']}/claims")
    assert result.status_code == 200
    assert len(result.json()) == 1
    assert len(result.json()[0]["provenance"]) == 1

    other = (await client.post("/api/workspaces/", json={"name": "Other"})).json()
    isolated = await client.get(f"/api/workspaces/{other['id']}/claims")
    assert isolated.status_code == 200
    assert isolated.json() == []
