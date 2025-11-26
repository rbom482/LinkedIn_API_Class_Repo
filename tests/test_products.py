import pytest
from httpx import AsyncClient
from main import app, SessionLocal, ProductDB


@pytest.mark.asyncio
async def test_root_endpoint():
    async with AsyncClient(app=app, base_url="http://test") as client:
        resp = await client.get("/")
    assert resp.status_code == 200
    data = resp.json()
    assert data["message"].startswith("Welcome")
    assert data["docs"] == "/docs"


@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(app=app, base_url="http://test") as client:
        resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "healthy"}


@pytest.mark.asyncio
async def test_get_products_list_and_filters():
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Get all products
        resp_all = await client.get("/products")
        assert resp_all.status_code == 200
        all_products = resp_all.json()
        assert len(all_products) >= 4

        # Filter by category
        resp_elec = await client.get("/products", params={"category": "Electronics"})
        assert resp_elec.status_code == 200
        elec_products = resp_elec.json()
        assert all(p["category"] == "Electronics" for p in elec_products)

        # Price range
        resp_price = await client.get("/products", params={"min_price": 20, "max_price": 300})
        assert resp_price.status_code == 200
        ranged = resp_price.json()
        assert all(20 <= p["price"] <= 300 for p in ranged)


@pytest.mark.asyncio
async def test_crud_product_lifecycle():
    new_product = {
        "name": "Test Widget",
        "description": "Functional test widget",
        "price": 19.99,
        "category": "Testing"
    }
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Create
        create_resp = await client.post("/products", json=new_product)
        assert create_resp.status_code == 201
        created = create_resp.json()
        product_id = created["id"]
        assert created["name"] == new_product["name"]

        # Read
        get_resp = await client.get(f"/products/{product_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["id"] == product_id

        # Update
        updated_payload = {**new_product, "price": 25.50}
        update_resp = await client.put(f"/products/{product_id}", json=updated_payload)
        assert update_resp.status_code == 200
        assert update_resp.json()["price"] == 25.50

        # Delete
        delete_resp = await client.delete(f"/products/{product_id}")
        assert delete_resp.status_code == 204

        # Verify gone
        missing_resp = await client.get(f"/products/{product_id}")
        assert missing_resp.status_code == 404


@pytest.mark.asyncio
async def test_get_missing_product_returns_404():
    async with AsyncClient(app=app, base_url="http://test") as client:
        resp = await client.get("/products/999999")
    assert resp.status_code == 404
    body = resp.json()
    assert "not found" in body["detail"].lower()
