def test_get_and_update_inventory(client, auth_headers, test_food_item):
    # Retrieve inventory
    get_res = client.get("/api/inventory")
    assert get_res.status_code == 200

    # Update inventory
    put_res = client.put(
        f"/api/inventory/{test_food_item.id}",
        json={"available_quantity": 75.0, "unit": "portions"},
        headers=auth_headers,
    )
    assert put_res.status_code == 200
    assert put_res.json()["available_quantity"] == 75.0


def test_log_recorded_and_estimated_wastage(client, auth_headers, test_food_item):
    # Log recorded wastage
    rec_res = client.post(
        "/api/wastage",
        json={
            "food_item_id": test_food_item.id,
            "quantity_wasted": 12.0,
            "wastage_date": "2026-11-25",
            "wastage_type": "recorded",
            "notes": "End of shift plate returns",
        },
        headers=auth_headers,
    )
    assert rec_res.status_code == 201
    assert rec_res.json()["wastage_type"] == "recorded"

    # Log estimated wastage
    est_res = client.post(
        "/api/wastage",
        json={
            "food_item_id": test_food_item.id,
            "quantity_wasted": 15.0,
            "wastage_date": "2026-11-25",
            "wastage_type": "estimated",
            "notes": "Cooking over-prep buffer variance",
        },
        headers=auth_headers,
    )
    assert est_res.status_code == 201
    assert est_res.json()["wastage_type"] == "estimated"

    # Check analytics maintains distinction
    analytics_res = client.get("/api/wastage/analytics")
    assert analytics_res.status_code == 200
    data = analytics_res.json()
    assert data["total_recorded_portions"] >= 12.0
    assert data["total_estimated_portions"] >= 15.0

