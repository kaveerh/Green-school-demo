"""
School API Tests
Integration tests for School API endpoints
"""
import pytest
from httpx import AsyncClient
from main import app
from sqlalchemy.ext.asyncio import AsyncSession
import uuid


@pytest.fixture
async def test_client(test_session):
    """Create test HTTP client"""
    # Override the database dependency
    from config.database import get_db
    from httpx import ASGITransport

    async def override_get_db():
        try:
            yield test_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()


@pytest.mark.asyncio
class TestSchoolAPI:
    """Test suite for School API endpoints"""

    async def test_create_school(self, test_client, test_admin_user):
        """Test POST /api/v1/schools"""
        response = await test_client.post(
            "/api/v1/schools",
            json={
                "name": "New Test School",
                "slug": "new-test-school",
                "email": "new@school.edu",
                "phone": "+1987654321",
                "city": "New City",
                "state": "NS",
                "country": "USA",
                "timezone": "America/New_York",
                "locale": "en_US"
            },
            headers={"X-User-Id": str(test_admin_user.id)}
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "New Test School"
        assert data["slug"] == "new-test-school"
        assert data["email"] == "new@school.edu"
        assert "id" in data

    async def test_create_school_duplicate_slug(self, test_client, test_admin_user, test_school):
        """Test creating school with duplicate slug"""
        response = await test_client.post(
            "/api/v1/schools",
            json={
                "name": "Duplicate School",
                "slug": test_school.slug,
                "email": "dup@school.edu"
            }
        )
        # Note: Depending on implementation, this might fail with 400 or 500, or validation error.
        # Assuming duplicate slug raises ValueError or similar handled by controller.
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"] or "slug" in response.json()["detail"]

    async def test_list_schools(self, test_client, test_school, test_admin_user):
        """Test GET /api/v1/schools"""
        response = await test_client.get("/api/v1/schools")

        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "pagination" in data
        assert len(data["data"]) >= 1
        assert data["data"][0]["id"] == str(test_school.id)

    async def test_get_school(self, test_client, test_school, test_admin_user):
        """Test GET /api/v1/schools/{id}"""
        response = await test_client.get(f"/api/v1/schools/{test_school.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(test_school.id)
        assert data["name"] == test_school.name

    async def test_get_school_not_found(self, test_client, test_admin_user):
        """Test getting non-existent school"""
        random_id = uuid.uuid4()
        response = await test_client.get(f"/api/v1/schools/{random_id}")

        assert response.status_code == 404

    async def test_update_school(self, test_client, test_school, test_admin_user):
        """Test PUT /api/v1/schools/{id}"""
        response = await test_client.put(
            f"/api/v1/schools/{test_school.id}",
            json={
                "name": "Updated School Name",
                "city": "Updated City"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated School Name"
        assert data["city"] == "Updated City"

    async def test_delete_school(self, test_client, test_school, test_admin_user):
        """Test DELETE /api/v1/schools/{id}"""
        response = await test_client.delete(f"/api/v1/schools/{test_school.id}")

        assert response.status_code == 204

        # Verify school is soft deleted (not found via API)
        get_response = await test_client.get(f"/api/v1/schools/{test_school.id}")
        assert get_response.status_code == 404

    async def test_change_school_status(self, test_client, test_school, test_admin_user):
        """Test PATCH /api/v1/schools/{id}/status"""
        response = await test_client.patch(
            f"/api/v1/schools/{test_school.id}/status",
            json={"status": "suspended"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "suspended"
        assert data["is_active"] is False
