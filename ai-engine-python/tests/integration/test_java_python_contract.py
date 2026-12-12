def test_java_contract_payload_round_trips_through_fastapi(client):
    req = {"userContext": {"userId": 101}, "text": "Finish my Spring Boot assignment by 2027-01-15"}
    r = client.post(
        "/internal/v1/tasks/interpret",
        json=req,
        headers={"X-Internal-Service-Token": "test-internal-token"},
    )
    assert r.status_code == 200
    d = r.json()
    assert set(d) == {"suggestions", "requiresConfirmation"}
    assert set(d["suggestions"][0]) == {"title", "description", "priority", "dueAt", "confidence"}
