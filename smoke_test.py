from main import app


def run_smoke_test():
    client = app.test_client()

    dashboard_response = client.get("/")
    analytics_response = client.get("/analytics")
    api_response = client.get("/api/regions")

    assert dashboard_response.status_code == 200
    assert analytics_response.status_code == 200
    assert api_response.status_code == 200

    payload = api_response.get_json()
    assert isinstance(payload, list)
    assert len(payload) == 12
    assert all("region" in row and "action" in row for row in payload)

    print("DRIVEN smoke test passed.")


if __name__ == "__main__":
    run_smoke_test()

