"""
School Repository Tests
Unit tests for SchoolRepository
"""
import pytest
import uuid
from repositories.school_repository import SchoolRepository
from models.school import School

@pytest.mark.asyncio
class TestSchoolRepository:
    """Test suite for SchoolRepository"""

    async def test_create(self, test_session):
        """Test creating a school"""
        repo = SchoolRepository(test_session)
        school = School(
            name="Repo School",
            slug="repo-school",
            email="repo@school.edu",
            status="active"
        )

        result = await repo.create(school)

        assert result.id is not None
        assert result.name == "Repo School"

    async def test_get_by_id(self, test_session, test_school):
        """Test getting a school by ID"""
        repo = SchoolRepository(test_session)
        result = await repo.get_by_id(test_school.id)

        assert result is not None
        assert result.id == test_school.id

    async def test_get_by_slug(self, test_session, test_school):
        """Test getting a school by slug"""
        repo = SchoolRepository(test_session)
        result = await repo.get_by_slug(test_school.slug)

        assert result is not None
        assert result.id == test_school.id
        assert result.slug == test_school.slug

    async def test_count(self, test_session, test_school):
        """Test counting schools"""
        repo = SchoolRepository(test_session)
        count = await repo.count()
        assert count >= 1
