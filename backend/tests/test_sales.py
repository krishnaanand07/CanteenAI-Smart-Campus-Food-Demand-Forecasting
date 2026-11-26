import io


def test_create_sale_and_amount_calculation(client, auth_headers, test_food_item):
    payload = {
        "food_item_id": test_food_item.id,
        "quantity_sold": 4,
        "sale_date": "2026-11-25",
    }
    response = client.post("/api/sales", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["quantity_sold"] == 4
    # Unit price = 45.0, so total amount must be exactly 180.0
    assert data["total_amount"] == 180.0
    assert data["food_item_name"] == test_food_item.name


def test_create_sale_nonexistent_item(client, auth_headers):
    payload = {
        "food_item_id": 99999,
        "quantity_sold": 1,
    }
    response = client.post("/api/sales", json=payload, headers=auth_headers)
    assert response.status_code == 404


def test_get_sales_list(client, auth_headers, test_food_item):
    client.post(
        "/api/sales",
        json={"food_item_id": test_food_item.id, "quantity_sold": 2},
        headers=auth_headers,
    )
    response = client.get("/api/sales")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1


def test_bulk_upload_sales_csv(client, auth_headers, test_food_item):
    csv_content = (
        f"item_name,quantity,sale_date\n"
        f"{test_food_item.name},5,2026-11-24\n"
        f"NonExistentFood,3,2026-11-24\n"
    )
    files = {"file": ("sales.csv", io.BytesIO(csv_content.encode("utf-8")), "text/csv")}
    response = client.post("/api/sales/bulk-upload", files=files, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["successful_count"] == 1
    assert data["failed_count"] == 1
    assert len(data["errors"]) == 1


def test_sales_analytics(client, auth_headers, test_food_item):
    client.post(
        "/api/sales",
        json={"food_item_id": test_food_item.id, "quantity_sold": 10, "sale_date": "2026-11-25"},
        headers=auth_headers,
    )
    response = client.get("/api/sales/analytics")
    assert response.status_code == 200
    data = response.json()
    assert data["total_revenue"] >= 450.0
    assert data["total_units_sold"] >= 10

