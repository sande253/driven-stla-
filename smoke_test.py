from main import app


def run_smoke_test():
    client = app.test_client()

    dashboard_response = client.get("/")
    analytics_response = client.get("/analytics")
    region_api_response = client.get("/api/regions?limit=150")
    resource_api_response = client.get("/api/resources?limit=250")
    health_response = client.get("/healthz")

    assert dashboard_response.status_code == 200
    assert analytics_response.status_code == 200
    assert region_api_response.status_code == 200
    assert resource_api_response.status_code == 200
    assert health_response.status_code == 200

    region_payload = region_api_response.get_json()
    resource_payload = resource_api_response.get_json()
    health_payload = health_response.get_json()

    assert isinstance(region_payload, list)
    assert len(region_payload) >= 100
    assert all("region" in row and "action" in row for row in region_payload)

    assert isinstance(resource_payload, list)
    assert len(resource_payload) >= 200
    assert all("resource_id" in row and "variant" in row for row in resource_payload)

    assert health_payload["status"] == "ok"
    assert health_payload["regions"] >= 100
    assert health_payload["resources"] >= 300

    print("DRIVEN smoke test passed.")


if __name__ == "__main__":
    run_smoke_test()

