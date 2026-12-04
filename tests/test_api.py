from fastapi.testclient import TestClient

from bondforge.api import app


client = TestClient(app)


def test_yield_api_returns_correct_yield():
    response = client.post(
        "/api/yield",
        json={
            "face_value": "1000",
            "coupon_rate": "5",
            "yield_rate": "4.8",
            "frequency": 2,
            "issue_date": "2024-01-15",
            "maturity_date": "2030-01-15",
            "settlement_date": "2026-12-04",
            "day_count": "ACT/ACT-ISDA",
            "target_clean_price": "100.5669376995617208679898412",
        },
    )

    assert response.status_code == 200
    assert abs(float(response.json()["yield_percent"]) - 4.8) < 0.000001


def test_price_api_rejects_invalid_frequency():
    response = client.post(
        "/api/price",
        json={
            "face_value": "1000",
            "coupon_rate": "5",
            "yield_rate": "4.8",
            "frequency": 3,
            "issue_date": "2024-01-15",
            "maturity_date": "2030-01-15",
            "settlement_date": "2026-12-04",
        },
    )

    assert response.status_code == 422
    assert "Frequency must be 1, 2, 4, or 12" in response.json()["detail"]