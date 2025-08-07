import pytest
from httpx import AsyncClient


@pytest.mark.trips
class TestTrips:
    """Test trip management endpoints."""

    async def setup_authenticated_user(self, client: AsyncClient, test_user_data):
        """Helper to create and authenticate a user."""
        # Register user
        await client.post("/api/v1/auth/register", json=test_user_data)
        
        # Login
        login_response = await client.post("/api/v1/auth/login", json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        })
        
        access_token = login_response.json()["access_token"]
        return {"Authorization": f"Bearer {access_token}"}

    async def test_create_trip(self, client: AsyncClient, test_user_data, test_trip_data):
        """Test trip creation."""
        headers = await self.setup_authenticated_user(client, test_user_data)
        
        response = await client.post(
            "/api/v1/trips/", 
            json=test_trip_data, 
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == test_trip_data["name"]
        assert data["destination"] == test_trip_data["destination"]
        assert "id" in data
        assert len(data["members"]) == 1  # Creator is automatically added as owner

    async def test_create_trip_unauthorized(self, client: AsyncClient, test_trip_data):
        """Test trip creation without authentication."""
        response = await client.post("/api/v1/trips/", json=test_trip_data)
        
        assert response.status_code == 403

    async def test_create_trip_invalid_dates(self, client: AsyncClient, test_user_data):
        """Test trip creation with invalid dates."""
        headers = await self.setup_authenticated_user(client, test_user_data)
        
        invalid_trip_data = {
            "name": "Test Trip",
            "destination": "Test Destination",
            "start_date": "2024-06-07",  # End date before start date
            "end_date": "2024-06-01",
            "currency_code": "USD"
        }
        
        response = await client.post(
            "/api/v1/trips/", 
            json=invalid_trip_data, 
            headers=headers
        )
        
        assert response.status_code == 400

    async def test_list_trips(self, client: AsyncClient, test_user_data, test_trip_data):
        """Test listing user trips."""
        headers = await self.setup_authenticated_user(client, test_user_data)
        
        # Create a trip
        await client.post("/api/v1/trips/", json=test_trip_data, headers=headers)
        
        # List trips
        response = await client.get("/api/v1/trips/", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == test_trip_data["name"]

    async def test_get_trip(self, client: AsyncClient, test_user_data, test_trip_data):
        """Test getting specific trip details."""
        headers = await self.setup_authenticated_user(client, test_user_data)
        
        # Create trip
        create_response = await client.post(
            "/api/v1/trips/", 
            json=test_trip_data, 
            headers=headers
        )
        trip_id = create_response.json()["id"]
        
        # Get trip
        response = await client.get(f"/api/v1/trips/{trip_id}", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == trip_id
        assert data["name"] == test_trip_data["name"]

    async def test_get_trip_not_member(self, client: AsyncClient, test_user_data, test_trip_data):
        """Test accessing trip as non-member."""
        # Create first user and trip
        headers1 = await self.setup_authenticated_user(client, test_user_data)
        create_response = await client.post(
            "/api/v1/trips/", 
            json=test_trip_data, 
            headers=headers1
        )
        trip_id = create_response.json()["id"]
        
        # Create second user
        user2_data = {
            "name": "User Two",
            "email": "user2@example.com",
            "password": "TestPassword123"
        }
        headers2 = await self.setup_authenticated_user(client, user2_data)
        
        # Try to access trip as second user
        response = await client.get(f"/api/v1/trips/{trip_id}", headers=headers2)
        
        assert response.status_code == 403

    async def test_update_trip(self, client: AsyncClient, test_user_data, test_trip_data):
        """Test updating trip details."""
        headers = await self.setup_authenticated_user(client, test_user_data)
        
        # Create trip
        create_response = await client.post(
            "/api/v1/trips/", 
            json=test_trip_data, 
            headers=headers
        )
        trip_id = create_response.json()["id"]
        
        # Update trip
        update_data = {"name": "Updated Trip Name"}
        response = await client.put(
            f"/api/v1/trips/{trip_id}", 
            json=update_data, 
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Trip Name"

    async def test_delete_trip(self, client: AsyncClient, test_user_data, test_trip_data):
        """Test deleting a trip."""
        headers = await self.setup_authenticated_user(client, test_user_data)
        
        # Create trip
        create_response = await client.post(
            "/api/v1/trips/", 
            json=test_trip_data, 
            headers=headers
        )
        trip_id = create_response.json()["id"]
        
        # Delete trip
        response = await client.delete(f"/api/v1/trips/{trip_id}", headers=headers)
        
        assert response.status_code == 200
        
        # Verify trip is deleted
        get_response = await client.get(f"/api/v1/trips/{trip_id}", headers=headers)
        assert get_response.status_code == 404

    async def test_list_trip_members(self, client: AsyncClient, test_user_data, test_trip_data):
        """Test listing trip members."""
        headers = await self.setup_authenticated_user(client, test_user_data)
        
        # Create trip
        create_response = await client.post(
            "/api/v1/trips/", 
            json=test_trip_data, 
            headers=headers
        )
        trip_id = create_response.json()["id"]
        
        # List members
        response = await client.get(f"/api/v1/trips/{trip_id}/members", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["role"] == "owner"