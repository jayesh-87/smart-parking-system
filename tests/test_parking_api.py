import pytest
from httpx import AsyncClient
from fastapi import status

# IMPORTANT:
# Adjust this import path if your FastAPI app location is different
# Example: from app.main import app
from main import app


@pytest.mark.asyncio
class TestParkingManagementAPI:
    """
    This test suite validates Smart Parking FastAPI endpoints.
    Covers:
    - API correctness
    - Negative testing
    - Integration testing
    - Response validation
    """

    async def test_health_check(self):
        """
        Test Case:
        Verify application health endpoint is reachable.

        Expected:
        - Status code 200
        - Valid response message
        """
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/health")

        assert response.status_code == status.HTTP_200_OK
        assert "status" in response.json()

    async def test_create_parking_entry_success(self):
        """
        Test Case:
        Create a parking entry with valid input data.

        Expected:
        - Status code 201
        - Parking ID returned
        """
        payload = {
            "vehicle_number": "KA01AB1234",
            "owner_name": "Jayesh",
            "slot_number": 12
        }

        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/parking", json=payload)

        assert response.status_code in [200, 201]
        response_body = response.json()

        assert "vehicle_number" in response_body
        assert response_body["vehicle_number"] == payload["vehicle_number"]

    async def test_create_parking_entry_invalid_payload(self):
        """
        Test Case:
        Send invalid payload (missing required fields).

        Expected:
        - Status code 422 (Validation Error)
        """
        invalid_payload = {
            "vehicle_number": ""
        }

        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/parking", json=invalid_payload)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    async def test_get_all_parkings(self):
        """
        Test Case:
        Fetch all parking entries.

        Expected:
        - Status code 200
        - Response is a list
        """
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/parking")

        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.json(), list)

    async def test_get_parking_by_invalid_id(self):
        """
        Test Case:
        Fetch parking entry using invalid ID.

        Expected:
        - Status code 404
        """
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/parking/99999")

        assert response.status_code in [404, 400]

    async def test_delete_parking_entry(self):
        """
        Integration Test:
        - Create parking entry
        - Delete parking entry
        - Verify deletion
        """
        payload = {
            "vehicle_number": "KA09ZZ9999",
            "owner_name": "Integration Test",
            "slot_number": 5
        }

        async with AsyncClient(app=app, base_url="http://test") as client:
            create_response = await client.post("/parking", json=payload)
            assert create_response.status_code in [200, 201]

            parking_id = create_response.json().get("id")
            assert parking_id is not None

            delete_response = await client.delete(f"/parking/{parking_id}")
            assert delete_response.status_code in [200, 204]

            get_response = await client.get(f"/parking/{parking_id}")
            assert get_response.status_code in [404, 400]
