def create_category(app, name="Hardware"):
    response = app.post_json(
        "/api/v1/categories",
        {"name": name, "description": "Test category"},
        status=201,
    )
    return response.json["id"]


def test_product_crud_and_category_relationship(app):
    category_id = create_category(app)
    created = app.post_json(
        "/api/v1/products",
        {
            "name": "Test laptop",
            "description": "Test item",
            "harga_idr": 12000000,
            "sku": "TEST-100",
            "category_id": category_id,
        },
        status=201,
    )

    product_id = created.json["id"]
    assert created.json["category"]["id"] == category_id
    assert created.json["is_active"] is True

    listing = app.get("/api/v1/products").json["products"]
    assert len(listing) == 1
    assert listing[0]["sku"] == "TEST-100"

    updated = app.put_json(
        f"/api/v1/products/{product_id}", {"harga_idr": 9900000}, status=200
    )
    assert updated.json["harga_idr"] == 9900000

    app.delete(f"/api/v1/products/{product_id}", status=204)
    assert app.get("/api/v1/products").json["products"] == []
    app.get(f"/api/v1/products/{product_id}", status=404)


def test_product_validation_and_duplicate_sku(app):
    category_id = create_category(app, name="Books")
    invalid = app.post_json(
        "/api/v1/products",
        {"name": "Bad", "harga_idr": -1, "sku": "BAD-01", "category_id": category_id},
        status=400,
    )
    assert "harga_idr" in invalid.json["errors"]

    payload = {
        "name": "Good book",
        "harga_idr": 100000,
        "sku": "BOOK-01",
        "category_id": category_id,
    }
    app.post_json("/api/v1/products", payload, status=201)
    duplicate = app.post_json("/api/v1/products", payload, status=400)
    assert "sku" in duplicate.json["errors"]


def test_category_cannot_be_soft_deleted_with_active_products(app):
    category_id = create_category(app, name="Accessories")
    app.post_json(
        "/api/v1/products",
        {
            "name": "USB cable",
            "harga_idr": 50000,
            "sku": "USB-001",
            "category_id": category_id,
        },
        status=201,
    )
    app.delete(f"/api/v1/categories/{category_id}", status=400)
