from app.evaluation.harness import run_evaluation


def test_evaluation_scenarios_cover_quality_cases():
    run = run_evaluation()
    assert run.metrics.total_cases >= 10
    assert run.metrics.passed_cases == run.metrics.total_cases
    assert run.metrics.false_positive_rate == 0.0
    assert run.metrics.unsupported_inference_rate == 0.0
    categories = {result.case_id for result in run.results}
    assert "true-deadlock-stale-belief" in categories
    assert "false-positive-aligned-states" in categories
    assert "conflicting-reality-evidence" in categories
    assert "stale-information-update" in categories
    assert "insufficient-evidence-possible" in categories


async def test_evaluation_and_health_endpoints(client):
    health = await client.get("/api/health")
    assert health.status_code == 200
    body = health.json()
    assert body["checks"]["api"] == "ok"
    assert body["checks"]["database"] == "ok"
    eval_res = await client.post("/api/evaluation/run")
    assert eval_res.status_code == 200
    assert eval_res.json()["metrics"]["passed_cases"] == eval_res.json()["metrics"]["total_cases"]


async def test_pipeline_trace_and_review(client):
    workspace = (await client.post("/api/workspaces/", json={"name": "Trace"})).json()
    text = "The API is deployed. Mina said that the API is not deployed."
    source = (await client.post(f"/api/workspaces/{workspace['id']}/sources/text", json={"text": text})).json()
    job = (await client.post(f"/api/workspaces/{workspace['id']}/analysis", json={"source_ids": [source["id"]]})).json()
    from app.jobs.worker import process_job
    from conftest import TestingSessionLocal
    async with TestingSessionLocal() as db:
        await process_job(job["id"], session=db)
    trace = await client.get(f"/api/workspaces/{workspace['id']}/pipeline-trace")
    assert trace.status_code == 200
    payload = trace.json()
    assert payload["sources"]
    assert payload["evidence"]
    obs = await client.get(f"/api/observability/workspaces/{workspace['id']}")
    assert obs.status_code == 200
    assert obs.json()["stage_count"] >= 1
    mismatches = (await client.get(f"/api/mismatches/workspaces/{workspace['id']}")).json()
    if mismatches:
        queue = (await client.get(f"/api/review/queue?workspace_id={workspace['id']}" )).json()
        assert {item["id"] for item in queue} == {item["id"] for item in mismatches}
        review = await client.post(f"/api/review/mismatches/{mismatches[0]['id']}", json={"action": "CONFIRM", "notes": "supported"})
        assert review.status_code == 200
        assert review.json()["human_review_status"] == "CONFIRMED"
        remaining = (await client.get(f"/api/review/queue?workspace_id={workspace['id']}" )).json()
        assert mismatches[0]["id"] not in {item["id"] for item in remaining}
