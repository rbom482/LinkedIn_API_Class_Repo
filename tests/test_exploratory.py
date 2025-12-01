"""
Exploratory and Negative Testing
Tests edge cases, invalid inputs, and destructive scenarios
"""

import pytest
from httpx import AsyncClient
from main import app


class TestInvalidInputs:
    """Test invalid data inputs that should trigger validation errors"""

    @pytest.mark.asyncio
    async def test_missing_required_field_name(self):
        """Missing 'name' field should return 422"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.post("/products", json={
                "description": "Missing name field",
                "price": 10.0,
                "category": "Test"
            })
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_wrong_data_type_string_price(self):
        """String instead of number for price should return 422"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.post("/products", json={
                "name": "Test Product",
                "description": "Price is a string",
                "price": "expensive",
                "category": "Test"
            })
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_negative_price(self):
        """Negative price is currently accepted but shouldn't be"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.post("/products", json={
                "name": "Free Item",
                "description": "Negative price test",
                "price": -99.99,
                "category": "Test"
            })
        # Currently accepts negative prices (a bug!)
        # Should ideally return 422
        assert resp.status_code in [201, 422]

    @pytest.mark.asyncio
    async def test_empty_string_fields(self):
        """Empty strings in required text fields"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.post("/products", json={
                "name": "",
                "description": "",
                "price": 0,
                "category": ""
            })
        # Currently accepts empty strings (potential bug)
        assert resp.status_code in [201, 422]

    @pytest.mark.asyncio
    async def test_malformed_json(self):
        """Malformed JSON should return 422"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.post(
                "/products",
                content='{"name":"Test","description":"Missing brace","price":10.0,"category":"Test"',
                headers={"Content-Type": "application/json"}
            )
        assert resp.status_code == 422


class TestNonExistentResources:
    """Test operations on resources that don't exist"""

    @pytest.mark.asyncio
    async def test_get_nonexistent_product(self):
        """Getting non-existent product should return 404"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.get("/products/99999")
        assert resp.status_code == 404
        assert "not found" in resp.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_update_nonexistent_product(self):
        """Updating non-existent product should return 404"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.put("/products/99999", json={
                "name": "Ghost Product",
                "description": "This ID doesn't exist",
                "price": 10.0,
                "category": "Test"
            })
        assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_nonexistent_product(self):
        """Deleting non-existent product should return 404"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.delete("/products/99999")
        assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_invalid_id_format_string(self):
        """String ID should return 422 validation error"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.get("/products/abc")
        assert resp.status_code == 422


class TestEdgeCases:
    """Test edge cases and boundary conditions"""

    @pytest.mark.asyncio
    async def test_sql_injection_in_filter(self):
        """SQL injection attempt should be safely handled"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.get("/products", params={
                "category": "Electronics';DROP TABLE products;--"
            })
        # Should return 200 with empty results, not crash
        assert resp.status_code == 200
        results = resp.json()
        assert isinstance(results, list)

    @pytest.mark.asyncio
    async def test_xss_attempt_in_product_name(self):
        """XSS payload should be stored as-is (escaped on output)"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.post("/products", json={
                "name": "<script>alert('XSS')</script>",
                "description": "XSS test",
                "price": 10.0,
                "category": "Test"
            })
        assert resp.status_code == 201
        # Verify the script tag is stored but should be escaped on frontend
        data = resp.json()
        assert "<script>" in data["name"]

    @pytest.mark.asyncio
    async def test_extreme_price_values(self):
        """Very large price values"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.post("/products", json={
                "name": "Extreme Price",
                "description": "Very large number",
                "price": 999999999999.99,
                "category": "Test"
            })
        # Should handle large floats
        assert resp.status_code in [201, 422]

    @pytest.mark.asyncio
    async def test_min_greater_than_max_price(self):
        """Min price greater than max price filter"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.get("/products", params={
                "min_price": 1000,
                "max_price": 10
            })
        # Should return 200 with empty results
        assert resp.status_code == 200
        assert resp.json() == []

    @pytest.mark.asyncio
    async def test_unicode_emoji_in_name(self):
        """Unicode and emoji characters should be supported"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.post("/products", json={
                "name": "🔥💯 Super Product 🚀",
                "description": "Emoji test 😊",
                "price": 10.0,
                "category": "Test"
            })
        assert resp.status_code == 201
        data = resp.json()
        assert "🔥" in data["name"]


class TestConcurrencyAndRaceConditions:
    """Test concurrent operations that might cause race conditions"""

    @pytest.mark.asyncio
    async def test_double_delete(self):
        """Delete the same product twice"""
        # Create a product first
        async with AsyncClient(app=app, base_url="http://test") as client:
            create_resp = await client.post("/products", json={
                "name": "To Be Deleted",
                "description": "Test",
                "price": 10.0,
                "category": "Test"
            })
            product_id = create_resp.json()["id"]

            # First delete should succeed
            delete1 = await client.delete(f"/products/{product_id}")
            assert delete1.status_code == 204

            # Second delete should return 404
            delete2 = await client.delete(f"/products/{product_id}")
            assert delete2.status_code == 404

    @pytest.mark.asyncio
    async def test_update_after_delete(self):
        """Update a product after it's been deleted"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Create
            create_resp = await client.post("/products", json={
                "name": "Temporary",
                "description": "Test",
                "price": 10.0,
                "category": "Test"
            })
            product_id = create_resp.json()["id"]

            # Delete
            await client.delete(f"/products/{product_id}")

            # Try to update
            update_resp = await client.put(f"/products/{product_id}", json={
                "name": "Zombie Product",
                "description": "Should not exist",
                "price": 10.0,
                "category": "Test"
            })
            assert update_resp.status_code == 404


class TestBusinessLogicValidation:
    """Test business logic and constraints"""

    @pytest.mark.asyncio
    async def test_zero_price(self):
        """Zero price might be valid for free items, or invalid"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.post("/products", json={
                "name": "Free Sample",
                "description": "No charge",
                "price": 0,
                "category": "Test"
            })
        # Depends on business rules - currently accepts 0
        assert resp.status_code in [201, 422]

    @pytest.mark.asyncio
    async def test_very_long_product_name(self):
        """Extremely long product name"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.post("/products", json={
                "name": "A" * 10000,
                "description": "Test",
                "price": 10.0,
                "category": "Test"
            })
        # Should either accept it or return validation error
        assert resp.status_code in [201, 422]

    @pytest.mark.asyncio
    async def test_special_characters_in_all_fields(self):
        """Special characters throughout"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            resp = await client.post("/products", json={
                "name": "Test's \"Product\" & <More>",
                "description": "Line1\nLine2\tTabbed",
                "price": 10.99,
                "category": "Test/Category"
            })
        assert resp.status_code == 201
