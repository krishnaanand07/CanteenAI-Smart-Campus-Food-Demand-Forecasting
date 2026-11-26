def test_dashboard_overview_empty_db(client):
    """Verify that an empty database returns a valid zero-valued response rather than crashing."""
    response = client.get("/api/dashboard/overview")
    assert response.status_code == 200
    data = response.json()
    assert "kpis" in data
    assert data["kpis"]["totalSales"] == 0.0
    assert data["kpis"]["totalOrders"] == 0
    assert data["kpis"]["averageOrderValue"] == 0.0
    assert "salesTrend" in data
    assert "popularItems" in data
    assert "recentActivity" in data


def test_dashboard_overview_with_sales(client, auth_headers, test_food_item):
    """Verify that actual sales records correctly compute KPIs and popular items."""
    client.post(
        "/api/sales",
        json={"food_item_id": test_food_item.id, "quantity_sold": 5, "sale_date": "2026-11-25"},
        headers=auth_headers,
    )
    response = client.get("/api/dashboard/overview")
    assert response.status_code == 200
    data = response.json()
    assert data["kpis"]["totalSales"] == 225.0
    assert data["kpis"]["totalOrders"] == 1
    assert data["kpis"]["averageOrderValue"] == 225.0
    assert len(data["popularItems"]) == 1
    assert data["popularItems"][0]["name"] == test_food_item.name
    assert len(data["recentActivity"]) == 1

