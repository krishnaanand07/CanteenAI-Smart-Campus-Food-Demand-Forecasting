def test_get_food_items(client, test_food_item):
    response = client.get("/api/food-items")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["name"] == test_food_item.name


def test_create_food_item(client, auth_headers):
    payload = {
        "name": "Paneer Roll",
        "category": "snacks",
        "description": "Grilled paneer wrap",
        "unit_price": 55.0,
        "is_active": True,
    }
    response = client.post("/api/food-items", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Paneer Roll"
    assert data["unit_price"] == 55.0


def test_update_food_item(client, auth_headers, test_food_item):
    payload = {
        "unit_price": 50.0,
        "description": "Updated classic recipe",
    }
    response = client.put(f"/api/food-items/{test_food_item.id}", json=payload, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["unit_price"] == 50.0
    assert data["description"] == "Updated classic recipe"


def test_delete_food_item(client, auth_headers, test_food_item):
    response = client.delete(f"/api/food-items/{test_food_item.id}", headers=auth_headers)
    assert response.status_code == 204

    # Verify not found after deletion
    get_res = client.get(f"/api/food-items/{test_food_item.id}")
    assert get_res.status_code == 404

