"""End-to-end integration tests covering Auth, Sales, Inventory, Wastage, Forecast, Evaluation, and Health."""


def test_e2e_auth_sales_wastage_forecast_flow(client, db_session):
    # 1. Invalid registration (short password rejected)
    bad_reg = client.post(
        "/api/v1/auth/register",
        json={"email": "short@campus.edu", "full_name": "Short Pass", "password": "123"},
    )
    assert bad_reg.status_code == 422

    # 2. Protected route rejects unauthenticated access
    assert client.get("/api/v1/auth/me").status_code == 401

    # 3. Register + Login + /me + Logout
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "e2e_manager@campus.edu",
            "full_name": "E2E Canteen Manager",
            "password": "StrongPassword@123",
        },
    )
    assert reg_res.status_code == 201
    token = reg_res.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    me_res = client.get("/api/v1/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "e2e_manager@campus.edu"

    # Duplicate email rejected
    dup_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "e2e_manager@campus.edu",
            "full_name": "Duplicate",
            "password": "StrongPassword@123",
        },
    )
    assert dup_res.status_code == 400

    # Login with invalid password rejected
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "e2e_manager@campus.edu", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 401

    # 4. Create catalog item (ID=1 matching trained catalog), log sale + invalid quantity check
    item_res = client.post(
        "/api/v1/food-items",
        json={"name": "Veg Thali", "category": "lunch", "unit_price": 60.0, "is_active": True},
        headers=headers,
    )
    assert item_res.status_code == 201
    item_id = item_res.json()["id"]

    invalid_sale = client.post(
        "/api/v1/sales",
        json={"food_item_id": item_id, "quantity_sold": 0, "sale_date": "2026-11-26"},
        headers=headers,
    )
    assert invalid_sale.status_code == 422

    sale_res = client.post(
        "/api/v1/sales",
        json={"food_item_id": item_id, "quantity_sold": 100, "sale_date": "2026-11-26"},
        headers=headers,
    )
    assert sale_res.status_code == 201
    assert sale_res.json()["total_amount"] == 6000.0

    # 5. Inventory & Wastage separation + real wastage rate computation
    inv_res = client.post(
        "/api/v1/inventory",
        json={"food_item_id": item_id, "available_quantity": 50.0, "unit": "servings"},
        headers=headers,
    )
    assert inv_res.status_code == 201

    w_rec = client.post(
        "/api/v1/wastage",
        json={
            "food_item_id": item_id,
            "quantity_wasted": 10.0,
            "wastage_date": "2026-11-26",
            "wastage_type": "recorded",
            "notes": "End of lunch leftover",
        },
        headers=headers,
    )
    assert w_rec.status_code == 201

    w_est = client.post(
        "/api/v1/wastage",
        json={
            "food_item_id": item_id,
            "quantity_wasted": 15.0,
            "wastage_date": "2026-11-26",
            "wastage_type": "estimated",
            "notes": "Prep variance",
        },
        headers=headers,
    )
    assert w_est.status_code == 201

    wastage_analytics = client.get("/api/v1/analytics/wastage").json()
    assert wastage_analytics["total_recorded_portions"] == 10.0
    assert wastage_analytics["total_estimated_portions"] == 15.0
    # 25 wasted / (100 sold + 25 wasted) = 20.0%
    assert wastage_analytics["item_wastage"][0]["wastageRate"] == 20.0

    # 6. Generate ML forecast for 2026-11-26 & verify Dashboard + Performance Analytics
    fc_res = client.post(
        "/api/v1/forecast/generate",
        json={"itemId": f"item-{item_id}", "forecastDate": "2026-11-26", "period": "daily"},
    )
    assert fc_res.status_code == 200
    fc_data = fc_res.json()
    assert fc_data["isDemoSimulation"] is False
    assert fc_data["recommendedPrepServings"] >= fc_data["predictedDemandServings"]

    overview = client.get("/api/v1/dashboard/overview").json()
    assert overview["kpis"]["totalSales"] == 6000.0
    assert len(overview["demandByItem"]) == 1
    assert len(overview["insights"]) >= 1

    sales_analytics = client.get("/api/v1/analytics/sales").json()
    assert sales_analytics["total_revenue"] == 6000.0
    assert len(sales_analytics["sales_by_item"]) == 1
    # 2026-11-26 has both a daily forecast and actual sale -> matched pair!
    assert len(sales_analytics["actual_vs_predicted"]) == 1

    # 7. Health endpoint & logout
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["database"] == "connected"
    assert health.json()["ml_model"] == "ready"

    logout_res = client.post("/api/v1/auth/logout", headers=headers)
    assert logout_res.status_code == 200
