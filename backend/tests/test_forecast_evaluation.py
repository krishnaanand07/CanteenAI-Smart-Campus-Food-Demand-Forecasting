from pathlib import Path
from app.api.routes import evaluation as evaluation_route
from app.services.forecast_service import forecast_service
from app.models.food_item import FoodItem
from app.models.forecast import ForecastHistory


def test_forecast_generate_missing_artifact_returns_503(client, test_food_item, monkeypatch, tmp_path):
    """Verify HTTP 503 is returned when model artifacts are unavailable."""
    monkeypatch.setattr(
        "app.services.forecast_service.DEFAULT_ARTIFACT_PATH",
        tmp_path / "missing_model.joblib",
    )
    payload = {
        "itemId": test_food_item.id,
        "forecastDate": "2026-11-26",
        "period": "daily",
    }
    response = client.post("/api/forecast/generate", json=payload)
    assert response.status_code == 503
    assert "unavailable" in response.json()["detail"].lower()


def test_forecast_generate_baseline_preview(client, test_food_item):
    """Verify that forecast with preview=true returns baseline simulation structure."""
    payload = {
        "itemId": test_food_item.id,
        "forecastDate": "2026-11-26",
        "period": "daily",
    }
    response = client.post("/api/forecast/generate?preview=true", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["itemName"] == test_food_item.name
    assert data["predictedDemandServings"] > 0
    assert data["recommendedPrepServings"] > data["predictedDemandServings"]
    assert len(data["hourlyOrDailyBreakdown"]) == 5


def test_forecast_generate_real_ml_daily_and_weekly(client, db_session):
    """Verify real Phase 6 ML forecasts (daily & weekly) and ForecastHistory persistence."""
    item = FoodItem(
        id=1,
        name="Veg Thali",
        category="lunch",
        description="Campus lunch thali",
        unit_price=60.0,
        is_active=True,
    )
    db_session.add(item)
    db_session.commit()

    # Daily via /api/forecast/generate
    daily_resp = client.post(
        "/api/forecast/generate",
        json={"itemId": "item-1", "forecastDate": "2026-11-26", "period": "daily"},
    )
    assert daily_resp.status_code == 200
    daily = daily_resp.json()
    assert daily["itemName"] == "Veg Thali"
    assert daily["isDemoSimulation"] is False
    assert daily["modelIdentifier"] == "xgboost"
    assert daily["predictedDemandServings"] >= 0
    assert daily["recommendedPrepServings"] >= daily["predictedDemandServings"]
    assert len(daily["hourlyOrDailyBreakdown"]) == 5

    # Weekly via /api/v1/forecast alias
    weekly_resp = client.post(
        "/api/v1/forecast",
        json={"itemId": 1, "forecastDate": "2026-11-26", "period": "weekly"},
    )
    assert weekly_resp.status_code == 200
    weekly = weekly_resp.json()
    assert weekly["period"] == "weekly"
    assert len(weekly["hourlyOrDailyBreakdown"]) == 7

    history_rows = db_session.query(ForecastHistory).all()
    assert len(history_rows) == 2
    assert history_rows[0].model_identifier == "xgboost"


def test_forecast_unsupported_item_returns_422(client, db_session):
    """Verify newly added item without trained catalog or 14-day history returns HTTP 422."""
    untrained_item = FoodItem(
        id=999,
        name="New Experimental Bowl",
        category="lunch",
        unit_price=95.0,
        is_active=True,
    )
    db_session.add(untrained_item)
    db_session.commit()

    resp = client.post(
        "/api/forecast/generate",
        json={"itemId": 999, "forecastDate": "2026-11-26", "period": "daily"},
    )
    assert resp.status_code == 422


def test_model_evaluation_metrics_loaded(client):
    """Verify GET /api/evaluation/metrics returns real evaluated metrics from ml/artifacts."""
    response = client.get("/api/evaluation/metrics")
    assert response.status_code == 200
    data = response.json()
    assert data["isModelTrained"] is True
    assert data["modelIdentifier"] == "xgboost"
    assert data["mae"] is not None and data["mae"] > 0
    assert data["rmse"] is not None and data["rmse"] > 0
    assert data["testDataDateRange"] is not None
    assert data["evaluationDate"] is not None


def test_model_evaluation_metrics_not_yet_evaluated(client, monkeypatch, tmp_path):
    """Verify explicit not-yet-evaluated state when evaluation artifact is absent."""
    monkeypatch.setattr(evaluation_route, "EVALUATION_METRICS_PATH", tmp_path / "missing_eval.json")
    response = client.get("/api/evaluation/metrics")
    assert response.status_code == 200
    data = response.json()
    assert data["mae"] is None
    assert data["rmse"] is None
    assert data["mape"] is None
    assert data["isModelTrained"] is False
    assert "not yet available" in data["statusMessage"]
