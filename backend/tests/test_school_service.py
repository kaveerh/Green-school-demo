"""
School Service Tests
Unit tests for SchoolService
"""
import pytest
import uuid
from services.school_service import SchoolService
from schemas.school_schema import SchoolCreateSchema, SchoolUpdateSchema, SchoolSearchSchema, StatusEnum

@pytest.mark.asyncio
class TestSchoolService:
    """Test suite for SchoolService"""

    async def test_create_school(self, test_session, test_admin_user):
        """Test creating a new school"""
        service = SchoolService(test_session)
        school_data = SchoolCreateSchema(
            name="Service Test School",
            slug="service-test-school",
            email="service@school.edu",
            phone="+1122334455",
            city="Service City",
            state="SC",
            country="USA"
        )

        school = await service.create_school(school_data, test_admin_user.id)

        assert school.name == "Service Test School"
        assert school.slug == "service-test-school"
        assert school.id is not None
        assert school.created_by_id == test_admin_user.id

    async def test_get_school(self, test_session, test_school):
        """Test getting a school by ID"""
        service = SchoolService(test_session)
        school = await service.get_school(test_school.id)

        assert school is not None
        assert school.id == test_school.id
        assert school.name == test_school.name

    async def test_get_school_by_slug(self, test_session, test_school):
        """Test getting a school by slug"""
        service = SchoolService(test_session)
        school = await service.get_school_by_slug(test_school.slug)

        assert school is not None
        assert school.id == test_school.id
        assert school.slug == test_school.slug

    async def test_update_school(self, test_session, test_school, test_admin_user):
        """Test updating a school"""
        service = SchoolService(test_session)
        update_data = SchoolUpdateSchema(name="Updated Service School")

        school = await service.update_school(test_school.id, update_data, test_admin_user.id)

        assert school.name == "Updated Service School"
        assert school.updated_by_id == test_admin_user.id

    async def test_delete_school(self, test_session, test_school, test_admin_user):
        """Test deleting a school"""
        service = SchoolService(test_session)
        success = await service.delete_school(test_school.id, test_admin_user.id)

        assert success is True

        # Verify it's gone
        school = await service.get_school(test_school.id)
        assert school is None

    async def test_search_schools(self, test_session, test_school):
        """Test searching schools"""
        service = SchoolService(test_session)
        search_params = SchoolSearchSchema(page=1, limit=10)

        schools, pagination = await service.search_schools(search_params)

        assert len(schools) >= 1
        assert pagination["total"] >= 1
